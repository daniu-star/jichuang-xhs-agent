#!/usr/bin/env python3
"""从knowledge_cards目录的Markdown文件构建hybrid_rag.sqlite数据库"""

import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Any


def parse_markdown_file(file_path: Path) -> list[dict[str, Any]]:
    """解析单个Markdown文件，提取所有知识块"""
    chunks = []

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 提取前置元数据
    front_matter_match = re.search(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not front_matter_match:
        return chunks

    # 移除前置元数据
    content = content[front_matter_match.end() :]

    # 分割知识块（每个二级标题对应一个知识块）
    # 使用正则表达式匹配二级标题
    chunk_pattern = r"##\s+([^\n]+)\n\n```yaml\n(.*?)\n```\n\n(.*?)(?=\n##\s+|$)"

    for match in re.finditer(chunk_pattern, content, re.DOTALL):
        chunk_title = match.group(1).strip()
        yaml_content = match.group(2).strip()
        chunk_content = match.group(3).strip()

        # 解析YAML块
        chunk_data = parse_yaml_block(yaml_content)

        # 提取chunk_id（从标题中提取）
        chunk_id_match = re.match(r"^([A-Z0-9\-]+)｜", chunk_title)
        if chunk_id_match:
            chunk_id = chunk_id_match.group(1)
            title = chunk_title[chunk_id_match.end() :].strip()
        else:
            # 如果没有chunk_id，使用标题生成一个
            chunk_id = f"KB-{re.sub(r'[^A-Z0-9]', '', chunk_title.upper())[:12]}"
            title = chunk_title

        # 构建完整的知识块
        chunk = {
            "chunk_id": chunk_id,
            "title": title,
            "title_path": chunk_data.get("title_path", []),
            "content": chunk_content,
            "source": {
                "file": chunk_data.get("source_file", ""),
                "lines": chunk_data.get("source_lines", [0, 0]),
            },
            "source_file": chunk_data.get("source_file", ""),
            "source_start_line": chunk_data.get("source_lines", [0, 0])[0],
            "source_end_line": chunk_data.get("source_lines", [0, 0])[-1],
            "platforms": chunk_data.get("platforms", []),
            "stages": chunk_data.get("stages", []),
            "domain": file_path.stem,  # 使用文件名作为domain
            "content_type": chunk_data.get("content_type", "general"),
            "evidence_labels": chunk_data.get("evidence_labels", []),
            "status": chunk_data.get("status", "active"),
            "time_sensitive": chunk_data.get("time_sensitive", False),
            "requires_verification": chunk_data.get("requires_verification", False),
            "risk_level": chunk_data.get("risk_level", "low"),
            "keywords": chunk_data.get("keywords", []),
            "is_reusable_template": chunk_data.get("is_reusable_template", False),
            "retrieval_boost": calculate_retrieval_boost(chunk_data),
        }

        chunks.append(chunk)

    return chunks


def parse_yaml_block(yaml_content: str) -> dict[str, Any]:
    """简单的YAML解析器，处理基本类型和多行列表"""
    data = {}
    lines = yaml_content.split("\n")
    i = 0

    while i < len(lines):
        line = lines[i]

        if ":" in line:
            key, value = line.split(":", 1)
            key = key.strip()
            value = value.strip()

            # 处理空值（可能是列表的开始）
            if not value:
                # 检查下一行是否是列表项
                if i + 1 < len(lines) and lines[i + 1].strip().startswith("-"):
                    data[key] = []
                    i += 1
                    # 收集所有列表项
                    while i < len(lines) and lines[i].strip().startswith("-"):
                        list_value = lines[i].strip()[1:].strip()
                        # 处理数字
                        try:
                            list_value = int(list_value)
                        except ValueError:
                            try:
                                list_value = float(list_value)
                            except ValueError:
                                pass
                        data[key].append(list_value)
                        i += 1
                    continue
                else:
                    data[key] = value
            # 处理单行列表项（以"- "开头）
            elif value.startswith("-"):
                data[key] = []
                # 可能同一行有多个列表项，但通常只有一个
                list_value = value[1:].strip()
                try:
                    list_value = int(list_value)
                except ValueError:
                    try:
                        list_value = float(list_value)
                    except ValueError:
                        pass
                data[key].append(list_value)
            # 处理JSON数组格式
            elif value.startswith("["):
                try:
                    data[key] = json.loads(value)
                except:
                    data[key] = value
            # 处理布尔值
            elif value.lower() == "true":
                data[key] = True
            elif value.lower() == "false":
                data[key] = False
            # 处理数字
            else:
                try:
                    data[key] = int(value)
                except ValueError:
                    try:
                        data[key] = float(value)
                    except ValueError:
                        data[key] = value

        i += 1

    return data


def calculate_retrieval_boost(chunk_data: dict[str, Any]) -> int:
    """计算检索增强分数"""
    boost = 0

    # 根据status调整
    status = chunk_data.get("status", "active")
    if status == "active":
        boost += 10
    elif status == "verification_required":
        boost += 5
    elif status == "historical_reference":
        boost -= 5

    # 根据evidence_labels调整
    labels = chunk_data.get("evidence_labels", [])
    if "E1" in labels:  # 工程化内容
        boost += 5
    if "C1" in labels or "C2" in labels:  # 课程内容
        boost += 3

    # 根据content_type调整
    content_type = chunk_data.get("content_type", "")
    if content_type in ["case", "metric", "template"]:
        boost += 3

    return boost


def create_database(db_path: Path):
    """创建SQLite数据库和表结构"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 创建chunks表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            chunk_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            title_path TEXT NOT NULL,
            content TEXT NOT NULL,
            source_file TEXT,
            source_start_line INTEGER,
            source_end_line INTEGER,
            platforms TEXT NOT NULL,
            stages TEXT NOT NULL,
            domain TEXT,
            content_type TEXT,
            evidence_labels TEXT NOT NULL,
            status TEXT NOT NULL,
            time_sensitive INTEGER DEFAULT 0,
            requires_verification INTEGER DEFAULT 0,
            risk_level TEXT,
            keywords TEXT,
            is_reusable_template INTEGER DEFAULT 0,
            retrieval_boost INTEGER DEFAULT 0
        )
    """)

    # 创建title_nodes表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS title_nodes (
            node_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            level INTEGER NOT NULL,
            chunk_ids TEXT NOT NULL,
            parent_id TEXT,
            children_ids TEXT
        )
    """)

    # 创建metadata表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS metadata (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    # 创建FTS5虚拟表
    cursor.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
            chunk_id,
            title,
            content,
            keywords,
            content='chunks',
            content_rowid='rowid'
        )
    """)

    cursor.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS titles_fts USING fts5(
            node_id,
            title,
            content='title_nodes',
            content_rowid='rowid'
        )
    """)

    conn.commit()
    conn.close()


def insert_chunks(db_path: Path, chunks: list[dict[str, Any]]):
    """插入知识块到数据库"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    for chunk in chunks:
        try:
            cursor.execute(
                """
                INSERT OR REPLACE INTO chunks
                (chunk_id, title, title_path, content, source_file, source_start_line,
                 source_end_line, platforms, stages, domain, content_type,
                 evidence_labels, status, time_sensitive, requires_verification,
                 risk_level, keywords, is_reusable_template, retrieval_boost)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    chunk["chunk_id"],
                    chunk["title"],
                    json.dumps(chunk["title_path"]),
                    chunk["content"],
                    chunk["source_file"],
                    chunk["source_start_line"],
                    chunk["source_end_line"],
                    json.dumps(chunk["platforms"]),
                    json.dumps(chunk["stages"]),
                    chunk["domain"],
                    chunk["content_type"],
                    json.dumps(chunk["evidence_labels"]),
                    chunk["status"],
                    int(chunk["time_sensitive"]),
                    int(chunk["requires_verification"]),
                    chunk["risk_level"],
                    json.dumps(chunk.get("keywords", [])),
                    int(chunk["is_reusable_template"]),
                    chunk["retrieval_boost"],
                ),
            )
        except Exception as e:
            print(f"插入知识块失败 {chunk['chunk_id']}: {e}")

    conn.commit()
    conn.close()


def insert_title_nodes(db_path: Path, chunks: list[dict[str, Any]]):
    """从知识块中提取并插入标题节点"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 用于跟踪已处理的节点
    processed_nodes = set()

    for chunk in chunks:
        title_path = chunk["title_path"]

        # 为每个标题路径创建节点
        for i, title in enumerate(title_path):
            # 生成节点ID（基于路径）
            node_id = "TN-" + "-".join(
                [re.sub(r"[^A-Z0-9]", "", t.upper())[:6] for t in title_path[: i + 1]]
            )

            if node_id in processed_nodes:
                # 更新已有节点的chunk_ids
                cursor.execute(
                    "SELECT chunk_ids FROM title_nodes WHERE node_id = ?",
                    (node_id,),
                )
                row = cursor.fetchone()
                if row:
                    chunk_ids = json.loads(row[0])
                    if chunk["chunk_id"] not in chunk_ids:
                        chunk_ids.append(chunk["chunk_id"])
                        cursor.execute(
                            "UPDATE title_nodes SET chunk_ids = ? WHERE node_id = ?",
                            (json.dumps(chunk_ids), node_id),
                        )
            else:
                # 创建新节点
                parent_id = None
                if i > 0:
                    parent_title = title_path[i - 1]
                    parent_id = "TN-" + "-".join(
                        [
                            re.sub(r"[^A-Z0-9]", "", t.upper())[:6]
                            for t in title_path[:i]
                        ]
                    )

                cursor.execute(
                    """
                    INSERT OR REPLACE INTO title_nodes
                    (node_id, title, level, chunk_ids, parent_id, children_ids)
                    VALUES (?, ?, ?, ?, ?, ?)
                """,
                    (
                        node_id,
                        title,
                        i + 1,
                        json.dumps([chunk["chunk_id"]]),
                        parent_id,
                        json.dumps([]),
                    ),
                )
                processed_nodes.add(node_id)

    conn.commit()
    conn.close()


def populate_fts_index(db_path: Path):
    """填充FTS5索引"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 填充chunks_fts
    cursor.execute("""
        INSERT INTO chunks_fts(rowid, chunk_id, title, content, keywords)
        SELECT rowid, chunk_id, title, content, keywords
        FROM chunks
    """)

    # 填充titles_fts
    cursor.execute("""
        INSERT INTO titles_fts(rowid, node_id, title)
        SELECT rowid, node_id, title
        FROM title_nodes
    """)

    conn.commit()
    conn.close()


def insert_metadata(db_path: Path):
    """插入元数据"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT OR REPLACE INTO metadata (key, value) VALUES ('version', ?)",
        ("1.0.0",),
    )
    cursor.execute(
        "INSERT OR REPLACE INTO metadata (key, value) VALUES ('schema_version', ?)",
        ("1.0.0",),
    )
    cursor.execute(
        "INSERT OR REPLACE INTO metadata (key, value) VALUES ('build_date', ?)",
        ("2026-07-30",),
    )

    conn.commit()
    conn.close()


def main():
    """主函数"""
    # 设置路径
    base_dir = Path(__file__).parent.parent
    knowledge_cards_dir = base_dir / "knowledge_cards"
    data_dir = base_dir / "data"
    db_path = data_dir / "hybrid_rag.sqlite"

    # 创建data目录
    data_dir.mkdir(exist_ok=True)

    print(f"知识卡目录: {knowledge_cards_dir}")
    print(f"数据库路径: {db_path}")

    # 收集所有知识块
    all_chunks = []

    # 遍历knowledge_cards目录下的所有.md文件
    for md_file in knowledge_cards_dir.glob("*.md"):
        print(f"正在处理: {md_file.name}")
        chunks = parse_markdown_file(md_file)
        all_chunks.extend(chunks)
        print(f"  提取了 {len(chunks)} 个知识块")

    print(f"\n总共提取了 {len(all_chunks)} 个知识块")

    # 创建数据库
    print("\n创建数据库...")
    create_database(db_path)

    # 插入数据
    print("插入知识块...")
    insert_chunks(db_path, all_chunks)

    print("插入标题节点...")
    insert_title_nodes(db_path, all_chunks)

    print("填充FTS索引...")
    populate_fts_index(db_path)

    print("插入元数据...")
    insert_metadata(db_path)

    # 验证
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    chunks_count = cursor.execute("SELECT count(*) FROM chunks").fetchone()[0]
    titles_count = cursor.execute("SELECT count(*) FROM title_nodes").fetchone()[0]

    print(f"\n数据库创建完成!")
    print(f"知识块数量: {chunks_count}")
    print(f"标题节点数量: {titles_count}")
    print(f"数据库路径: {db_path}")

    conn.close()


if __name__ == "__main__":
    main()