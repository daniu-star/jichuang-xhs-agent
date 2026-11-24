from __future__ import annotations

import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

LOGGER = logging.getLogger(__name__)

# 环境变量里的凭证会绕开 DPAPI 静态加密；只在第一次生效时告警，避免每次读配置刷屏。
_ENV_CREDENTIAL_WARNED = False


@dataclass(frozen=True)
class Settings:
    root: Path = ROOT
    data_dir: Path = Path(os.getenv("JICHUANG_DATA_DIR", ROOT / "data"))
    knowledge_dir: Path = Path(
        os.getenv(
            "JICHUANG_KNOWLEDGE_DIR",
            ROOT / "知识库" / "即创_个人新媒体运营Agent_混合RAG知识库_V1.0",
        )
    )
    spider_dir: Path = ROOT / "vendor" / "Spider_XHS"
    xhs_cookie_file: str = os.getenv(
        "XHS_COOKIE_FILE", str(ROOT / "data" / "xhs_cookies.txt")
    ).strip()
    xhs_proxy: str = os.getenv("XHS_PROXY", "").strip()
    enable_xhs_publish: bool = os.getenv("ENABLE_XHS_PUBLISH", "false").lower() == "true"
    playwright_channel: str = os.getenv("PLAYWRIGHT_CHANNEL", "chromium").strip()
    playwright_headless: bool = os.getenv("PLAYWRIGHT_HEADLESS", "false").lower() == "true"
    # 可选：指定 Chromium 可执行文件，用于浏览器构建与 playwright 版本不匹配的环境
    playwright_executable: str = os.getenv(
        "PLAYWRIGHT_CHROMIUM_EXECUTABLE", ""
    ).strip()
    # 发布目标站点；指向本地模拟页时进入沙盒模式，不会访问真实小红书
    publish_base_url: str = (
        os.getenv("XHS_PUBLISH_BASE_URL", "https://www.xiaohongshu.com").strip()
        or "https://www.xiaohongshu.com"
    )
    # 灰度模式：readonly=只做观察采集，publish=低频发布灰度，空=正常
    gray_mode: str = os.getenv("XHS_GRAY_MODE", "").strip().lower()
    # 安全模式：默认关闭自动发布点击。平台只准备内容和发布包，由人工在小红书完成发布。
    allow_auto_publish: bool = (
        os.getenv("JICHUANG_ALLOW_AUTO_PUBLISH", "false").lower() == "true"
    )
    # 人类模拟动作幅度系数：1.0 为真实节奏，沙盒模式会自动压缩
    playwright_action_scale: float = float(
        os.getenv("PLAYWRIGHT_ACTION_SCALE", "1.0") or 1.0
    )
    enable_web_models: bool = os.getenv("ENABLE_WEB_MODELS", "true").lower() == "true"
    web_model_headless: bool = os.getenv("WEB_MODEL_HEADLESS", "false").lower() == "true"
    web_model_timeout_seconds: int = int(
        os.getenv("WEB_MODEL_TIMEOUT_SECONDS", "300")
    )
    web_model_cookie_file: Path = Path(
        os.getenv("WEB_MODEL_COOKIE_FILE", ROOT / "(2).env")
    )
    # 每日运营定时任务（6.2）：默认开启，测试环境在 conftest 里关闭
    enable_scheduler: bool = os.getenv("ENABLE_SCHEDULER", "true").lower() == "true"
    scheduler_tick_seconds: int = int(os.getenv("SCHEDULER_TICK_SECONDS", "60") or 60)
    # 定时热点采集使用的关键词，逗号分隔；为空时不会自动跑采集
    trend_keywords: str = os.getenv("TREND_KEYWORDS", "").strip()
    # 10.1 本机访问边界（任务书 P0-06 / V2-0-04）：
    #   loopback=只允许本机访问敏感接口；token=在本机判定之上再要求本地访问令牌。
    #   未知取值按失败关闭处理（拒绝全部敏感操作），不提供任何测试专用放行模式。
    access_mode: str = (
        os.getenv("JICHUANG_ACCESS_MODE", "loopback").strip().lower() or "loopback"
    )
    access_token: str = os.getenv("JICHUANG_ACCESS_TOKEN", "").strip()

    @property
    def app_db(self) -> Path:
        return self.data_dir / "jichuang.db"

    @property
    def knowledge_db(self) -> Path:
        return self.knowledge_dir / "data" / "hybrid_rag.sqlite"

    @property
    def browser_profile_dir(self) -> Path:
        return self.data_dir / "browser-profile"

    def account_browser_profile(self, account_id: str = "") -> Path:
        """5.5.8：不同账号必须使用独立 Profile，禁止共享持久化目录。"""
        account = re.sub(r"[^0-9A-Za-z_\-]", "", (account_id or "").strip())
        if not account:
            return self.browser_profile_dir
        return self.data_dir / "browser-profiles" / account

    @property
    def publish_sessions_dir(self) -> Path:
        return self.data_dir / "publish_sessions"

    @property
    def web_model_profiles_dir(self) -> Path:
        return self.data_dir / "web-model-profiles"

    @property
    def web_model_runs_dir(self) -> Path:
        return self.data_dir / "web_model_runs"

    @property
    def assets_dir(self) -> Path:
        return self.data_dir / "assets"

    @property
    def xhs_cookie_login_dir(self) -> Path:
        return self.data_dir / "xhs_cookie_login"

    @property
    def xhs_login_profile_dir(self) -> Path:
        return self.data_dir / "xhs-login-profile"

    @property
    def sandbox_publish(self) -> bool:
        """base_url 不是小红书正式域名时视为沙盒演练，绝不允许对外发布。"""
        host = self.publish_base_url.lower()
        return "xiaohongshu.com" not in host

    @property
    def xhs_cookies(self) -> str:
        # 优先级保持既有契约（env 优先），但 env 生效时必须可见：它会绕开
        # DPAPI 静态加密，而且明文会随 os.environ 被 Node/Playwright 子进程继承。
        global _ENV_CREDENTIAL_WARNED
        direct = os.getenv("XHS_COOKIES", "").strip()
        if direct:
            if not _ENV_CREDENTIAL_WARNED:
                _ENV_CREDENTIAL_WARNED = True
                LOGGER.warning(
                    "XHS_COOKIES 环境变量生效：本次运行使用未加密的环境变量凭证，"
                    "文件加密（DPAPI）不会生效，且该值会随环境变量被子进程继承；"
                    "如无必要请清空它，让凭证只保存在 XHS_COOKIE_FILE（%s）。"
                    "当前来源可用 /api/health 的 credential_source 查看。",
                    self.xhs_cookie_file or "<未配置>",
                )
            return _clean_cookie_text(direct)
        if not self.xhs_cookie_file:
            return ""
        # 文件可能是 dpapi: 密文（R3 起写路径加密），读取统一走 secret_store：
        # 兼容历史明文，并在读到明文时就地加密重写（best-effort，失败不影响读取）。
        from app.services.secret_store import read_secret_text

        return _clean_cookie_text(read_secret_text(self.xhs_cookie_file))

    def credential_source(self) -> str:
        """小红书 Cookie 的实际来源（供 /api/health 与 doctor 展示）。

        - ``env_unencrypted``：来自 ``XHS_COOKIES`` 环境变量，未加密、且会被子进程继承；
        - ``dpapi``：来自 ``XHS_COOKIE_FILE`` 的 DPAPI 密文；
        - ``plaintext_file``：文件仍是历史明文（懒迁移尚未成功）；
        - ``undecryptable``：密文解不开（换机器/换 Windows 用户，需要重新扫码）；
        - ``unreadable`` / ``absent``：读不到 / 未配置。
        """
        if os.getenv("XHS_COOKIES", "").strip():
            return "env_unencrypted"
        if not self.xhs_cookie_file:
            return "absent"
        from app.services.secret_store import secret_text_state

        state = secret_text_state(self.xhs_cookie_file)
        return {
            "protected": "dpapi",
            "plaintext": "plaintext_file",
            "missing": "absent",
        }.get(state, state)

    def credential_encryption_available(self) -> bool:
        """本机是否有真正的静态加密能力（仅 Windows DPAPI）。"""
        from app.services.secret_store import protection_available

        return protection_available()

    def web_model_cookies(self, provider: str) -> str:
        path = self.web_model_cookie_file
        if not path.exists() or not path.is_file():
            return ""
        prefixes = {
            "gemini": ("gemini cookie", "gemini_cookie"),
            "chatgpt": ("chat gpt", "chatgpt_cookie", "chatgpt cookie"),
        }.get(provider, ())
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            clean = line.strip()
            if not clean or clean.startswith("#") or "=" not in clean:
                continue
            name, value = clean.split("=", 1)
            normalized = name.strip().lower().replace("：", ":")
            if any(normalized.startswith(prefix) for prefix in prefixes):
                return _clean_cookie_text(value.strip().strip('"').strip("'"))
        return ""


def _clean_cookie_text(raw: str) -> str:
    clean = re.sub(r"^```[^\n]*\n?|\n?```$", "", raw.strip()).strip()
    if clean.lower().startswith("cookie:"):
        clean = clean.split(":", 1)[1].strip()
    return clean


settings = Settings()
