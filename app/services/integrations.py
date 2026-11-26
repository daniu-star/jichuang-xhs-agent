"""本机工作区配置：账号风格、模型 Provider、创作者 Cookie。

原则：
- 只写本机 ``data/`` 目录，绝不返回明文 API Key / Cookie；
- 没有配置时返回明确的 ``configured=false``，不伪造数据；
- 外部调用只允许 http(s)，超时、响应大小和错误信息都做边界处理。
"""

from __future__ import annotations

import sys
import types

import base64
import io
import json
import logging
import mimetypes
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Iterable
from app.config import settings
from app.services import provider_registry, secret_store
from app.services.error_logging import _log_suppressed_error
from app.services.provider_registry import IntegrationError

from app.services.integrations_ops import config as _m_config
from app.services.integrations_ops import store as _m_store
from app.services.integrations_ops import probe as _m_probe
from app.services.integrations_ops import client as _m_client
from app.services.integrations_ops import media as _m_media
from app.services.integrations_ops import creator as _m_creator

from app.services.integrations_ops.config import (
    LOGGER,
    WORKSPACE_FILE,
    CREATOR_COOKIE_FILE,
    PROVIDER_KINDS,
    PROVIDER_LABELS,
    API_BASE_URL,
    MODEL_DEFAULTS,
    IMAGE_FALLBACKS,
    MAX_IMAGE_BYTES,
    MAX_RESPONSE_BYTES,
    DEFAULT_TIMEOUT,
    _API_KEY_RE,
    is_valid_api_key,
    invalid_api_key_message,
    _empty_provider,
    _default_workspace,
    _coerce_provider,
    _merge,
    _workspace_key,
)
from app.services.integrations_ops.store import (
    load_workspace,
    _write_workspace,
    mask_key,
    _key_source,
    public_workspace,
    update_workspace,
    reset_workspace_for_tests,
)
from app.services.integrations_ops.probe import (
    PROVIDER_TEST_TIMEOUT,
    _PROVIDER_TEST_PNG,
    _get_json,
    _test_error_code,
    _test_error_message,
    _stored_key,
    test_provider,
)
from app.services.integrations_ops.client import (
    provider_config,
    _post_json,
    _chat_url,
    _images_url,
    _extract_chat_text,
    _record_usage,
    chat_json,
)
from app.services.integrations_ops.media import (
    _image_model_chain,
    generate_images,
    _download,
    _is_image_bytes,
    _guess_suffix,
    _unique_path,
    _vlm_image_data_url,
    _remote_image_data_url,
    image_data_url,
    analyze_image,
)
from app.services.integrations_ops.creator import (
    save_creator_cookie,
    creator_cookie,
    creator_status,
)

_PATCH_TARGETS: dict[str, tuple[types.ModuleType, ...]] = {
    "API_BASE_URL": (_m_config, _m_store),
    "Any": (_m_config, _m_store, _m_probe, _m_client, _m_media, _m_creator),
    "CREATOR_COOKIE_FILE": (_m_config, _m_store, _m_creator),
    "DEFAULT_TIMEOUT": (_m_config, _m_probe, _m_client, _m_media),
    "IMAGE_FALLBACKS": (_m_config, _m_media),
    "IntegrationError": (_m_store, _m_probe, _m_client, _m_media, _m_creator),
    "LOGGER": (_m_config, _m_probe, _m_client, _m_media, _m_creator),
    "MAX_IMAGE_BYTES": (_m_config, _m_media),
    "MAX_RESPONSE_BYTES": (_m_config, _m_probe, _m_client),
    "MODEL_DEFAULTS": (_m_config, _m_store),
    "PROVIDER_KINDS": (_m_config, _m_store, _m_client),
    "PROVIDER_LABELS": (_m_config, _m_store, _m_client),
    "PROVIDER_TEST_TIMEOUT": (_m_probe,),
    "Path": (_m_media,),
    "WORKSPACE_FILE": (_m_config, _m_store),
    "_API_KEY_RE": (_m_config,),
    "_PROVIDER_TEST_PNG": (_m_probe,),
    "_chat_url": (_m_client,),
    "_coerce_provider": (_m_config, _m_store),
    "_default_workspace": (_m_config, _m_store),
    "_download": (_m_media,),
    "_empty_provider": (_m_config,),
    "_extract_chat_text": (_m_probe, _m_client),
    "_get_json": (_m_probe,),
    "_guess_suffix": (_m_media,),
    "_image_model_chain": (_m_media,),
    "_images_url": (_m_client,),
    "_is_image_bytes": (_m_media,),
    "_key_source": (_m_store,),
    "_log_suppressed_error": (_m_media,),
    "_merge": (_m_config, _m_store),
    "_post_json": (_m_probe, _m_client, _m_media),
    "_record_usage": (_m_client, _m_media),
    "_remote_image_data_url": (_m_media,),
    "_stored_key": (_m_probe,),
    "_test_error_code": (_m_probe,),
    "_test_error_message": (_m_probe,),
    "_unique_path": (_m_media,),
    "_vlm_image_data_url": (_m_media,),
    "_workspace_key": (_m_config, _m_store),
    "_write_workspace": (_m_store,),
    "analyze_image": (_m_media,),
    "base64": (_m_media,),
    "chat_json": (_m_client, _m_media),
    "creator_cookie": (_m_creator,),
    "creator_status": (_m_creator,),
    "generate_images": (_m_media,),
    "image_data_url": (_m_media,),
    "invalid_api_key_message": (_m_config, _m_store, _m_probe, _m_client),
    "io": (_m_media,),
    "is_valid_api_key": (_m_config, _m_store, _m_probe, _m_client),
    "json": (_m_config, _m_store, _m_probe, _m_client),
    "load_workspace": (_m_store, _m_probe, _m_client),
    "logging": (_m_config,),
    "mask_key": (_m_store,),
    "mimetypes": (_m_media,),
    "os": (_m_config, _m_store),
    "provider_config": (_m_client, _m_media),
    "provider_registry": (_m_config, _m_store, _m_probe, _m_client, _m_media),
    "public_workspace": (_m_store,),
    "re": (_m_config, _m_media),
    "reset_workspace_for_tests": (_m_store,),
    "save_creator_cookie": (_m_creator,),
    "secret_store": (_m_store, _m_creator),
    "settings": (_m_config, _m_media),
    "test_provider": (_m_probe,),
    "time": (_m_probe, _m_client, _m_media),
    "update_workspace": (_m_store,),
    "urllib": (_m_probe, _m_client, _m_media),
}


class IntegrationsShimModule(types.ModuleType):
    """把对 shim 的属性赋值转发到真正持有该名字的实现模块。"""

    def __setattr__(self, name: str, value: object) -> None:
        targets = _PATCH_TARGETS.get(name)
        if targets:
            for module in targets:
                setattr(module, name, value)
        super().__setattr__(name, value)


sys.modules[__name__].__class__ = IntegrationsShimModule
