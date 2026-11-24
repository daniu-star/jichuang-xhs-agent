from __future__ import annotations


def test_static_asset_is_transferred_gzip(client):
    """静态资源（377KB 量级）必须真的走压缩，首屏传输不能被零压缩拖慢。"""
    response = client.get("/static/app.js", headers={"Accept-Encoding": "gzip"})

    assert response.status_code == 200
    assert response.headers.get("content-encoding") == "gzip"
    assert len(response.content) > 1024


def test_small_json_response_is_not_compressed(client):
    """小于阈值的小响应不压，避免无收益的 CPU 开销。"""
    response = client.get("/api/health/live", headers={"Accept-Encoding": "gzip"})

    assert response.status_code == 200
    assert "content-encoding" not in response.headers