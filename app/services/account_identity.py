"""账号身份规范化：内部账号键 / 平台用户 ID / 来源链接分离（V2-1-01）。

纯函数模块：不读写数据库，也不发起网络请求；持久化和冲突拒绝由
`app.services.accounts` 负责。

身份语义（任务书 5.3）：
- `internal_account_key`：系统内部稳定键，观察列表、会话、动作日志都用它回溯；
- `platform_user_id`：小红书平台用户 ID（当前平台为 24 位十六进制），
  只有它才能传给平台接口；
- `source_url`：用户录入或采集得到的来源链接，**只用于解析**，
  永远不直接当平台用户 ID 使用。

规则：
- 显式给出的平台用户 ID 优先；其次是来源链接解析结果；
- 解析失败返回空串并标记 `unresolved`，不猜测、不用 URL 兜底；
- 显式 ID 与链接解析结果不一致时标记 `conflict`，两个值都不落库，交给人工核对。
"""
from __future__ import annotations

import re
import urllib.parse
from typing import Any

IDENTITY_VERIFIED = "verified"
IDENTITY_RESOLVED = "resolved"
IDENTITY_UNVERIFIED = "unverified"
IDENTITY_UNRESOLVED = "unresolved"
IDENTITY_CONFLICT = "conflict"

IDENTITY_STATUSES = (
    IDENTITY_VERIFIED,
    IDENTITY_RESOLVED,
    IDENTITY_UNVERIFIED,
    IDENTITY_UNRESOLVED,
    IDENTITY_CONFLICT,
)

# `identity_source` 描述平台用户 ID 的来源：人工录入 / 链接解析 / 复用历史确认
IDENTITY_SOURCES = ("manual", "url", "reused")

IDENTITY_LABELS = {
    IDENTITY_VERIFIED: "平台用户 ID 已确认",
    IDENTITY_RESOLVED: "已从来源链接解析出平台用户 ID",
    IDENTITY_UNVERIFIED: "仅有内部账号键，缺少平台用户 ID",
    IDENTITY_UNRESOLVED: "来源链接无法解析出平台用户 ID，需要人工补充",
    IDENTITY_CONFLICT: "身份冲突，需要人工核对",
}

# 平台用户 ID 当前为 24 位十六进制；格式不完全匹配时一律视为解析失败
_PLATFORM_ID_RE = re.compile(r"^[0-9a-f]{24}$", re.IGNORECASE)
# 用户主页链接路径：/user/profile/<平台用户 ID>
_PROFILE_PATH_RE = re.compile(r"/user/profile/([^/?#\s\"'<>]+)")
# 分享文案里夹带的链接（中文标点不纳入 URL）
_URL_RE = re.compile(r"https?://[^\s\"'<>，。；、）)】\]]+", re.IGNORECASE)
# 只接受小红书域名；短链服务只能解析路径里明确带 ID 的形态，短码不联网跳转
_ALLOWED_HOSTS = ("xiaohongshu.com", "xhs.cn", "xhslink.com")
_URL_PREFIXES = (
    "www.",
    "xiaohongshu.com",
    "xhslink.com",
    "xhs.cn",
)


class IdentityError(ValueError):
    """账号身份不合法：缺少平台用户 ID、格式不对、身份冲突或把链接当 ID 使用。

    `code` 供调用方做可分类处理（采集缺 ID 时不发起请求并给出人工修复提示）。
    """

    def __init__(self, message: str, code: str = "identity_invalid") -> None:
        super().__init__(message)
        self.code = code


def looks_like_url(value: str) -> bool:
    """判断一个字符串是不是链接；用于拒绝把 URL 当平台用户 ID 落库或传接口。"""
    text = str(value or "").strip()
    if not text:
        return False
    if "://" in text:
        return True
    return text.lower().startswith(_URL_PREFIXES)


def _host_allowed(host: str) -> bool:
    host = (host or "").lower().strip(".")
    return any(host == item or host.endswith("." + item) for item in _ALLOWED_HOSTS)


def _first_url(text: str) -> str:
    match = _URL_RE.search(text)
    return match.group(0) if match else ""


def parse_platform_user_id(source_url: str) -> str:
    """从来源链接解析平台用户 ID；解析不出来返回空串（不猜测、不对短链做联网跳转）。

    支持的常见形态：
    - 完整主页链接：`https://www.xiaohongshu.com/user/profile/<24 位十六进制>`
    - 带分享参数：`.../user/profile/<id>?xsec_token=...&xsec_source=...`
    - 带结尾斜杠或锚点：`.../user/profile/<id>/#...`
    - 省略协议头：`www.xiaohongshu.com/user/profile/<id>`
    - 分享文案里夹带的链接（取第一个链接）
    - 只粘贴了 24 位十六进制 ID 本身
    """
    text = str(source_url or "").strip()
    if not text:
        return ""
    if _PLATFORM_ID_RE.match(text):
        return text.lower()
    link = _first_url(text)
    if not link and text.lower().startswith(_URL_PREFIXES):
        link = "https://" + text
    if not link:
        return ""
    parsed = urllib.parse.urlparse(link)
    if not _host_allowed(parsed.netloc):
        return ""
    match = _PROFILE_PATH_RE.search(parsed.path)
    if not match:
        return ""
    candidate = urllib.parse.unquote(match.group(1)).strip()
    if not _PLATFORM_ID_RE.match(candidate):
        return ""
    return candidate.lower()


def _derive_status(
    internal_account_key: str, platform_user_id: str, source_url: str, identity_source: str
) -> str:
    """字段缺失但状态为空时，按已知信息推导一个保守状态（不推断身份本身）。"""
    if platform_user_id:
        return IDENTITY_RESOLVED if identity_source == "url" else IDENTITY_VERIFIED
    if source_url:
        return IDENTITY_UNRESOLVED
    if internal_account_key:
        return IDENTITY_UNVERIFIED
    return IDENTITY_UNVERIFIED


def normalise_account_ref(
    *,
    internal_account_key: str = "",
    platform_user_id: str = "",
    source_url: str = "",
    identity_source: str = "",
) -> dict[str, str]:
    """归一化一次账号身份录入，返回四个身份字段（不写库、不发起请求）。

    - 显式平台用户 ID（人工录入或复用历史确认）→ `verified`；
    - 只有来源链接且能解析 → `resolved`，来源记为 `url`；
    - 只有内部键 → `unverified`；有链接但解析失败 → `unresolved`；
    - 显式 ID 与链接解析结果不一致 → `conflict`，两个值都不返回出去。

    链接被误填进 `platform_user_id` 时只解析、不落库；解析不出来就当身份不合法，
    绝不把整条 URL 当成平台用户 ID。
    """
    internal_key = str(internal_account_key or "").strip()
    explicit = str(platform_user_id or "").strip()
    url = str(source_url or "").strip()
    source = str(identity_source or "").strip().lower()
    if source and source not in IDENTITY_SOURCES:
        raise IdentityError(
            f"不支持的 identity_source：{identity_source}（可选 {', '.join(IDENTITY_SOURCES)}）",
            code="identity_source_invalid",
        )

    parsed = parse_platform_user_id(url)
    if explicit and looks_like_url(explicit):
        # 链接只能用于解析：补到来源链接上，解析失败就当作没有平台 ID
        explicit_parsed = parse_platform_user_id(explicit)
        if not url:
            url = explicit
        elif explicit_parsed and parsed and explicit_parsed != parsed:
            # 两个链接指向不同的平台账号：不猜哪个对，交给人工核对
            return {
                "internal_account_key": internal_key,
                "platform_user_id": "",
                "identity_status": IDENTITY_CONFLICT,
                "identity_source": "",
            }
        parsed = parsed or explicit_parsed
        explicit = ""
    if explicit and not _PLATFORM_ID_RE.match(explicit):
        raise IdentityError(
            f"平台用户 ID 格式不正确：{explicit}（应为 24 位十六进制；链接请填写到来源链接）",
            code="platform_user_id_invalid",
        )

    if explicit:
        explicit = explicit.lower()
        if parsed and parsed != explicit:
            return {
                "internal_account_key": internal_key,
                "platform_user_id": "",
                "identity_status": IDENTITY_CONFLICT,
                "identity_source": "",
            }
        return {
            "internal_account_key": internal_key,
            "platform_user_id": explicit,
            "identity_status": IDENTITY_VERIFIED,
            # 显式 ID 的来源只可能是人工录入或复用；`url` 只用于链接解析结果
            "identity_source": "reused" if source == "reused" else "manual",
        }
    if parsed:
        return {
            "internal_account_key": internal_key,
            "platform_user_id": parsed,
            "identity_status": IDENTITY_RESOLVED,
            "identity_source": "url",
        }
    return {
        "internal_account_key": internal_key,
        "platform_user_id": "",
        "identity_status": IDENTITY_UNRESOLVED if url else IDENTITY_UNVERIFIED,
        "identity_source": source,
    }


def identity_summary(
    *,
    internal_account_key: str,
    platform_user_id: str,
    source_url: str,
    identity_status: str,
    identity_source: str,
) -> dict[str, Any]:
    """把身份字段整理成可展示视图：真实采集前先看清「用哪个 ID、来源是什么」。"""
    internal_key = str(internal_account_key or "").strip()
    platform_id = str(platform_user_id or "").strip()
    url = str(source_url or "").strip()
    source = str(identity_source or "").strip()
    status = str(identity_status or "").strip()
    if status not in IDENTITY_STATUSES:
        status = _derive_status(internal_key, platform_id, url, source)
    return {
        "internal_account_key": internal_key,
        "platform_user_id": platform_id,
        "source_url": url,
        "identity_source": source,
        "identity_status": status,
        "status_label": IDENTITY_LABELS[status],
        # 只有平台用户 ID 才允许发起真实采集；内部键只用于本地数据归属
        "ready_for_capture": bool(platform_id),
        "requires_manual_review": bool(not platform_id)
        or status in (IDENTITY_UNRESOLVED, IDENTITY_CONFLICT),
        "note": "来源链接只用于解析平台用户 ID，不会把链接当作平台用户 ID 使用",
    }
