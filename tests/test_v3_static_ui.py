from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "app" / "static" / "index.html").read_text(encoding="utf-8")
APP_JS = (ROOT / "app" / "static" / "app.js").read_text(encoding="utf-8")
OPS_JS = (ROOT / "app" / "static" / "app-ops.js").read_text(encoding="utf-8")


def _backend_source() -> str:
    """后端源码合并文本。

    `app/main.py` 正在按路由拆到 `app/routes/`，把契约断言绑死在单文件上会让
    拆分途中的正确重构变成测试失败。这里把两个位置都算后端源码，断言的是
    「能力仍在后端实现里」，而不是「某个具体文件没被改过」。
    """
    sources = [ROOT / "app" / "main.py"]
    routes = ROOT / "app" / "routes"
    if routes.is_dir():
        sources.extend(sorted(routes.glob("*.py")))
    return "\n".join(path.read_text(encoding="utf-8") for path in sources if path.is_file())



def test_v3_removed_fake_overview_and_old_topics_view():
    assert 'id="view-today"' not in HTML
    assert 'id="view-topics"' not in HTML
    assert 'data-view="today"' not in HTML
    assert 'data-view="topics"' not in HTML
    assert "运营总览" not in HTML
    assert "运营总览" not in APP_JS


def test_v3_primary_navigation_matches_page_meta():
    nav_views = set(re.findall(r'data-view="([a-z]+)"', HTML))
    meta_block = APP_JS.split("const pageMeta = {", 1)[1].split("};", 1)[0]
    meta_views = set(re.findall(r"([a-z]+):\[", meta_block))
    assert nav_views == meta_views
    assert "signals" in nav_views and "trends" in nav_views


def test_v3_signals_combined_collection_contract():
    for required in (
        'id="signal-user"',
        'id="signal-user-mode"',
        'id="signal-keyword"',
        'id="signal-domain"',
        'id="signal-collect"',
        'id="collection-run-list"',
        'id="collection-clear"',
        'id="signal-feed-title"',
    ):
        assert required in HTML
    assert "/api/xhs/collect" in APP_JS
    assert "/api/collection/runs" in APP_JS
    # R3 起引导弹窗明确提供「稍后配置，先看看」出口（验收快照
    # loop/rounds/R3/accept-raw.json: onboarding_later_button_count=1、
    # onboarding_visible_after=false），旧断言「不得存在 dismiss」已随产品决策作废。
    assert 'id="onboarding-later"' in HTML
    assert 'id="onboarding-configure"' in HTML
    assert "jic_create_onboarding_skipped" in APP_JS


def test_v3_factory_and_publish_preview_contract():
    for required in (
        'id="factory-images"',
        'id="generate-images"',
        'id="go-publish-center"',
        'id="vision-image-url"',
        'id="preview-title"',
        'id="preview-tags"',
        'id="publish-preview-title"',
        'id="publish-preview-cover"',
        'id="phone-publish"',
        'id="publish-issues"',
        'id="account-modal"',
        'id="account-modal-close"',
        'id="publish-saved-account"',
        'id="onboarding-modal"',
        'id="provider-modal"',
        'id="creator-modal"',
    ):
        assert required in HTML
    assert "/api/jobs/${currentJob.id}/images/generate" in APP_JS
    assert 'id="image-set-plan"' in HTML
    assert 'id="publish-safety"' in HTML
    assert 'id="download-publish-package"' in HTML
    assert '<option value="9"' in HTML
    assert 'mode:"image_set"' in APP_JS
    assert "function renderImageSetPlan" in APP_JS
    assert "/api/vision/analyze" in APP_JS
    assert "/visual-direction" in APP_JS
    assert "function requestVisualDirection" in APP_JS
    assert "function renderVisualDirection" in APP_JS
    assert "refresh-visual-direction" in APP_JS
    assert "pendingPublishJobId" in APP_JS
    assert "data-go-factory" in APP_JS
    assert "function collectPublishIssues" in APP_JS
    assert "function startPublishSession" in APP_JS
    assert "data-publish-fix-all" in APP_JS


def test_v3_publish_safety_ids_preserved():
    for required in (
        'id="gate-checks"',
        'id="preflight-checks"',
        'id="refresh-gate"',
        'id="publish-calendar"',
        'id="unknown-list"',
        'id="recovery-list"',
        'id="outcome-session"',
        'id="confirm-modal"',
    ):
        assert required in HTML


def test_v3_static_assets_are_versioned():
    for required in (
        "/static/styles.css?v=20261106-v5",
        "/static/styles-v2.css?v=20261106-v5",
        "/static/ui.js?v=20261106-v5",
        "/static/app.js?v=20261106-v5",
        "/static/app-ops.js?v=20261106-v5",
    ):
        assert required in HTML
    assert 'class="build-tag"' in HTML
    assert "V3.0 · 2026-11-06" in HTML


def test_v3_ui_cache_headers_force_revalidation():
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app, client=("127.0.0.1", 50000)) as client:
        root = client.get("/")
        asset = client.get("/static/app.js?v=20261106-v5")
    assert root.status_code == 200
    assert asset.status_code == 200
    assert "no-store" in root.headers.get("cache-control", "")
    assert "no-store" in asset.headers.get("cache-control", "")


def test_v3_start_bat_opens_versioned_url():
    start_bat = (ROOT / "start.bat").read_text(encoding="gbk")
    assert "http://127.0.0.1:8765/?v=20261106-v5" in start_bat
    assert start_bat.count("?v=20261106-v5") >= 2
    # 端口被占用时不能盲目复用：必须先确认采集依赖与代码版本可用。
    assert "scripts\\check_port.ps1" in start_bat


def test_v3_single_360_key_provider_ui():
    assert 'id="provider-api-key"' in HTML
    assert 'api_key:key' in APP_JS
    assert "/api/workspace" in APP_JS
    assert 'id="provider-image-key"' not in HTML
    assert 'id="provider-vlm-key"' not in HTML
    assert 'id="provider-llm-key"' not in HTML
    assert "Gemini 3.8 Flash" in HTML
    assert "DeepSeek V4.1 Flash" in HTML
    assert "360 生图工坊" in HTML
    assert 'id="provider-image-base"' not in HTML


def test_v3_ops_keeps_real_data_containers_and_creator_gate():
    for required in (
        'id="daily-metrics"',
        'id="weekly-metrics"',
        'id="gate-verdict"',
        'id="creator-data-panel"',
        'id="creator-status"',
    ):
        assert required in HTML
    assert "creator-data-panel" in OPS_JS or "creator-data-panel" in HTML


def test_v4_asset_manager_selection_and_publish_package_contract():
    assert 'id="asset-manager"' in HTML
    assert 'id="asset-cleanup"' in HTML
    assert 'id="asset-summary"' in HTML
    assert 'id="download-publish-package"' in HTML
    assert "data-asset-select" in APP_JS
    assert "/assets/selection" in APP_JS
    assert "/assets/order" in APP_JS
    assert "/assets/cleanup" in APP_JS
    assert "asset-card" in APP_JS
    assert "assetSaving" in APP_JS
    assert "is-saving" in APP_JS
    assert "setAssetBusy" in APP_JS
    backend = _backend_source()
    assert "_封面" in backend
    assert "manifest.json" in backend


def test_v4_stage3_quality_and_regenerate_contract():
    for required in (
        'data-asset-evaluate',
        'data-asset-regenerate',
        'data-asset-cover',
        'asset-card-meta',
        'asset-score',
    ):
        assert required in APP_JS
    assert "/images/regenerate" in APP_JS
    assert "/assets/${id}/evaluate" in APP_JS
    assert "generation_ms" in APP_JS
    assert "image-set-plan-item" in APP_JS
    assert "已生成" in APP_JS and "待生成" in APP_JS
