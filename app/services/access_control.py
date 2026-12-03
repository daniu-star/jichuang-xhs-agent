"""本机边界与敏感接口保护。

对应任务书 4.1 P0-06 与 7.V2-0-04。设计原则：

- 默认 loopback 模式：只有本机客户端（127.0.0.1 / ::1）可以调用敏感接口，
  其他来源一律 403，响应里给出明确 reason；
- token 模式：在本机判定之上，再要求请求携带 ``X-Local-Token`` 头或
  ``jicreate_local_token`` Cookie；token 未配置时拒绝全部敏感操作（失败关闭）；
- 判定发生在路由之前（纯 ASGI 中间件），因此未授权请求不会产生业务库写入，
  也不会启动浏览器或 worker；
- 操作者由服务端生成（loopback=local，token=令牌摘要前缀）；客户端请求体里的
  ``*_by`` 字段只能作为备注，不能改变真实操作者；
- 审计写入 ``access_audit`` 表（id, at, actor, method, path, allowed, reason,
  client_host, task_id），该表由 app/db.py 的迁移 18 创建；本模块的建表语句是
  ``CREATE TABLE IF NOT EXISTS``，只在迁移尚未执行时兜底，列定义与迁移保持一致。
"""
from __future__ import annotations

import hashlib
import hmac
import ipaddress
import logging
import sqlite3
import threading
import uuid
from dataclasses import dataclass
from typing import Any

from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.config import settings
from app.db import connect, row_dict, utc_now

LOGGER = logging.getLogger(__name__)

ACCESS_MODE_LOOPBACK = "loopback"
ACCESS_MODE_TOKEN = "token"

TOKEN_HEADER = "x-local-token"
TOKEN_COOKIE = "jicreate_local_token"
ACCESS_AUDIT_TABLE = "access_audit"

# 进程内 ASGI 传输（Starlette TestClient）使用的合成主机名。scope["client"]
# 由 ASGI 服务器从 TCP 对端写入，不受请求头控制；真实 uvicorn 下该值永远是
# IP 字面量，所以 "testclient" 只可能来自进程内测试客户端，按本机处理。
_IN_PROCESS_TRANSPORT_HOST = "testclient"

_LOOPBACK_HOSTS = frozenset(
    {"127.0.0.1", "::1", "localhost", "::ffff:127.0.0.1"}
)


@dataclass(frozen=True)
class SensitiveRule:
    """一条敏感接口规则：HTTP 方法集合 + 路径前缀。"""

    methods: tuple[str, ...]
    prefix: str
    description: str


# 敏感接口清单（任务书 V2-0-04 步骤 2）：按「方法 + 路径前缀」匹配。
# 只影响命中规则的写操作；普通读接口与前端页面不受影响。
SENSITIVE_RULES: tuple[SensitiveRule, ...] = (
    SensitiveRule(("PUT",), "/api/xhs/cookie", "写入小红书 Cookie"),
    SensitiveRule(("POST",), "/api/xhs/cookie/login", "启动登录浏览器并写入 Cookie"),
    SensitiveRule(("POST",), "/api/xhs/search", "真实采集（调用 Spider_XHS 与 Cookie）"),
    SensitiveRule(("POST",), "/api/xhs/collect", "组合采集（调用 Spider_XHS 与 Cookie）"),
    SensitiveRule(("POST",), "/api/xhs/users/search", "按用户搜索（调用 Spider_XHS 与 Cookie）"),
    SensitiveRule(("POST",), "/api/capability/risk/ack", "人工确认风控事件（恢复采集的前提）"),
    SensitiveRule(("DELETE",), "/api/collection", "删除采集记录"),
    SensitiveRule(("POST",), "/api/trends", "热点采集、决策与模板确认"),
    SensitiveRule(("POST",), "/api/accounts", "目标账号创建、采集与状态切换"),
    SensitiveRule(("PUT",), "/api/accounts", "目标账号更新"),
    SensitiveRule(("DELETE",), "/api/accounts", "目标账号删除"),
    SensitiveRule(("POST",), "/api/behavior", "行为预算与稳定性写入"),
    SensitiveRule(("POST",), "/api/ops/schedule", "立即执行调度任务与从失败中恢复调度"),
    SensitiveRule(("POST",), "/api/ops/recovery", "触发复盘逾期扫描（会访问外部站点并写入回收任务状态）"),
    SensitiveRule(("POST",), "/api/web-models", "外部网页模型生成（会启动浏览器）"),
    SensitiveRule(("POST",), "/api/vision", "图片理解（调用外部 VLM）"),
    SensitiveRule(("PUT",), "/api/workspace", "写入模型 API Key 与账号风格"),
    SensitiveRule(("POST",), "/api/workspace/providers", "测试模型供应商连接（含 API Key）"),
    SensitiveRule(("PUT",), "/api/creator", "写入创作者平台 Cookie"),
    SensitiveRule(("POST",), "/api/publish", "发布准备、确认、取消、回收与实验档位"),
    SensitiveRule(("PUT",), "/api/publish", "发布相关配置写入"),
    SensitiveRule(("DELETE",), "/api/publish", "发布相关数据删除"),
    # --- R2-4：补齐写路由覆盖（R1 §5.2 差集 35 条）--------------------
    # 一律按「方法 + 族前缀」收口：前缀匹配只作用于上面列出的方法，同前缀的
    # GET 读接口不受影响。族前缀让以后新增的子路由自动继承保护，避免再漏。
    SensitiveRule(("PUT", "POST"), "/api/profile", "写入创作者档案与选题建议"),
    SensitiveRule(("POST",), "/api/rag", "知识库检索与外部信号导入"),
    SensitiveRule(
        ("POST", "PUT"),
        "/api/login-accounts",
        "绑定采集/发布登录态（含启动浏览器登录）",
    ),
    SensitiveRule(("POST",), "/api/signals", "导入外部信号"),
    SensitiveRule(("POST",), "/api/collection", "采集派生分析（视觉分析）"),
    SensitiveRule(("POST",), "/api/engagement", "互动效果预览"),
    SensitiveRule(
        ("POST", "PATCH"),
        "/api/owner-accounts",
        "自有账号创建、更新与激活（影响发布身份）",
    ),
    SensitiveRule(("POST",), "/api/topics", "选题生成"),
    SensitiveRule(
        ("POST", "PATCH", "DELETE"),
        "/api/jobs",
        "内容任务创建/更新、素材上传与删除、付费生图与评估、文案润色",
    ),
    SensitiveRule(("POST", "PATCH", "DELETE"), "/api/calendar", "日历排期写入"),
    # 迁移 / 备份 / 恢复类管理接口：当前版本由 scripts/ 提供，这里预留 API 化后的入口
    SensitiveRule(("POST", "PUT", "DELETE"), "/api/admin", "迁移、备份与恢复等管理操作"),
    SensitiveRule(("POST", "PUT", "DELETE"), "/api/maintenance", "维护类管理操作"),
    SensitiveRule(("POST", "PUT", "DELETE"), "/api/system", "系统级管理操作"),
)


@dataclass(frozen=True)
class AccessDecision:
    """一次访问判定的结果。"""

    allowed: bool
    actor: str
    reason: str
    mode: str


# --- 审计 ---------------------------------------------------------------

_AUDIT_LOCK = threading.Lock()
# 就绪标记按数据库路径缓存：测试或迁移会切换 app_db，单一布尔标记会误判"表已存在"。
_AUDIT_READY_PATH: str | None = None


def _ensure_audit_table(force: bool = False) -> None:
    """幂等创建审计表；与 app/db.py 迁移 18 的列定义保持一致，已建表时不做任何改动。"""
    global _AUDIT_READY_PATH
    db_key = str(settings.app_db)
    if not force and _AUDIT_READY_PATH == db_key:
        return
    with _AUDIT_LOCK:
        if not force and _AUDIT_READY_PATH == db_key:
            return
        with connect() as conn:
            conn.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {ACCESS_AUDIT_TABLE} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    at TEXT NOT NULL,
                    actor TEXT NOT NULL DEFAULT '',
                    method TEXT NOT NULL,
                    path TEXT NOT NULL,
                    allowed INTEGER NOT NULL DEFAULT 0,
                    reason TEXT NOT NULL DEFAULT '',
                    client_host TEXT NOT NULL DEFAULT '',
                    task_id TEXT NOT NULL DEFAULT ''
                )
                """
            )
            conn.execute(
                f"CREATE INDEX IF NOT EXISTS idx_{ACCESS_AUDIT_TABLE}_at"
                f" ON {ACCESS_AUDIT_TABLE}(at, id)"
            )
        _AUDIT_READY_PATH = db_key


def record_audit(
    *,
    actor: str,
    method: str,
    path: str,
    allowed: bool,
    reason: str,
    client_host: str = "",
    task_id: str = "",
) -> dict[str, Any]:
    """写入一条访问审计记录，返回落库后的记录（含 id）。"""
    record = {
        "at": utc_now(),
        "actor": actor,
        "method": method,
        "path": path,
        "allowed": 1 if allowed else 0,
        "reason": reason,
        "client_host": client_host,
        "task_id": task_id,
    }
    _ensure_audit_table()

    def _insert() -> int:
        with connect() as conn:
            cursor = conn.execute(
                f"""
                INSERT INTO {ACCESS_AUDIT_TABLE}
                (at, actor, method, path, allowed, reason, client_host, task_id)
                VALUES (:at, :actor, :method, :path, :allowed, :reason,
                        :client_host, :task_id)
                """,
                record,
            )
            return int(cursor.lastrowid or 0)

    try:
        record_id = _insert()
    except sqlite3.OperationalError as exc:
        # 数据库被重建/切换后建表语句没跑过，补建一次再写；仍失败则上抛给调用方记录。
        if "no such table" not in str(exc).lower():
            raise
        _ensure_audit_table(force=True)
        record_id = _insert()
    return {"id": record_id, **record, "allowed": allowed}


def recent_audit(limit: int = 20) -> list[dict[str, Any]]:
    """按时间倒序读取最近的访问审计（供运维页面与测试使用）。"""
    _ensure_audit_table()
    size = max(1, min(int(limit), 200))
    with connect() as conn:
        rows = conn.execute(
            f"""
            SELECT id, at, actor, method, path, allowed, reason, client_host,
                   task_id
            FROM {ACCESS_AUDIT_TABLE}
            ORDER BY id DESC LIMIT ?
            """,
            (size,),
        ).fetchall()
    return [{**row_dict(row), "allowed": bool(row["allowed"])} for row in rows]


# --- 访问判定 -----------------------------------------------------------


def _normalise_path(path: str) -> str:
    clean = path or "/"
    if len(clean) > 1:
        clean = clean.rstrip("/")
    return clean


def match_sensitive(method: str, path: str) -> SensitiveRule | None:
    """命中敏感接口规则时返回规则，否则返回 None。"""
    upper = (method or "").upper()
    clean = _normalise_path(path)
    for rule in SENSITIVE_RULES:
        if upper not in rule.methods:
            continue
        prefix = rule.prefix.rstrip("/")
        if clean == prefix or clean.startswith(prefix + "/"):
            return rule
    return None


def _client_host(scope: Scope) -> str:
    client = scope.get("client")
    if not client:
        return ""
    return str(client[0] or "").strip()


def is_loopback_host(host: str) -> bool:
    """严格判定：只有 loopback IP / localhost 算本机。"""
    clean = (host or "").strip().lower()
    if clean in _LOOPBACK_HOSTS:
        return True
    try:
        return ipaddress.ip_address(clean).is_loopback
    except ValueError:
        return False


def is_local_client(host: str) -> bool:
    """本机客户端判定：loopback 地址 + 进程内 ASGI 测试传输。"""
    clean = (host or "").strip().lower()
    if clean == _IN_PROCESS_TRANSPORT_HOST:
        return True
    return is_loopback_host(clean)


def _provided_token(scope: Scope) -> str:
    headers = Headers(scope=scope)
    token = (headers.get(TOKEN_HEADER) or "").strip()
    if token:
        return token
    cookie_header = headers.get("cookie") or ""
    for part in cookie_header.split(";"):
        if "=" not in part:
            continue
        name, value = part.split("=", 1)
        if name.strip() == TOKEN_COOKIE:
            return value.strip().strip('"')
    return ""


def _token_actor(token: str) -> str:
    """操作者不暴露令牌原文，只记录摘要前缀。"""
    return "token:" + hashlib.sha256(token.encode("utf-8")).hexdigest()[:12]


def evaluate(scope: Scope, *, method: str) -> AccessDecision:
    """判定一次敏感接口访问；规则匹配由调用方先完成。"""
    mode = (settings.access_mode or "").strip().lower()
    host = _client_host(scope)
    if not is_local_client(host):
        return AccessDecision(
            False,
            "",
            f"非本机访问（{host or '未知来源'}）被拒绝：敏感接口只允许 127.0.0.1/::1 调用",
            mode,
        )
    if mode == ACCESS_MODE_LOOPBACK:
        return AccessDecision(True, "local", "loopback 模式：本机请求放行", mode)
    if mode != ACCESS_MODE_TOKEN:
        return AccessDecision(
            False,
            "",
            f"未知访问模式：{mode or '空'}（仅支持 loopback/token），已拒绝全部敏感操作",
            mode,
        )
    configured = (settings.access_token or "").strip()
    if not configured:
        return AccessDecision(
            False,
            "",
            "token 模式未配置 JICHUANG_ACCESS_TOKEN，已拒绝全部敏感操作",
            mode,
        )
    provided = _provided_token(scope)
    if not provided:
        return AccessDecision(
            False,
            "",
            "缺少本地访问令牌（请提供 X-Local-Token 头或 jicreate_local_token Cookie）",
            mode,
        )
    if not hmac.compare_digest(provided.strip(), configured):
        return AccessDecision(False, "", "本地访问令牌不正确", mode)
    return AccessDecision(
        True, _token_actor(configured), "token 模式：本地令牌校验通过", mode
    )


def request_actor(request: Any) -> str:
    """读取服务端认定的操作者；路由里的 *_by 字段只能作为备注。"""
    state = getattr(request, "state", None)
    actor = getattr(state, "access_actor", "") if state is not None else ""
    return str(actor or "unknown")


# --- 中间件 -------------------------------------------------------------


class AccessControlMiddleware:
    """纯 ASGI 中间件：在进入路由前判定敏感接口，拒绝时零业务副作用。"""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope.get("type") != "http":
            await self.app(scope, receive, send)
            return
        method = str(scope.get("method") or "").upper()
        path = str(scope.get("path") or "")
        rule = match_sensitive(method, path)
        if rule is None:
            await self.app(scope, receive, send)
            return
        correlation_id = uuid.uuid4().hex
        client_host = _client_host(scope)
        decision = evaluate(scope, method=method)
        try:
            record_audit(
                actor=decision.actor,
                method=method,
                path=path,
                allowed=decision.allowed,
                reason=f"{rule.description}：{decision.reason}",
                client_host=client_host,
                task_id=correlation_id,
            )
        except Exception:  # noqa: BLE001 - 审计失败不能掩盖访问判定，但必须留痕
            LOGGER.exception(
                "访问审计写入失败（判定结果不受影响）：%s %s", method, path
            )
        if decision.allowed:
            # 供路由读取：真实操作者由服务端生成，客户端 *_by 只能作为备注
            state = dict(scope.get("state") or {})
            state.update(
                {
                    "access_actor": decision.actor,
                    "access_mode": decision.mode,
                    "access_correlation_id": correlation_id,
                }
            )
            scope["state"] = state
            await self.app(scope, receive, send)
            return
        response = JSONResponse(
            status_code=403,
            content={
                "status": "forbidden",
                "detail": decision.reason,
                "access": {
                    "allowed": False,
                    "mode": decision.mode,
                    "sensitive": rule.description,
                    "method": method,
                    "path": path,
                    "correlation_id": correlation_id,
                    "operator": decision.actor or None,
                },
            },
        )
        await response(scope, receive, send)


def install_access_control(app: Any) -> None:
    """安装本机访问边界中间件；必须在应用启动前调用。"""
    app.add_middleware(AccessControlMiddleware)
