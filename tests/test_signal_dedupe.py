from __future__ import annotations

from app.services.signal_dedupe import collapse_signals


def _signal(
    source_id: str,
    title: str,
    *,
    author: str = "同一个作者",
    content: str = "",
    metrics: dict | None = None,
    matched_by: list[str] | None = None,
) -> dict:
    return {
        "id": source_id,
        "source": "spider_xhs",
        "source_id": source_id,
        "title": title,
        "content": content,
        "author": author,
        "metrics": metrics or {"liked": "10"},
        "matched_by": matched_by or ["keyword"],
    }


def test_exact_title_and_author_collapses_and_merges_evidence():
    items = [
        _signal("a", "小个子修图别只拉长腿", metrics={"liked": "10"}),
        _signal(
            "b",
            "小个子修图别只拉长腿",
            metrics={"liked": "99", "collected": "20"},
            matched_by=["user"],
        ),
    ]
    result = collapse_signals(items)
    assert len(result) == 1
    assert result[0]["source_id"] == "a"
    assert result[0]["duplicate_count"] == 2
    assert sorted(result[0]["matched_by"]) == ["keyword", "user"]
    assert int(result[0]["metrics"]["liked"]) == 99
    assert result[0]["metrics"]["collected"] == "20"


def test_near_duplicate_same_author_collapses():
    items = [
        _signal("a", "10月，小个子直接加到88斤"),
        _signal("b", "10月，小个子直接加到80斤"),
    ]
    result = collapse_signals(items)
    assert len(result) == 1
    assert result[0]["duplicate_count"] == 2


def test_same_title_different_author_is_not_collapsed():
    items = [
        _signal("a", "小个子修图别只拉长腿", author="作者A"),
        _signal("b", "小个子修图别只拉长腿", author="作者B"),
    ]
    result = collapse_signals(items)
    assert len(result) == 2


def test_short_titles_are_not_fuzzy_merged():
    items = [
        _signal("a", "第1天", content="打卡"),
        _signal("b", "第2天", content="打卡"),
    ]
    result = collapse_signals(items)
    assert len(result) == 2
