"""发布素材清单：把任务目录里的图片变成可选择、可排序的记录。

文件仍然是唯一的事实来源，数据库负责记录“这一组图是什么、谁选中、谁当封面”。
旧任务第一次访问时按文件名自然序惰性回填，不扫描迁移，也不复制图片。
"""
from __future__ import annotations

import hashlib
import re
import uuid
from pathlib import Path
from typing import Any

from app.config import settings
from app.db import connect, json_dump, json_load, utc_now

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
MAX_SELECTED = 18
_LEGACY_SET_PREFIX = "legacy-"


def _natural_key(name: str) -> list[Any]:
    """gen-01-10 排在 gen-01-2 后面，而不是字典序。"""
    return [
        int(part) if part.isdigit() else part.lower()
        for part in re.split(r"(\d+)", name)
    ]


def _clean_filename(filename: str) -> str:
    name = Path(str(filename or "")).name
    if not name or name in {".", ".."} or Path(name).suffix.lower() not in IMAGE_SUFFIXES:
        raise ValueError(f"不支持的图片文件名：{filename}")
    return name


def _asset_dir(job_id: int) -> Path:
    return settings.assets_dir / str(job_id)


def _image_size(path: Path) -> tuple[int, int]:
    try:
        from PIL import Image

        with Image.open(path) as image:
            return int(image.width), int(image.height)
    except Exception:  # noqa: BLE001 - 尺寸只用于展示，读不到不影响清单
        return 0, 0


def _asset_url(job_id: int, filename: str) -> str:
    return f"/api/jobs/{job_id}/assets/{filename}"


def _asset_dict(row: Any, job_id: int) -> dict[str, Any]:
    filename = str(row["filename"])
    path = _asset_dir(job_id) / filename
    return {
        "id": int(row["id"]),
        "name": filename,
        "filename": filename,
        "path": str(path.resolve()),
        "size": int(row["size"] or (path.stat().st_size if path.is_file() else 0)),
        "url": _asset_url(job_id, filename),
        "set_id": str(row["set_id"]),
        "set_label": str(row["set_label"] or ""),
        "position": int(row["position"] or 0),
        "role": str(row["role"] or ""),
        "is_cover": bool(row["is_cover"]),
        "selected": bool(row["selected"]),
        "has_ai_label": bool(row["has_ai_label"]),
        "width": int(row["width"] or 0),
        "height": int(row["height"] or 0),
        "model": str(row["model"] or ""),
        "generation_ms": int(row["generation_ms"] or 0) if "generation_ms" in row.keys() else 0,
        "quality_score": int(row["quality_score"] or 0) if "quality_score" in row.keys() else 0,
        "quality": json_load(row["quality_json"] or "{}") if "quality_json" in row.keys() else {},
        "manual_score": int(row["manual_score"] or 0) if "manual_score" in row.keys() else 0,
        "created_at": str(row["created_at"] or ""),
    }


def _set_label(source: str) -> str:
    if source == "legacy":
        return "历史素材"
    if source == "manual":
        return "手动上传"
    return "AI 分镜"


def _ensure_set(conn: Any, job_id: int, *, source: str = "legacy") -> dict[str, Any]:
    if source == "legacy":
        set_id = f"{_LEGACY_SET_PREFIX}{job_id}"
        conn.execute(
            """
            INSERT OR IGNORE INTO asset_sets (id, job_id, label, source, created_at, updated_at)
            VALUES (?, ?, ?, 'legacy', ?, ?)
            """,
            (set_id, job_id, _set_label("legacy"), utc_now(), utc_now()),
        )
    else:
        existing = conn.execute(
            "SELECT * FROM asset_sets WHERE job_id = ? AND source = ? ORDER BY created_at DESC LIMIT 1",
            (job_id, source),
        ).fetchone()
        if existing is not None:
            return dict(existing)
        set_id = uuid.uuid4().hex[:16]
        conn.execute(
            """
            INSERT INTO asset_sets (id, job_id, label, source, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (set_id, job_id, _set_label(source), source, utc_now(), utc_now()),
        )
    row = conn.execute("SELECT * FROM asset_sets WHERE id = ?", (set_id,)).fetchone()
    return dict(row)


def _next_position(conn: Any, job_id: int) -> int:
    row = conn.execute(
        "SELECT COALESCE(MAX(position), -1) + 1 AS next FROM content_assets WHERE job_id = ?",
        (job_id,),
    ).fetchone()
    return int(row["next"] or 0)


def _has_cover(conn: Any, job_id: int) -> bool:
    row = conn.execute(
        "SELECT 1 FROM content_assets WHERE job_id = ? AND is_cover = 1 LIMIT 1",
        (job_id,),
    ).fetchone()
    return row is not None


def _job_exists(conn: Any, job_id: int) -> bool:
    return conn.execute("SELECT 1 FROM content_jobs WHERE id = ?", (job_id,)).fetchone() is not None


def _insert_asset(
    conn: Any,
    *,
    job_id: int,
    set_id: str,
    filename: str,
    position: int,
    role: str = "",
    selected: bool = True,
    is_cover: bool = False,
    model: str = "",
    prompt_hash: str = "",
    has_ai_label: bool = False,
    generation_ms: int = 0,
) -> None:
    path = _asset_dir(job_id) / filename
    width, height = _image_size(path)
    conn.execute(
        """
        INSERT INTO content_assets
        (job_id, set_id, filename, position, role, is_cover, selected, size,
         width, height, model, prompt_hash, has_ai_label, generation_ms,
         created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            job_id,
            set_id,
            filename,
            position,
            role,
            1 if is_cover else 0,
            1 if selected else 0,
            path.stat().st_size if path.is_file() else 0,
            width,
            height,
            model,
            prompt_hash,
            1 if has_ai_label else 0,
            int(generation_ms or 0),
            utc_now(),
            utc_now(),
        ),
    )


def ensure_job_assets(job_id: int) -> list[dict[str, Any]]:
    """同步任务目录与清单；第一次访问时回填旧文件。"""
    asset_dir = _asset_dir(job_id)
    files = sorted(
        (path for path in asset_dir.iterdir() if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES),
        key=lambda path: _natural_key(path.name),
    ) if asset_dir.exists() else []
    with connect() as conn:
        if not _job_exists(conn, job_id):
            raise ValueError(f"内容任务不存在：{job_id}")
        rows = conn.execute("SELECT * FROM content_assets WHERE job_id = ?", (job_id,)).fetchall()
        known = {str(row["filename"]) for row in rows}
        if not rows and files:
            set_row = _ensure_set(conn, job_id, source="legacy")
            for index, path in enumerate(files):
                _insert_asset(
                    conn,
                    job_id=job_id,
                    set_id=str(set_row["id"]),
                    filename=path.name,
                    position=index,
                    selected=True,
                    is_cover=index == 0,
                )
        else:
            new_files = [path for path in files if path.name not in known]
            if new_files:
                set_row = _ensure_set(conn, job_id, source="legacy")
                next_position = _next_position(conn, job_id)
                for offset, path in enumerate(new_files):
                    _insert_asset(
                        conn,
                        job_id=job_id,
                        set_id=str(set_row["id"]),
                        filename=path.name,
                        position=next_position + offset,
                        selected=True,
                        is_cover=not _has_cover(conn, job_id),
                    )
    return _list_assets_rows(job_id)


def _list_assets_rows(job_id: int, *, set_id: str | None = None, selected_only: bool = False) -> list[dict[str, Any]]:
    sql = """
        SELECT a.*, s.label AS set_label
        FROM content_assets a
        JOIN asset_sets s ON s.id = a.set_id
        WHERE a.job_id = ?
    """
    params: list[Any] = [job_id]
    if set_id:
        sql += " AND a.set_id = ?"
        params.append(set_id)
    if selected_only:
        sql += " AND a.selected = 1"
    sql += " ORDER BY a.position ASC, a.id ASC"
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [_asset_dict(row, job_id) for row in rows]


def list_assets(
    job_id: int, *, set_id: str | None = None, selected_only: bool = False
) -> list[dict[str, Any]]:
    ensure_job_assets(job_id)
    return _list_assets_rows(job_id, set_id=set_id, selected_only=selected_only)


def selected_assets(job_id: int, *, set_id: str | None = None) -> list[dict[str, Any]]:
    return list_assets(job_id, set_id=set_id, selected_only=True)


def package_assets(job_id: int, *, set_id: str | None = None) -> list[dict[str, Any]]:
    """发布包使用的顺序：封面第一，其余按 position。"""
    assets = selected_assets(job_id, set_id=set_id)
    return sorted(assets, key=lambda item: (0 if item["is_cover"] else 1, item["position"], item["id"]))


def get_asset(job_id: int, asset_id: int) -> dict[str, Any]:
    ensure_job_assets(job_id)
    with connect() as conn:
        row = conn.execute(
            """
            SELECT a.*, s.label AS set_label
            FROM content_assets a JOIN asset_sets s ON s.id = a.set_id
            WHERE a.job_id = ? AND a.id = ?
            """,
            (job_id, asset_id),
        ).fetchone()
    if row is None:
        raise ValueError("素材不存在")
    return _asset_dict(row, job_id)


def register_uploaded(job_id: int, filenames: list[str]) -> list[dict[str, Any]]:
    """上传后把新文件加入清单，并只选中这批新图。"""
    clean = [_clean_filename(name) for name in filenames]
    with connect() as conn:
        if not _job_exists(conn, job_id):
            raise ValueError(f"内容任务不存在：{job_id}")
        set_row = _ensure_set(conn, job_id, source="manual")
        conn.execute("UPDATE content_assets SET selected = 0 WHERE job_id = ?", (job_id,))
        next_position = _next_position(conn, job_id)
        for offset, filename in enumerate(clean):
            path = _asset_dir(job_id) / filename
            if not path.is_file():
                continue
            conn.execute(
                "DELETE FROM content_assets WHERE job_id = ? AND filename = ?",
                (job_id, filename),
            )
            _insert_asset(
                conn,
                job_id=job_id,
                set_id=str(set_row["id"]),
                filename=filename,
                position=next_position + offset,
                selected=True,
                is_cover=offset == 0,
            )
        if clean:
            conn.execute("UPDATE content_assets SET is_cover = 0 WHERE job_id = ?", (job_id,))
            first = conn.execute(
                "SELECT id FROM content_assets WHERE job_id = ? AND selected = 1 ORDER BY position, id LIMIT 1",
                (job_id,),
            ).fetchone()
            if first is not None:
                conn.execute("UPDATE content_assets SET is_cover = 1 WHERE id = ?", (first["id"],))
    return list_assets(job_id)


def register_generated(
    job_id: int,
    items: list[dict[str, Any]],
    *,
    label: str = "",
    prompt_hash: str = "",
) -> list[dict[str, Any]]:
    """新生成的一组图成为当前选中组；旧图保留但不再选中。"""
    set_id = uuid.uuid4().hex[:16]
    now = utc_now()
    with connect() as conn:
        if not _job_exists(conn, job_id):
            raise ValueError(f"内容任务不存在：{job_id}")
        conn.execute(
            """
            INSERT INTO asset_sets (id, job_id, label, source, created_at, updated_at)
            VALUES (?, ?, ?, 'generated', ?, ?)
            """,
            (set_id, job_id, label or _set_label("generated"), now, now),
        )
        conn.execute("UPDATE content_assets SET selected = 0, is_cover = 0 WHERE job_id = ?", (job_id,))
        next_position = _next_position(conn, job_id)
        for offset, item in enumerate(items):
            filename = Path(str(item.get("path") or item.get("name") or "")).name
            if not filename or not (_asset_dir(job_id) / filename).is_file():
                continue
            conn.execute(
                "DELETE FROM content_assets WHERE job_id = ? AND filename = ?",
                (job_id, filename),
            )
            _insert_asset(
                conn,
                job_id=job_id,
                set_id=set_id,
                filename=filename,
                position=next_position + offset,
                role=str(item.get("role") or ""),
                selected=True,
                is_cover=offset == 0,
                model=str(item.get("model") or ""),
                prompt_hash=prompt_hash,
                has_ai_label=bool(item.get("has_ai_label")),
                generation_ms=int(item.get("elapsed_ms") or 0),
            )
    return list_assets(job_id)


def get_asset(job_id: int, asset_id: int) -> dict[str, Any] | None:
    rows = [item for item in list_assets(job_id) if int(item["id"]) == int(asset_id)]
    return rows[0] if rows else None


def register_single_generated(
    job_id: int,
    item: dict[str, Any],
    *,
    replace_asset_id: int | None = None,
) -> dict[str, Any]:
    """登记单张重生成图；替换旧图时继承位置与封面角色，不打断整组。"""
    filename = Path(str(item.get("path") or item.get("name") or "")).name
    if not filename or not (_asset_dir(job_id) / filename).is_file():
        raise ValueError("生成图片不存在")
    with connect() as conn:
        if not _job_exists(conn, job_id):
            raise ValueError(f"内容任务不存在：{job_id}")
        old = None
        if replace_asset_id is not None:
            old = conn.execute(
                "SELECT * FROM content_assets WHERE id = ? AND job_id = ?",
                (int(replace_asset_id), job_id),
            ).fetchone()
            if old is None:
                raise ValueError("要替换的图片不存在")
        set_row = conn.execute(
            "SELECT id FROM asset_sets WHERE id = ?",
            (str(old["set_id"]) if old else "",),
        ).fetchone() if old else None
        set_id = str(set_row["id"]) if set_row else _ensure_set(conn, job_id, source="generated")["id"]
        position = int(old["position"]) if old else _next_position(conn, job_id)
        is_cover = bool(old["is_cover"]) if old else not _has_cover(conn, job_id)
        conn.execute(
            "DELETE FROM content_assets WHERE job_id = ? AND filename = ?",
            (job_id, filename),
        )
        _insert_asset(
            conn,
            job_id=job_id,
            set_id=set_id,
            filename=filename,
            position=position,
            role=str(item.get("role") or (old["role"] if old else "")),
            selected=True,
            is_cover=is_cover,
            model=str(item.get("model") or ""),
            prompt_hash=str(item.get("prompt_hash") or ""),
            has_ai_label=bool(item.get("has_ai_label")),
            generation_ms=int(item.get("elapsed_ms") or 0),
        )
        if old:
            conn.execute(
                "UPDATE content_assets SET selected = 0, is_cover = 0, updated_at = ? WHERE id = ?",
                (utc_now(), int(old["id"])),
            )
        row = conn.execute(
            "SELECT id FROM content_assets WHERE job_id = ? AND filename = ?",
            (job_id, filename),
        ).fetchone()
    return get_asset(job_id, int(row["id"])) or {}


def update_quality(
    job_id: int,
    asset_id: int,
    *,
    quality_score: int | None = None,
    quality_json: dict[str, Any] | None = None,
    manual_score: int | None = None,
) -> dict[str, Any]:
    fields: list[str] = []
    values: list[Any] = []
    if quality_score is not None:
        fields.append("quality_score = ?")
        values.append(max(0, min(100, int(quality_score))))
    if quality_json is not None:
        fields.append("quality_json = ?")
        values.append(json_dump(quality_json))
    if manual_score is not None:
        fields.append("manual_score = ?")
        values.append(max(0, min(10, int(manual_score))))
    if not fields:
        raise ValueError("没有要更新的质量字段")
    values.extend([utc_now(), int(asset_id), int(job_id)])
    with connect() as conn:
        cur = conn.execute(
            f"UPDATE content_assets SET {', '.join(fields)}, updated_at = ?"
            " WHERE id = ? AND job_id = ?",
            values,
        )
        if cur.rowcount == 0:
            raise ValueError("图片不存在")
    row = get_asset(job_id, asset_id)
    if row is None:
        raise ValueError("图片不存在")
    return row


def update_selection(
    job_id: int,
    asset_ids: list[int],
    *,
    cover_asset_id: int | None = None,
) -> list[dict[str, Any]]:
    ids = [int(value) for value in asset_ids]
    if not ids:
        raise ValueError("至少选中一张图片")
    if len(ids) > MAX_SELECTED:
        raise ValueError(f"最多选中 {MAX_SELECTED} 张图片")
    with connect() as conn:
        rows = conn.execute(
            "SELECT id FROM content_assets WHERE job_id = ?", (job_id,)
        ).fetchall()
        known = {int(row["id"]) for row in rows}
        if any(value not in known for value in ids):
            raise ValueError("有素材不属于当前任务")
        conn.execute("UPDATE content_assets SET selected = 0, is_cover = 0 WHERE job_id = ?", (job_id,))
        placeholders = ",".join("?" for _ in ids)
        conn.execute(
            f"UPDATE content_assets SET selected = 1, updated_at = ? WHERE job_id = ? AND id IN ({placeholders})",
            (utc_now(), job_id, *ids),
        )
        cover_id = int(cover_asset_id) if cover_asset_id is not None else ids[0]
        if cover_id not in ids:
            raise ValueError("封面必须在选中的图片里")
        conn.execute("UPDATE content_assets SET is_cover = 1 WHERE job_id = ? AND id = ?", (job_id, cover_id))
    return list_assets(job_id)


def reorder(job_id: int, asset_ids: list[int]) -> list[dict[str, Any]]:
    ids = [int(value) for value in asset_ids]
    with connect() as conn:
        rows = conn.execute("SELECT id FROM content_assets WHERE job_id = ?", (job_id,)).fetchall()
        known = {int(row["id"]) for row in rows}
        if any(value not in known for value in ids):
            raise ValueError("有素材不属于当前任务")
        for position, asset_id in enumerate(ids):
            conn.execute(
                "UPDATE content_assets SET position = ?, updated_at = ? WHERE job_id = ? AND id = ?",
                (position, utc_now(), job_id, asset_id),
            )
        if ids:
            placeholders = ",".join("?" for _ in ids)
            selected = conn.execute(
                f"SELECT id FROM content_assets WHERE job_id = ? AND selected = 1 AND id NOT IN ({placeholders}) ORDER BY position, id",
                (job_id, *ids),
            ).fetchall()
            for offset, row in enumerate(selected, start=len(ids)):
                conn.execute(
                    "UPDATE content_assets SET position = ? WHERE id = ?",
                    (offset, row["id"]),
                )
    return list_assets(job_id)


def delete_asset(job_id: int, asset_id: int) -> list[dict[str, Any]]:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM content_assets WHERE job_id = ? AND id = ?", (job_id, asset_id)
        ).fetchone()
        if row is None:
            raise ValueError("素材不存在")
        path = _asset_dir(job_id) / str(row["filename"])
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
        conn.execute("DELETE FROM content_assets WHERE id = ?", (asset_id,))
        if row["is_cover"]:
            first = conn.execute(
                "SELECT id FROM content_assets WHERE job_id = ? AND selected = 1 ORDER BY position, id LIMIT 1",
                (job_id,),
            ).fetchone()
            if first is not None:
                conn.execute("UPDATE content_assets SET is_cover = 1 WHERE id = ?", (first["id"],))
    return list_assets(job_id)


def cleanup_unselected(job_id: int) -> dict[str, Any]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM content_assets WHERE job_id = ? AND selected = 0", (job_id,)
        ).fetchall()
        removed: list[str] = []
        for row in rows:
            path = _asset_dir(job_id) / str(row["filename"])
            try:
                path.unlink(missing_ok=True)
                removed.append(str(row["filename"]))
            except OSError:
                continue
            conn.execute("DELETE FROM content_assets WHERE id = ?", (row["id"],))
    return {"removed": removed, "count": len(removed), "items": list_assets(job_id)}


def apply_ai_labels(job_id: int, asset_ids: list[int] | None = None) -> dict[str, Any]:
    from app.services import ai_label

    assets = list_assets(job_id)
    wanted = set(int(value) for value in asset_ids) if asset_ids else None
    targets = [item for item in assets if wanted is None or item["id"] in wanted]
    marked: list[int] = []
    warnings: list[str] = []
    for item in targets:
        if item["has_ai_label"]:
            continue
        try:
            if ai_label.apply_visible_and_metadata(item["path"]):
                marked.append(item["id"])
            else:
                warnings.append(f"{item['name']} 无法写入 AI 标识")
        except Exception as exc:  # noqa: BLE001 - 标识失败不阻断发布包
            warnings.append(f"{item['name']} 标识失败：{exc}")
    if marked:
        with connect() as conn:
            placeholders = ",".join("?" for _ in marked)
            conn.execute(
                f"UPDATE content_assets SET has_ai_label = 1, updated_at = ? WHERE job_id = ? AND id IN ({placeholders})",
                (utc_now(), job_id, *marked),
            )
    return {"marked": marked, "count": len(marked), "warnings": warnings, "items": list_assets(job_id)}


def summary(job_id: int) -> dict[str, Any]:
    assets = list_assets(job_id)
    selected = [item for item in assets if item["selected"]]
    cover = next((item for item in selected if item["is_cover"]), selected[0] if selected else None)
    warnings: list[str] = []
    if not selected:
        warnings.append("还没有选中的图片")
    if len(selected) > MAX_SELECTED:
        warnings.append(f"已选 {len(selected)} 张，超过发布上限 {MAX_SELECTED} 张")
    if len(assets) > len(selected):
        warnings.append(f"还有 {len(assets) - len(selected)} 张未选图片，可在素材管理里删除")
    if any(not item["has_ai_label"] for item in selected):
        warnings.append("有图片还没有 AI 标识，下载发布包时会自动补")
    return {
        "total_count": len(assets),
        "selected_count": len(selected),
        "cover_asset_id": cover["id"] if cover else None,
        "cover_url": cover["url"] if cover else "",
        "has_unlabeled": any(not item["has_ai_label"] for item in selected),
        "warnings": warnings,
    }


def prompt_hash(prompt: str) -> str:
    return hashlib.sha256(str(prompt or "").encode("utf-8")).hexdigest()[:24]
