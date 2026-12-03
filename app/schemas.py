from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator


class ProfileInput(BaseModel):
    accounts: list[str] = Field(default_factory=lambda: ["小红书"])
    long_term_theme: str = ""
    audience: str = ""
    ninety_day_goal: str = ""
    capacity: str = ""
    brand_voice: str = ""
    content_boundaries: str = ""


class ProfileSuggestInput(BaseModel):
    long_term_theme: str = Field(min_length=2, max_length=200)
    audience: str = Field(min_length=2, max_length=200)


class RetrievalInput(BaseModel):
    query: str = Field(min_length=2, max_length=500)
    top_k: int = Field(default=6, ge=1, le=8)
    include_unverified: bool = False


class XhsSearchInput(BaseModel):
    keyword: str = Field(min_length=1, max_length=80)
    limit: int = Field(default=10, ge=1, le=100)
    sort: int = Field(default=0, ge=0, le=4)


class XhsCollectInput(BaseModel):
    """用户 / 关键词 / 领域三项并列，全部选填，至少填一项。"""

    user: str = Field(default="", max_length=80)
    user_mode: str = Field(default="exact", pattern="^(exact|fuzzy)$")
    keyword: str = Field(default="", max_length=100)
    domain: str = Field(default="", max_length=100)
    limit: int = Field(default=10, ge=1, le=100)
    sort: int = Field(default=0, ge=0, le=4)


class XhsUserSearchInput(BaseModel):
    """按用户搜索：平台只有一个 keyword，精准/模糊是结果排序策略。"""

    query: str = Field(min_length=1, max_length=80)
    mode: str = Field(default="fuzzy", pattern="^(exact|fuzzy)$")
    limit: int = Field(default=15, ge=1, le=30)


class SignalImportInput(BaseModel):
    keyword: str = ""
    title: str
    content: str = ""
    author: str = ""
    url: str = ""
    source_id: str = ""
    platform: str = "xiaohongshu"
    content_format: str = "image_text"
    metrics: dict[str, Any] = Field(default_factory=dict)


class TopicGenerateInput(BaseModel):
    focus: str = Field(default="", max_length=200)
    limit: int = Field(default=5, ge=1, le=5)
    target_metric: str = Field(
        default="save_rate",
        pattern="^(save_rate|like_rate|valid_comment_rate|share_rate)$",
    )
    # 默认同步返回，兼容脚本与老调用；页面传 true 走后台任务 + 进度轮询。
    background: bool = False


class JobCreateInput(BaseModel):
    topic_card_id: int
    # 页面建任务时先拿模板初稿跳转内容工厂，豆包初稿在后台补全。
    background: bool = False


class JobBatchCreateInput(BaseModel):
    topic_card_ids: list[int] = Field(min_length=1, max_length=20)
    background: bool = True


class JobUpdateInput(BaseModel):
    selected_title: Optional[str] = None
    selected_hook: Optional[str] = None
    body: Optional[str] = None
    status: Optional[str] = None
    publish_mode: Optional[str] = Field(default=None, pattern="^(text_image|image_text)$")
    tags: Optional[list[str]] = None


class PublishPrepareInput(BaseModel):
    content_job_id: int
    account_id: str = Field(default="", max_length=100)
    mode: str = Field(default="dry_run", pattern="^(dry_run|live)$")
    publish_form: str = Field(default="image_text", pattern="^(image_text|image_only)$")
    browser_account_confirmation: bool = False
    account_key: str = Field(default="", max_length=100)


class PublishAccountDecisionInput(BaseModel):
    decision: str = Field(pattern="^(confirm|switch)$")
    creator_name: str = Field(default="", max_length=100)


class CopyPolishInput(BaseModel):
    goal: str = Field(default="", max_length=200)
    preserve_facts: bool = True


class PublishConfirmInput(BaseModel):
    confirmation: str = Field(pattern="^CONFIRM_PUBLISH$")
    creator_confirmed: bool = False
    creator_name: str = Field(default="", max_length=100)


class PublishResolveInput(BaseModel):
    resolution: str = Field(pattern="^(published|not_published|cancelled)$")
    resolved_by: str = Field(min_length=1, max_length=100)
    note: str = Field(default="", max_length=500)


class PublishOutcomeInput(BaseModel):
    """回收数据录入。

    V2-1-03：窗口只允许 24/72/168 小时；计数必须是非负整数（缺失用 null，不能补 0）；
    来源等级只允许 A/B/C/D。account_id/content_id 仅作一致性校验输入，
    真正的账号与内容由服务端从发布会话派生（不一致直接拒绝）。
    """

    window_hours: Literal[24, 72, 168]
    counts: dict[str, Any] = Field(default_factory=dict)
    metrics_source: str = Field(default="manual", max_length=50)
    source_tier: Literal["A", "B", "C", "D"] = "C"
    content_id: Optional[str] = Field(default=None, max_length=100)
    account_id: Optional[str] = Field(default=None, max_length=100)

    @field_validator("counts")
    @classmethod
    def _counts_are_non_negative_ints(cls, value: dict[str, Any]) -> dict[str, Any]:
        for name, raw in value.items():
            if raw is None:
                continue
            if isinstance(raw, bool) or not isinstance(raw, int):
                raise ValueError(f"计数 {name} 必须是整数或 null，收到 {type(raw).__name__}")
            if raw < 0:
                raise ValueError(f"计数 {name} 不能为负数")
        return value


class PublishExperimentInput(BaseModel):
    posts_per_day: int = Field(ge=0, le=2)
    reason: str = Field(min_length=1, max_length=300)
    min_interval_minutes: Optional[int] = Field(default=None, ge=60, le=1440)
    activated_by: str = Field(default="human", max_length=100)


class BehaviorBudgetInput(BaseModel):
    task_type: str = Field(pattern="^(collect|observe|publish|gray_readonly)$")
    daily_limit: int = Field(ge=0, le=500)
    cooldown_minutes: int = Field(ge=0, le=1440)
    max_attempts: int = Field(default=2, ge=1, le=5)
    backoff_minutes: int = Field(default=30, ge=0, le=1440)


class WebModelGenerateInput(BaseModel):
    content_job_id: int
    provider: str = Field(pattern="^(gemini|chatgpt)$")


class XhsCookieInput(BaseModel):
    cookies: str = Field(min_length=10, max_length=50000)


class KnowledgeImportSignalInput(BaseModel):
    chunk_ids: list[str] = Field(min_length=1, max_length=20)


class EngagementPreviewInput(BaseModel):
    title: str = Field(default="", max_length=200)
    hook: str = Field(default="", max_length=2000)
    body: str = Field(default="", max_length=30000)
    audience: str = Field(default="", max_length=1000)
    platform: str = Field(default="xiaohongshu", max_length=50)
    content_format: str = Field(default="image_text", max_length=50)
    stage: str = Field(default="draft", pattern="^(topic|title|draft|final|signal)$")


class TrendTaskInput(BaseModel):
    keywords: list[str] = Field(min_length=1, max_length=10)
    content_types: list[str] = Field(default_factory=lambda: ["image", "video"])
    time_window: str = Field(default="24h", pattern="^(24h|72h|7d)$")
    limit: int = Field(default=20, ge=1, le=20)
    account_theme: str = Field(default="", max_length=200)
    refresh_policy: str = Field(default="daily", pattern="^(daily|hourly|manual)$")
    manual_review_required: bool = True


class TrendIngestInput(BaseModel):
    notes: list[dict[str, Any]] = Field(min_length=1, max_length=200)
    window_minutes: int = Field(default=1440, ge=1, le=10080)
    captured_at: Optional[str] = None


class TrendScoreInput(BaseModel):
    """趋势评分请求。

    V2-1-05：`observation_window` 是业务窗口（24h/72h/7d），
    `snapshot_bucket_minutes` 是快照分桶粒度，两者不再混用。
    `window_minutes` 保留用于兼容旧调用方，新调用方应使用前两个字段。
    """

    observation_window: Optional[Literal["24h", "72h", "7d"]] = None
    snapshot_bucket_minutes: int = Field(default=1440, ge=1, le=10080)
    window_minutes: Optional[int] = Field(default=None, ge=1, le=10080)
    keywords: list[str] = Field(default_factory=list)
    account_theme: str = Field(default="", max_length=200)
    own_topics: list[str] = Field(default_factory=list)


class TrendDecisionInput(BaseModel):
    decision: str = Field(
        pattern="^(observe_only|to_topic|to_template_research|ignore)$"
    )
    note: str = Field(default="", max_length=500)
    # 记录真实人工确认人；缺省保持旧行为
    decided_by: str = Field(default="human", max_length=80)
    observation_window: Optional[Literal["24h", "72h", "7d"]] = None
    snapshot_bucket_minutes: int = Field(default=1440, ge=1, le=10080)
    window_minutes: Optional[int] = Field(default=None, ge=1, le=10080)


class TemplateConfirmInput(BaseModel):
    confirmed_by: str = Field(min_length=1, max_length=100)
    note: str = Field(default="", max_length=500)
    observation_window: Optional[Literal["24h", "72h", "7d"]] = None
    snapshot_bucket_minutes: int = Field(default=1440, ge=1, le=10080)
    window_minutes: Optional[int] = Field(default=None, ge=1, le=10080)


class TrendTopicInput(BaseModel):
    confirmed_by: str = Field(min_length=1, max_length=100)
    note: str = Field(default="", max_length=500)
    angle: str = Field(default="", max_length=200)
    observation_window: Optional[Literal["24h", "72h", "7d"]] = None
    snapshot_bucket_minutes: int = Field(default=1440, ge=1, le=10080)
    window_minutes: Optional[int] = Field(default=None, ge=1, le=10080)


class TemplateRejectInput(BaseModel):
    rejected_by: str = Field(min_length=1, max_length=100)
    note: str = Field(default="", max_length=500)


class AccountRecommendInput(BaseModel):
    keyword: str = Field(min_length=1, max_length=60)
    limit: int = Field(default=8, ge=1, le=20)


class WatchTargetInput(BaseModel):
    """目标账号录入。

    V2-1-01：`account_id` 是系统内部稳定键；`platform_user_id` 才是平台用户 ID；
    `source_url` 只用于解析，不直接当平台 ID 使用。
    """

    account_id: str = Field(min_length=1, max_length=100)
    platform_user_id: str = Field(default="", max_length=100)
    identity_source: str = Field(default="manual", pattern="^(manual|url|reused)$")
    display_name: str = Field(default="", max_length=100)
    source_url: str = Field(default="", max_length=500)
    purpose: str = Field(default="", max_length=200)
    industry: str = Field(default="", max_length=100)
    refresh_policy: str = Field(
        default="daily", pattern="^(manual|hourly|every_6h|daily)$"
    )
    analysis_allowed: bool = True


class WatchTargetUpdateInput(BaseModel):
    display_name: Optional[str] = Field(default=None, max_length=100)
    platform_user_id: Optional[str] = Field(default=None, max_length=100)
    source_url: Optional[str] = Field(default=None, max_length=500)
    purpose: Optional[str] = Field(default=None, max_length=200)
    industry: Optional[str] = Field(default=None, max_length=100)
    refresh_policy: Optional[str] = Field(
        default=None, pattern="^(manual|hourly|every_6h|daily)$"
    )
    analysis_allowed: Optional[bool] = None


class AccountCaptureInput(BaseModel):
    notes: list[dict[str, Any]] = Field(default_factory=list, max_length=50)
    account: dict[str, Any] = Field(default_factory=dict)
    captured_at: Optional[str] = None
    source: str = Field(default="manual", max_length=50)


class AccountTopicProposalInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    angle: str = Field(default="", max_length=500)
    content_function: str = Field(default="", max_length=50)
    audience: str = Field(default="", max_length=100)
    user_problem: str = Field(default="", max_length=300)
    days: int = Field(default=30)
    note: str = Field(default="", max_length=500)


class TopicProposalConfirmInput(BaseModel):
    confirmed_by: str = Field(min_length=1, max_length=100)
    note: str = Field(default="", max_length=500)


class ProviderSelectionInput(BaseModel):
    preset: str = Field(default="", max_length=40)
    model: str = Field(default="", max_length=200)
    api_key: str = Field(default="", max_length=800)
    base_url: str = Field(default="", max_length=400)
    timeout_s: int | None = Field(default=None, ge=5, le=300)
    enabled: bool | None = None
    clear_key: bool = False
    allow_insecure: bool = False


class ProviderTestInput(BaseModel):
    preset: str = Field(default="", max_length=40)
    model: str = Field(default="", max_length=200)
    api_key: str = Field(default="", max_length=800)
    base_url: str = Field(default="", max_length=400)
    allow_insecure: bool = False


class WorkspaceUpdateInput(BaseModel):
    api_key: str = Field(default="", max_length=800)
    account_style: dict[str, Any] = Field(default_factory=dict)
    providers: dict[str, Any] = Field(default_factory=dict)


class ImageGenerateInput(BaseModel):
    count: int = Field(default=3, ge=1, le=9)
    style: str = Field(default="", max_length=60)
    prompt: str = Field(default="", max_length=600)
    mode: str = Field(default="single", pattern=r"^(single|image_set)$")


class ImageRegenerateInput(BaseModel):
    index: int = Field(default=1, ge=1, le=9)
    count: int = Field(default=3, ge=1, le=9)
    role: str = Field(default="", max_length=40)
    style: str = Field(default="", max_length=60)
    prompt: str = Field(default="", max_length=600)
    replace_asset_id: Optional[int] = None


class ImageQualityScoreInput(BaseModel):
    manual_score: int = Field(ge=1, le=10)


class AssetSelectionInput(BaseModel):
    asset_ids: list[int] = Field(default_factory=list)
    cover_asset_id: Optional[int] = None


class AssetOrderInput(BaseModel):
    asset_ids: list[int] = Field(default_factory=list)


class AssetLabelInput(BaseModel):
    asset_ids: Optional[list[int]] = None


class VisionAnalyzeInput(BaseModel):
    image_url: str = Field(default="", max_length=2000)
    job_id: Optional[int] = None
    focus: str = Field(default="", max_length=500)


class VisualDirectionInput(BaseModel):
    refresh: bool = False


class CalendarCreateInput(BaseModel):
    job_id: int
    planned_at: str = Field(min_length=10, max_length=40)
    status: str = Field(default="idea", max_length=20)
    channel: str = Field(default="xiaohongshu", max_length=40)
    note: str = Field(default="", max_length=1000)


class CalendarUpdateInput(BaseModel):
    planned_at: Optional[str] = Field(default=None, max_length=40)
    status: Optional[str] = Field(default=None, max_length=20)
    channel: Optional[str] = Field(default=None, max_length=40)
    note: Optional[str] = Field(default=None, max_length=1000)


class MetricCaptureInput(BaseModel):
    window_hours: int = Field(default=24)
    session_id: str = Field(default="", max_length=80)
    note_url: str = Field(default="", max_length=2000)
    cover_asset_id: Optional[int] = None


class MetricManualInput(BaseModel):
    window_hours: int = Field(default=24)
    values: dict[str, int] = Field(default_factory=dict)
    note_url: str = Field(default="", max_length=2000)
    cover_asset_id: Optional[int] = None


class CreatorCookieInput(BaseModel):
    cookie: str = Field(min_length=1, max_length=200_000)
    note: str = Field(default="", max_length=500)


class LoginAccountInput(BaseModel):
    key: str = Field(min_length=1, max_length=80)


class LoginAccountCreateInput(BaseModel):
    label: str = Field(min_length=1, max_length=80)


class RecoverySkipInput(BaseModel):
    """标记跳过复盘任务：reason 只允许 no_data / duplicate / manual_skip。"""

    reason: str = ""
    note: str = ""
