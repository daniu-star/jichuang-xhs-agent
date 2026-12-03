"""存活、就绪与能力状态。

对应任务书 4.1 P0-01 与 7.V2-0-01。设计原则：

- 存活（liveness）只证明进程、Python 与 FastAPI 能响应，不触碰数据库和外部依赖；
- 就绪（readiness）按能力分别判定：database/knowledge/schema/spider/publisher/publish_accounts/ops_gate；
- 三态取值 ready / degraded / not_ready；真实采集或真实发布未就绪时，整体 status
  绝不会是 ready，更不会返回笼统的 ok；
- `/api/ops/gate` 的 insufficient（证据不足）在健康视图里是 not_ready，不得被转换成通过；
- 兼容：`/api/health` 保留旧字段（app/schema/rag/xhs/publisher/web_models/engagement），
  前端 app.js 与既有测试依赖这些结构，新增内容只追加不删除。

探测函数（probe_*）保持模块级公开，测试可 monkeypatch 它们模拟 Cookie 缺失、
依赖缺失、沙盒模式、数据库损坏、门禁 insufficient 等场景。
"""
from __future__ import annotations

import logging
import os
import platform
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any, Callable

from app.config import settings
from app.connectors.spider_xhs import spider_xhs
from app.db import SCHEMA_VERSION, connect, schema_version
from app.services import ops, publish_accounts
from app.services.engagement import analysis_health
from app.services.publisher import publisher_health
from app.services.rag import rag_service
from app.services.web_models import web_model_health
from app.services.error_logging import _log_suppressed_error

LOGGER = logging.getLogger(__name__)

READY = "ready"
DEGRADED = "degraded"
NOT_READY = "not_ready"

MODE_REAL = "real"
MODE_SANDBOX = "sandbox"
MODE_OFFLINE = "offline"

# 组件顺序固定，便于前端与运营按同一顺序阅读
COMPONENT_ORDER: tuple[str, ...] = (
    "database",
    "knowledge",
    "schema",
    "spider",
    "publisher",
    # R14：可发布账号与 Cookie 就绪度；账号可后配，缺账号只 degraded 不 not_ready。
    "publish_accounts",
    "ops_gate",
    "local_guard",
    # R12：启动门禁结论（与 scripts/preflight.py --block-on-fail 同一套判定）。
    # 放在最后：它是对前面各项的综合推断，不是新的外部依赖探测。
    "preflight",
)

# 本地内容生产所依赖的基础能力：坏掉时整体必须是 not_ready。
# spider / publisher / ops_gate 未就绪只影响对外真实运营，整体降级为 degraded。
_HARD_COMPONENTS: tuple[str, ...] = ("database", "knowledge", "schema")

_STARTED_AT = datetime.now(timezone.utc)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _correlation_id() -> str:
    return uuid.uuid4().hex


# --- 探测 ---------------------------------------------------------------


def probe_database() -> dict[str, Any]:
    """探针：SQLite 主库是否可读写。"""
    path = settings.app_db
    if not path.exists():
        return {
            "ok": False,
            "path": str(path),
            "tables": 0,
            "reason": "数据库文件不存在（尚未初始化）",
        }
    try:
        with connect() as conn:
            conn.execute("SELECT 1").fetchone()
            tables = int(
                conn.execute(
                    "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table'"
                ).fetchone()[0]
            )
    except sqlite3.Error as exc:
        # R14：sqlite 原文可能含数据库绝对路径/表名，只给类型名，原文进日志。
        LOGGER.warning("数据库探测失败：%s", type(exc).__name__, exc_info=True)
        return {
            "ok": False,
            "path": str(path),
            "tables": 0,
            "reason": f"数据库不可读写：{type(exc).__name__}",
        }
    return {"ok": True, "path": str(path), "tables": tables, "reason": "SQLite 可读写"}


def probe_schema() -> dict[str, Any]:
    """探针：数据库迁移版本。"""
    return schema_version()


def probe_knowledge() -> dict[str, Any]:
    """探针：知识库分块与标题节点。"""
    return rag_service.health()


def probe_spider() -> dict[str, Any]:
    """探针：Spider_XHS 目录、依赖与 Cookie。"""
    return spider_xhs.status()


def probe_publisher() -> dict[str, Any]:
    """探针：Playwright、发布开关与 Creator Cookie。"""
    return publisher_health()


def probe_publish_accounts() -> dict[str, Any]:
    """探针：可发布账号数与 Cookie 就绪数（只计数，不含昵称/路径/Cookie 值）。

    空列表要区分「没配置」与「读失败」：list_accounts() 会静默吞掉读错误，所以
    索引存在却读不出账号时必须记日志并返回 unknown，不能冒充 missing。
    """
    try:
        items = publish_accounts.list_accounts()
    except Exception as exc:  # noqa: BLE001 - 探测异常转结构化 unknown，health 不能 500
        LOGGER.warning("发布账号探测失败：%s", type(exc).__name__, exc_info=True)
        return {"status": "unknown", "accounts": 0, "ready": 0}
    if not items:
        try:
            index_exists = (publish_accounts._root() / "index.json").exists()
        except OSError as exc:
            LOGGER.warning("发布账号索引状态不可读：%s", type(exc).__name__, exc_info=True)
            return {"status": "unknown", "accounts": 0, "ready": 0}
        if index_exists:
            LOGGER.warning("发布账号索引存在但无法解析，健康状态降级为 unknown")
            return {"status": "unknown", "accounts": 0, "ready": 0}
        return {"status": "missing", "accounts": 0, "ready": 0}
    publish_items = [
        item
        for item in items
        if isinstance(item, dict)
        and publish_accounts.ROLE_PUBLISH in (item.get("roles") or [])
    ]
    ready = 0
    for item in publish_items:
        try:
            ready += bool(publish_accounts.load_cookie_items(str(item.get("key") or "")))
        except Exception as exc:  # noqa: BLE001 - 单账号失败只算未就绪
            LOGGER.warning("发布账号 Cookie 读取失败：%s", type(exc).__name__, exc_info=True)
    return {"status": "ok" if ready else "degraded", "accounts": len(publish_items), "ready": ready}


def probe_web_models() -> dict[str, Any]:
    """探针：外部网页模型（旧字段兼容，不参与就绪判定）。"""
    return web_model_health()


def probe_engagement() -> dict[str, Any]:
    """探针：互动预测存储状态（旧字段兼容，不参与就绪判定）。"""
    return analysis_health()


def probe_ops_gate() -> dict[str, Any]:
    """探针：运营门禁三态判定（pass / fail / insufficient）。"""
    return ops.gate_status()


ProbeFn = Callable[[], dict[str, Any]]


def _probe(
    label: str, fn: ProbeFn, fallback: dict[str, Any]
) -> tuple[dict[str, Any], str]:
    """执行单个探针。

    探针失败必须转成结构化原因：健康接口本身不能 500，也不能把异常吞成“ok”。
    异常原文只进日志；返回给前端的 reason 只保留异常类型名（不含路径/SQL/参数）。
    """
    try:
        value = fn()
        if not isinstance(value, dict):
            raise TypeError(f"{label} 探针返回值不是字典")
        return value, ""
    except Exception as exc:  # noqa: BLE001 - 探针失败要转成结构化原因而不是 500
        LOGGER.exception("健康探测失败：%s", label)
        return dict(fallback), f"{type(exc).__name__}"


def _collect() -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    """一次性收集全部探测结果，返回 (原始值, 错误信息)。"""
    values: dict[str, dict[str, Any]] = {}
    errors: dict[str, str] = {}
    values["database"], errors["database"] = _probe(
        "database",
        probe_database,
        {"ok": False, "path": "", "tables": 0, "reason": "数据库探测异常"},
    )
    values["schema"], errors["schema"] = _probe(
        "schema",
        probe_schema,
        {"current": None, "target": SCHEMA_VERSION, "applied": []},
    )
    values["knowledge"], errors["knowledge"] = _probe(
        "knowledge", probe_knowledge, {"ready": False, "reason": "知识库探测异常"}
    )
    values["spider"], errors["spider"] = _probe(
        "spider",
        probe_spider,
        {
            "installed": False,
            "configured": False,
            "ready": False,
            "missing_dependencies": [],
        },
    )
    values["publisher"], errors["publisher"] = _probe(
        "publisher",
        probe_publisher,
        {
            "playwright_installed": False,
            "cookie_configured": False,
            "creator_cookie_ready": False,
            "publish_enabled": False,
            "sandbox": settings.sandbox_publish,
            "base_url": settings.publish_base_url,
        },
    )
    values["publish_accounts"], errors["publish_accounts"] = _probe(
        "publish_accounts", probe_publish_accounts,
        {"status": "unknown", "accounts": 0, "ready": 0},
    )
    values["web_models"], errors["web_models"] = _probe(
        "web_models",
        probe_web_models,
        {
            "enabled": settings.enable_web_models,
            "playwright_installed": False,
            "providers": {},
        },
    )
    values["engagement"], errors["engagement"] = _probe(
        "engagement",
        probe_engagement,
        {"ready": False, "stored_predictions": 0},
    )
    values["ops_gate"], errors["ops_gate"] = _probe(
        "ops_gate",
        probe_ops_gate,
        {"all_passed": False, "failed": [], "insufficient": []},
    )
    return values, errors


# --- 组件状态 -----------------------------------------------------------


def _component(state: str, reason: str, **extra: Any) -> dict[str, Any]:
    return {"state": state, "ready": state == READY, "reason": reason, **extra}


def _database_component(value: dict[str, Any], error: str) -> dict[str, Any]:
    if error:
        return _component(NOT_READY, f"数据库探测异常：{error}")
    if not value.get("ok"):
        return _component(NOT_READY, str(value.get("reason") or "数据库不可用"))
    return _component(
        READY,
        f"SQLite 可读写，共 {int(value.get('tables') or 0)} 张表",
        tables=int(value.get("tables") or 0),
    )


def _knowledge_component(value: dict[str, Any], error: str) -> dict[str, Any]:
    if error:
        return _component(NOT_READY, f"知识库探测异常：{error}")
    if not value.get("ready"):
        return _component(NOT_READY, str(value.get("reason") or "知识库不可用"))
    chunks = int(value.get("chunks") or 0)
    if chunks <= 0:
        return _component(NOT_READY, "知识库已连接但没有可用分块")
    return _component(
        READY,
        f"知识库分块 {chunks} 条",
        chunks=chunks,
        version=value.get("version"),
    )


def _schema_component(value: dict[str, Any], error: str) -> dict[str, Any]:
    target = value.get("target", SCHEMA_VERSION)
    if error:
        return _component(
            NOT_READY, f"迁移版本探测异常：{error}", current=None, target=target
        )
    current = value.get("current")
    if current is None:
        return _component(
            NOT_READY,
            f"数据库尚未迁移（代码目标版本 v{target}）",
            current=None,
            target=target,
        )
    try:
        current_version = int(current)
        target_version = int(target)
    except (TypeError, ValueError) as exc:
        # R14：current/target 由数据库读出，原始值也不回显（只给类型名）。
        LOGGER.warning("结构版本不可解析：%s", type(exc).__name__, exc_info=True)
        return _component(
            NOT_READY,
            f"迁移版本不可解析：{type(exc).__name__}",
            current=current,
            target=target,
        )
    if current_version < target_version:
        return _component(
            NOT_READY,
            f"数据库版本 v{current_version} 低于代码目标 v{target_version}，需执行显式迁移",
            current=current_version,
            target=target_version,
        )
    if current_version > target_version:
        return _component(
            NOT_READY,
            f"数据库版本 v{current_version} 高于代码目标 v{target_version}，代码落后于库",
            current=current_version,
            target=target_version,
        )
    return _component(
        READY,
        f"数据库版本 v{current_version} 与代码目标一致",
        current=current_version,
        target=target_version,
    )


def _spider_component(value: dict[str, Any], error: str) -> dict[str, Any]:
    missing = [str(item) for item in (value.get("missing_dependencies") or [])]
    detail = {
        "installed": bool(value.get("installed")),
        "configured": bool(value.get("configured")),
        "missing_dependencies": missing,
        "proxy_mode": value.get("proxy_mode"),
    }
    if error:
        return _component(NOT_READY, f"采集通道探测异常：{error}", **detail)
    if not detail["installed"]:
        return _component(NOT_READY, "Spider_XHS 目录不存在", **detail)
    if missing:
        return _component(
            NOT_READY, "Spider_XHS 依赖缺失：" + "、".join(missing), **detail
        )
    if not detail["configured"]:
        return _component(
            NOT_READY,
            "小红书 Cookie 未配置（XHS_COOKIES 与 XHS_COOKIE_FILE 均为空）",
            **detail,
        )
    return _component(
        READY,
        "采集通道已配置；真实请求前仍需一次只读连通性验证",
        **detail,
    )


def _publisher_component(value: dict[str, Any], error: str) -> dict[str, Any]:
    detail = {
        "playwright_installed": bool(value.get("playwright_installed")),
        "cookie_configured": bool(value.get("cookie_configured")),
        "creator_cookie_ready": bool(value.get("creator_cookie_ready")),
        "publish_enabled": bool(value.get("publish_enabled")),
        "sandbox": bool(value.get("sandbox")),
        "base_url": value.get("base_url"),
    }
    if error:
        return _component(NOT_READY, f"发布通道探测异常：{error}", **detail)
    if not detail["playwright_installed"]:
        return _component(NOT_READY, "Playwright 未安装，无法启动浏览器", **detail)
    if detail["sandbox"]:
        return _component(
            DEGRADED,
            f"沙盒模式（{detail['base_url']}）：只做本地演练，不冒充真实可发布",
            **detail,
        )
    if not detail["publish_enabled"]:
        return _component(
            NOT_READY, "ENABLE_XHS_PUBLISH=false，真实发布开关关闭", **detail
        )
    if not detail["creator_cookie_ready"]:
        return _component(
            NOT_READY,
            "发布开关已开启但 Creator Cookie 缺失或失效（开关与真实能力不匹配）",
            **detail,
        )
    return _component(
        READY, "Playwright、发布开关与 Creator Cookie 均就绪", **detail
    )


def _publish_accounts_component(value: dict[str, Any], error: str) -> dict[str, Any]:
    """可发布账号组件：只暴露状态与计数；``ready`` 是就绪账号数，不是布尔值。"""
    status = str(value.get("status") or "unknown")
    accounts = int(value.get("accounts") or 0)
    ready = int(value.get("ready") or 0)
    if error:
        reason = f"发布账号探测异常：{error}"
    elif status == "ok":
        reason = f"可发布账号 {accounts} 个，Cookie 就绪 {ready} 个"
    elif status == "missing":
        reason = "尚未配置可发布账号（不影响其他能力，配置后自动恢复）"
    elif status == "degraded" and accounts and not ready:
        reason = f"可发布账号 {accounts} 个，但 Cookie 均未就绪（需重新扫码登录）"
    elif status == "degraded":
        reason = "没有可发布角色的账号，发布前需先扫码登录"
    else:
        reason = "发布账号状态未知（账号索引不可读）"
    return {
        "state": READY if status == "ok" and not error else DEGRADED,
        "reason": reason,
        "status": status,
        "accounts": accounts,
        "ready": ready,
    }


def _ops_gate_component(value: dict[str, Any], error: str) -> dict[str, Any]:
    if error:
        return _component(NOT_READY, f"运营门禁探测异常：{error}")
    failed = [str(item) for item in (value.get("failed") or [])]
    insufficient = [str(item) for item in (value.get("insufficient") or [])]
    gate = {
        "all_passed": bool(value.get("all_passed")),
        "failed": failed,
        "insufficient": insufficient,
        "decision": value.get("decision"),
    }
    if failed:
        return _component(
            NOT_READY,
            "运营门禁存在未通过项：" + "、".join(failed) + "（fail 必须停止相关动作）",
            gate=gate,
            gate_state="fail",
        )
    if insufficient:
        return _component(
            NOT_READY,
            "运营门禁证据不足（insufficient 不是通过）：" + "、".join(insufficient),
            gate=gate,
            gate_state="insufficient",
        )
    if not gate["all_passed"]:
        return _component(
            NOT_READY, "运营门禁未返回完整判定，不能视为通过", gate=gate, gate_state="unknown"
        )
    return _component(
        READY, "运营门禁七项条件全部 pass", gate=gate, gate_state="pass"
    )


def _credential_info() -> dict[str, Any]:
    """小红书 Cookie 的实际来源与加密能力（R4-09）。

    目的是让「我的 Cookie 到底走哪条路」可观测：环境变量（未加密、会被子进程
    继承）/ 文件 DPAPI 密文 / 历史明文 / 解不开（需重新扫码）/ 未配置。
    """
    try:
        source = settings.credential_source()
        encryption = settings.credential_encryption_available()
    except Exception:  # noqa: BLE001 - 自检信息不能反过来让健康检查失败
        LOGGER.warning("读取凭证来源失败", exc_info=True)
        return {
            "source": "unknown",
            "encryption_available": None,
            "reason": "credential_probe_failed",
        }
    info: dict[str, Any] = {"source": source, "encryption_available": encryption}
    if source == "env_unencrypted":
        info["warning"] = (
            "Cookie 来自未加密的 XHS_COOKIES 环境变量：DPAPI 文件加密未生效，"
            "且该明文会随环境变量被 Node/Playwright 子进程继承；"
            "建议清空该变量，让凭证只保存在 XHS_COOKIE_FILE"
        )
    if not encryption:
        from app.services.secret_store import protection_unavailable_reason

        info["reason"] = protection_unavailable_reason()
    return info


def _capability_component() -> dict[str, Any]:
    """反爬能力层快照：身份状态、风险账本、HTTP 观测数量（只读、不探测）。

    该组件恒为 READY：能力层不可用本身不等于服务不可用，但必须让身份、
    风控与观测在 /api/health 里可见，而不是只躺在采集失败日志里。
    """
    try:
        from app.services.xhs_capability import gate as capability_gate

        detail = capability_gate.snapshot()
        identity = detail.get("identity") or {}
        risk = detail.get("risk") or {}
        observed = detail.get("http") or {}
        reason = (
            f"采集身份={identity.get('state') or 'unknown'}；"
            f"风险={risk.get('status') or 'clear'}；"
            f"HTTP 观测={int(observed.get('total') or 0)} 条/24h"
        )
        if risk.get("blocked"):
            reason = f"{reason}；采集已阻断：{risk.get('reason') or ''}"
        return _component(READY, reason, detail=detail, blocked=bool(risk.get("blocked")))
    except Exception as exc:  # noqa: BLE001 - 能力层异常不能拖垮健康页
        return _component(READY, f"能力层不可用：{type(exc).__name__}")


def _components(
    values: dict[str, dict[str, Any]],
    errors: dict[str, str],
    request_scope: dict[str, Any] | None = None,
    credentials: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    credentials = credentials or _credential_info()
    spider = _spider_component(values["spider"], errors["spider"])
    # R4-09：把凭证来源挂在采集组件上。只做可见性，不改变组件状态
    # （走环境变量是一种显式选择，不代表采集不可用）。
    spider["credential_source"] = credentials.get("source")
    if credentials.get("source") == "env_unencrypted":
        spider["reason"] = (
            f"{spider['reason']}；Cookie 来自未加密的环境变量（XHS_COOKIES），文件加密未生效"
        )
    return {
        "database": _database_component(values["database"], errors["database"]),
        "knowledge": _knowledge_component(values["knowledge"], errors["knowledge"]),
        "schema": _schema_component(values["schema"], errors["schema"]),
        "spider": spider,
        "publisher": _publisher_component(values["publisher"], errors["publisher"]),
        "publish_accounts": _publish_accounts_component(
            values["publish_accounts"], errors["publish_accounts"]
        ),
        "ops_gate": _ops_gate_component(values["ops_gate"], errors["ops_gate"]),
        # 本机防护策略（security.md §5）：不是外部依赖探测，而是"防护是否真的生效"。
        # 绑到 0.0.0.0 时本层整体放行，必须在 ready 里降级可见，而不是只躺在日志里。
        "local_guard": _local_guard_component(request_scope),
        # R12：启动门禁。从上面已采集的 probe 值派生，不新增探测（detail 见
        # app/services/startup_gate.py 的 from_health）。
        "preflight": _preflight_component(values),
        # 反爬能力层：identity / risk / observation / publish truth 的只读汇总。
        "xhs_capability": _capability_component(),
    }


# --- 整体判定 -----------------------------------------------------------


def _overall_status(components: dict[str, dict[str, Any]]) -> str:
    for name in _HARD_COMPONENTS:
        if components[name]["state"] == NOT_READY:
            return NOT_READY
    if components["ops_gate"].get("gate_state") == "fail":
        return NOT_READY
    if any(item["state"] != READY for item in components.values()):
        return DEGRADED
    return READY


def _mode(components: dict[str, dict[str, Any]]) -> str:
    """real=真实采集与发布都就绪；sandbox=发布目标不是小红书；offline=其余本机离线。"""
    if settings.sandbox_publish:
        return MODE_SANDBOX
    if (
        components["spider"]["state"] == READY
        and components["publisher"]["state"] == READY
    ):
        return MODE_REAL
    return MODE_OFFLINE


def _blocking_reasons(components: dict[str, dict[str, Any]]) -> list[str]:
    return [
        f"{name}: {components[name]['reason']}"
        for name in COMPONENT_ORDER
        if components[name]["state"] != READY
    ]


def _liveness_payload(moment: datetime) -> dict[str, Any]:
    return {
        "status": "alive",
        "alive": True,
        "app": "即创",
        "pid": os.getpid(),
        "python": platform.python_version(),
        "platform": platform.system(),
        "started_at": _STARTED_AT.isoformat(),
        "uptime_seconds": round((moment - _STARTED_AT).total_seconds(), 3),
        "checked_at": moment.isoformat(),
    }


def _readiness_payload(
    components: dict[str, dict[str, Any]],
    moment: datetime,
    correlation_id: str,
    credentials: dict[str, Any] | None = None,
) -> dict[str, Any]:
    status = _overall_status(components)
    return {
        "ready": status == READY,
        "status": status,
        "mode": _mode(components),
        # R4-09：/ready 与 /api/health 共用同一套凭据来源口径，
        # 避免出现「健康页能看见 Cookie 走哪条路、就绪页看不见」。
        "credential_source": (credentials or {}).get("source"),
        "components": components,
        "blocking_reasons": _blocking_reasons(components),
        "checked_at": moment.isoformat(),
        "correlation_id": correlation_id,
        "limit": "就绪只代表本机能力判定；真实采集与真实发布仍需人工确认和真实样本验证",
    }


# --- 对外接口 -----------------------------------------------------------


def _request_correlation_id() -> str:
    """优先沿用当前请求链路的 correlation ID。

    ``CorrelationMiddleware`` 已把 ID 写进 ``run_context``；健康检查如果每次
    自己新生成一个，响应里的 ID 与访问日志里的 ID 就对不上，排障时无法把
    「用户看到的这一次 /ready 503」和具体日志行关联起来。拿不到上下文
    （后台线程、脚本直接调用）时才退化为新 ID。
    """
    try:
        from app.services import run_context

        current = str(getattr(run_context.current(), "correlation_id", "") or "")
        if current:
            return current
    except (ImportError, AttributeError, RuntimeError):  # 取上下文失败不能反过来让健康检查失败
        pass
    return _correlation_id()


def liveness_snapshot() -> dict[str, Any]:
    """存活状态：只要进程能执行到这里就是 alive，不做任何外部探测。"""
    moment = _now()
    payload = _liveness_payload(moment)
    payload["correlation_id"] = _request_correlation_id()
    return payload


def readiness_snapshot(request_scope: dict[str, Any] | None = None) -> dict[str, Any]:
    """就绪状态：按能力分别判定，blocking_reasons 说明每一项为什么没就绪。

    ``request_scope`` 传入 ASGI scope 的 server/client 二元组时，local_guard
    能按真实 bind 地址判定是否暴露在通配网卡上（不传则按 fail-closed 本机处理）。
    """
    values, errors = _collect()
    credentials = _credential_info()
    components = _components(values, errors, request_scope, credentials)
    return _readiness_payload(components, _now(), _request_correlation_id(), credentials)


def health_snapshot(request_scope: dict[str, Any] | None = None) -> dict[str, Any]:
    """/api/health 的完整响应：兼容旧字段 + 存活/就绪/模式/能力。"""
    values, errors = _collect()
    credentials = _credential_info()
    components = _components(values, errors, request_scope, credentials)
    moment = _now()
    correlation_id = _request_correlation_id()
    readiness = _readiness_payload(components, moment, correlation_id, credentials)
    liveness = _liveness_payload(moment)
    liveness["correlation_id"] = correlation_id
    return {
        # --- 兼容字段：app/static/app.js 的 loadHealth() 与既有测试依赖 ---
        "status": readiness["status"],
        "app": "即创",
        "schema": values["schema"],
        "rag": values["knowledge"],
        "xhs": values["spider"],
        "publisher": values["publisher"],
        "web_models": values["web_models"],
        "engagement": values["engagement"],
        # --- 新增字段 ---
        "liveness": liveness,
        "readiness": {
            key: readiness[key]
            for key in (
                "ready",
                "status",
                "mode",
                "blocking_reasons",
                "checked_at",
                "correlation_id",
                "limit",
                "credential_source",
            )
        },
        "mode": readiness["mode"],
        "components": components,
        # 顶层便捷字段：能力层快照（等同 components["xhs_capability"]["detail"]）。
        "xhs_capability": components["xhs_capability"].get("detail") or {},
        # R3：本机安全防护的实际生效策略（是否强制、允许的 host、是否要求客户端头）。
        # 正式状态见 components["local_guard"]（degraded 会进 blocking_reasons）；
        # 这里保留顶层字段给既有前端/运维脚本按老路径读取。
        "local_guard": _local_guard_policy(request_scope),
        # R4-09：小红书 Cookie 的实际来源（env_unencrypted / dpapi / plaintext_file /
        # undecryptable / unreadable / absent）与是否具备真正的静态加密能力。
        # 环境变量优先是既有契约，这里只负责「让它可见」，不改优先级。
        "credential_source": credentials.get("source"),
        "credentials": credentials,
        "blocking_reasons": readiness["blocking_reasons"],
        "correlation_id": correlation_id,
        "checked_at": moment.isoformat(),
    }


def _local_guard_component(
    request_scope: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """把本机防护策略折成 component：degraded 会进 blocking_reasons 和 /ready。"""
    policy = _local_guard_policy(request_scope)
    if policy.get("error"):
        return _component(
            DEGRADED, "读取本机防护策略失败，无法确认防护是否生效", policy=policy
        )
    if not policy.get("enforced"):
        return _component(
            DEGRADED,
            f"服务绑定在 {policy.get('bind_host') or '通配地址'}，本机防护已整体放行"
            "（只剩访问令牌模式在挡）",
            policy=policy,
        )
    warnings = [str(item) for item in (policy.get("warnings") or [])]
    if warnings:
        return _component(
            DEGRADED, "本机防护策略告警：" + "；".join(warnings[:2]), policy=policy
        )
    hosts = policy.get("allowed_hosts") or []
    return _component(
        READY, f"本机防护生效（白名单 {len(hosts)} 个 host）", policy=policy
    )


def _preflight_component(values: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """把启动门禁结论折成第 8 个组件（R12）。

    与 ``scripts/preflight.py --block-on-fail`` 共用 :mod:`app.services.startup_gate`
    的判定，因此「命令行说能启动」和「/ready 说能启动」不会互相矛盾。
    这里只用已采集的 probe 值派生，不额外探测端口与浏览器二进制：端口在服务内部
    必然被自己占用，浏览器二进制只适合启动前的本地门禁。
    """
    from app.services import startup_gate

    try:
        gate = startup_gate.from_health(values)
    except Exception as exc:  # noqa: BLE001 - 健康检查不能因为门禁自身异常而 500
        _log_suppressed_error("启动门禁评估失败", exc)
        return _component(DEGRADED, f"启动门禁评估失败：{type(exc).__name__}")

    blocking = gate.get("blocking") or []
    warnings = gate.get("warnings") or []
    extra = {
        "checks": gate.get("checks") or [],
        "blocking": [str(item.get("detail")) for item in blocking],
        "warnings": [str(item.get("detail")) for item in warnings],
    }
    if blocking:
        detail = "；".join(
            f"{item.get('label')}：{item.get('detail')}" for item in blocking[:3]
        )
        return _component(NOT_READY, f"启动门禁未通过：{detail}", **extra)
    if warnings:
        detail = "；".join(
            f"{item.get('label')}：{item.get('detail')}" for item in warnings[:3]
        )
        return _component(DEGRADED, f"启动门禁有警告：{detail}", **extra)
    return _component(
        READY,
        f"启动门禁 {len(gate.get('checks') or [])} 项全部通过",
        **extra,
    )


def _local_guard_policy(request_scope: dict[str, Any] | None = None) -> dict[str, Any]:
    """给 /api/health 用的本机防护策略快照；读不到时降级为可识别的错误标记。"""
    from app.services import local_guard

    try:
        return local_guard.describe_policy(request_scope)
    except Exception:  # noqa: BLE001 - 自检信息不能反过来让健康检查失败
        LOGGER.warning("读取本机防护策略失败", exc_info=True)
        return {"enforced": None, "error": "describe_policy_failed"}


def publish_blocking_reasons(
    components: dict[str, dict[str, Any]] | None = None,
) -> list[str]:
    """真实发布前检查：返回空列表才允许启动发布 worker。

    供发布路由在未就绪时返回明确的阻断原因（而不是笼统失败）；
    未传入 components 时现场探测一次。
    """
    if components is None:
        values, errors = _collect()
        components = _components(values, errors)
    reasons: list[str] = []
    publisher = components["publisher"]
    if publisher["state"] != READY:
        reasons.append(str(publisher["reason"]))
    gate = components["ops_gate"]
    if gate.get("gate_state") == "fail":
        reasons.append(str(gate["reason"]))
    if not reasons and settings.sandbox_publish:
        reasons.append("沙盒模式：publish_base_url 非小红书域名，不允许对外真实发布")
    return list(dict.fromkeys(reasons))
