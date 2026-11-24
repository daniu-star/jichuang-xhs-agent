"""Shared Node bridges for the single-source XHS Web algorithms."""

from __future__ import annotations

import json
import os
import re
import subprocess
from typing import Any, Mapping


_JS_DIR = os.path.join(os.path.dirname(__file__), 'js')
_WEBSECTIGA_CLI = os.path.join(_JS_DIR, 'websectiga_cli.js')
_WEBSECTIGA_RE = re.compile(r'^[0-9a-f]{64}$', re.I)

#: 不得继承给 Node 子进程的环境变量。凭证只应经 stdin/文件传入，
#: 环境变量会被所有后代进程继承，等同把 Cookie 广播给本机任意进程。
SENSITIVE_ENV_KEYS = ('XHS_COOKIES',)


def node_child_env() -> dict[str, str]:
    """返回剔除凭证类变量后的子进程环境（Node 签名器不需要它们）。"""
    env = dict(os.environ)
    for key in SENSITIVE_ENV_KEYS:
        env.pop(key, None)
    return env


def run_node_json(
    argv: list[str],
    *,
    stdin_payload: Any = None,
    timeout: int = 30,
) -> dict:
    input_text = None
    if stdin_payload is not None:
        input_text = json.dumps(stdin_payload, ensure_ascii=False)
    try:
        proc = subprocess.run(
            argv,
            input=input_text,
            capture_output=True,
            text=True,
            cwd=os.path.dirname(argv[1]) if len(argv) > 1 else None,
            timeout=timeout,
            encoding='utf-8',
            env=node_child_env(),
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f'Node runtime failed to start: {exc}') from exc
    if proc.returncode != 0:
        message = (proc.stderr or proc.stdout or '').strip()
        # vm prints the entire one-line JSVMP source before the useful stack.
        # Keep the tail so callers see the actual first runtime failure.
        lines = message.splitlines()
        if len(lines) > 12:
            message = '\n'.join(lines[-12:])
        raise RuntimeError(f'Node runtime failed: {message[-2000:]}')
    output = (proc.stdout or '').strip().splitlines()
    if not output:
        raise RuntimeError('Node runtime returned no output')
    try:
        return json.loads(output[-1])
    except json.JSONDecodeError as exc:
        raise RuntimeError(f'Node runtime returned invalid JSON: {output[-1][:300]}') from exc


def generate_websectiga(
    scripting_code: str,
    *,
    profile: Mapping[str, Any] | None = None,
) -> str:
    """Execute the server-issued scripting program in the minimal local host.

    This is browser-independent but is not a zero-host pure algorithm: XHS
    supplies the program at runtime.  The returned 64-hex Cookie is therefore
    classified separately from locally generated request parameters.
    """
    if not os.path.isfile(_WEBSECTIGA_CLI):
        raise RuntimeError(f'websectiga runtime missing: {_WEBSECTIGA_CLI}')
    config = dict(profile or {})
    result = run_node_json(
        ['node', _WEBSECTIGA_CLI],
        stdin_payload={
            'code': str(scripting_code or ''),
            'userAgent': str(config.get('userAgent') or ''),
            'platform': str(config.get('platform') or 'Win32'),
            'pageUrl': str(
                config.get('pageUrl')
                or 'https://creator.xiaohongshu.com/login'
            ),
        },
        timeout=30,
    )
    token = str(result.get('websectiga') or '')
    if not _WEBSECTIGA_RE.fullmatch(token):
        raise RuntimeError('websectiga runtime output invalid')
    return token.lower()


__all__ = ['node_child_env', 'run_node_json', 'generate_websectiga']
