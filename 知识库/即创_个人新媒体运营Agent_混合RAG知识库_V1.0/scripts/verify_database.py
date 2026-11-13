#!/usr/bin/env python3
"""验证hybrid_rag.sqlite数据库的完整性和可用性"""

import json
import sqlite3
from pathlib import Path


def verify_database(db_path: Path):
    """验证数据库的完整性和可用性"""
    print(f"正在验证数据库: {db_path}\n")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # 1. 检查表是否存在
    print("=" * 60)
    print("1. 检查表结构")
    print("=" * 60)

    tables = cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    table_names = [table["name"] for table in tables]
    print(f"数据库中的表: {', '.join(table_names)}")

    required_tables = ["chunks", "title_nodes", "metadata", "chunks_fts", "titles_fts"]
    missing_tables = [t for t in required_tables if t not in table_names]

    if missing_tables:
        print(f"❌ 缺少表: {', '.join(missing_tables)}")
        return False
    else:
        print("✅ 所有必需的表都存在")

    # 2. 检查数据数量
    print("\n" + "=" * 60)
    print("2. 检查数据数量")
    print("=" * 60)

    chunks_count = cursor.execute("SELECT count(*) FROM chunks").fetchone()[0]
    titles_count = cursor.execute("SELECT count(*) FROM title_nodes").fetchone()[0]
    metadata_count = cursor.execute("SELECT count(*) FROM metadata").fetchone()[0]

    print(f"知识块数量: {chunks_count}")
    print(f"标题节点数量: {titles_count}")
    print(f"元数据数量: {metadata_count}")

    # 3. 检查元数据
    print("\n" + "=" * 60)
    print("3. 检查元数据")
    print("=" * 60)

    metadata_rows = cursor.execute("SELECT * FROM metadata").fetchall()
    for row in metadata_rows:
        print(f"{row['key']}: {row['value']}")

    # 4. 测试基本查询
    print("\n" + "=" * 60)
    print("4. 测试基本查询")
    print("=" * 60)

    # 查询一个知识块
    sample_chunk = cursor.execute(
        "SELECT * FROM chunks LIMIT 1"
    ).fetchone()

    if sample_chunk:
        print("\n示例知识块:")
        print(f"  chunk_id: {sample_chunk['chunk_id']}")
        print(f"  title: {sample_chunk['title']}")
        print(f"  domain: {sample_chunk['domain']}")
        print(f"  status: {sample_chunk['status']}")
        print(f"  platforms: {sample_chunk['platforms']}")
        print(f"  stages: {sample_chunk['stages']}")
        print(f"  content_type: {sample_chunk['content_type']}")
        print(f"  content length: {len(sample_chunk['content'])} 字符")

    # 查询一个标题节点
    sample_title = cursor.execute(
        "SELECT * FROM title_nodes LIMIT 1"
    ).fetchone()

    if sample_title:
        print("\n示例标题节点:")
        print(f"  node_id: {sample_title['node_id']}")
        print(f"  title: {sample_title['title']}")
        print(f"  level: {sample_title['level']}")
        print(f"  chunk_ids: {sample_title['chunk_ids']}")

    # 5. 测试FTS5全文检索
    print("\n" + "=" * 60)
    print("5. 测试FTS5全文检索")
    print("=" * 60)

    # 测试知识块FTS查询
    try:
        fts_query = "小红书 OR 标题"
        fts_results = cursor.execute(
            """
            SELECT chunk_id, title FROM chunks_fts
            WHERE chunks_fts MATCH ?
            ORDER BY bm25(chunks_fts) LIMIT 5
            """,
            (fts_query,),
        ).fetchall()

        print(f"\nFTS查询 '{fts_query}' 返回 {len(fts_results)} 个结果:")
        for i, result in enumerate(fts_results, 1):
            print(f"  {i}. {result['chunk_id']}: {result['title']}")
        print("✅ FTS5检索功能正常")
    except Exception as e:
        print(f"❌ FTS5检索失败: {e}")
        return False

    # 测试标题节点FTS查询
    try:
        title_fts_results = cursor.execute(
            """
            SELECT node_id, title FROM titles_fts
            WHERE titles_fts MATCH '小红书'
            ORDER BY bm25(titles_fts) LIMIT 5
            """,
        ).fetchall()

        print(f"\n标题FTS查询 '小红书' 返回 {len(title_fts_results)} 个结果:")
        for i, result in enumerate(title_fts_results, 1):
            print(f"  {i}. {result['node_id']}: {result['title']}")
        print("✅ 标题FTS5检索功能正常")
    except Exception as e:
        print(f"❌ 标题FTS5检索失败: {e}")
        return False

    # 6. 检查数据完整性
    print("\n" + "=" * 60)
    print("6. 检查数据完整性")
    print("=" * 60)

    # 检查必需字段是否为空
    null_chunks = cursor.execute(
        "SELECT count(*) FROM chunks WHERE chunk_id IS NULL OR title IS NULL OR content IS NULL"
    ).fetchone()[0]

    if null_chunks > 0:
        print(f"❌ 发现 {null_chunks} 个知识块缺少必需字段")
        return False
    else:
        print("✅ 所有知识块都包含必需字段")

    # 检查status字段的有效性
    invalid_status = cursor.execute(
        """
        SELECT count(*) FROM chunks
        WHERE status NOT IN ('active', 'verification_required', 'historical_reference', 'blocked_reference')
        """
    ).fetchone()[0]

    if invalid_status > 0:
        print(f"❌ 发现 {invalid_status} 个知识块使用了无效的status值")
        return False
    else:
        print("✅ 所有知识块的status字段都有效")

    # 7. 测试应用查询
    print("\n" + "=" * 60)
    print("7. 测试应用查询（模拟rag.py中的查询）")
    print("=" * 60)

    # 测试health()查询
    try:
        chunks = cursor.execute("SELECT count(*) FROM chunks").fetchone()[0]
        titles = cursor.execute("SELECT count(*) FROM title_nodes").fetchone()[0]
        version_row = cursor.execute(
            "SELECT value FROM metadata WHERE key IN ('version', 'schema_version') LIMIT 1"
        ).fetchone()

        print("\nHealth检查:")
        print(f"  ready: True")
        print(f"  chunks: {chunks}")
        print(f"  title_nodes: {titles}")
        print(f"  version: {version_row[0] if version_row else 'V1.0'}")
        print("✅ Health查询功能正常")
    except Exception as e:
        print(f"❌ Health查询失败: {e}")
        return False

    # 测试search()查询
    try:
        query = "小红书标题"
        platform = "xhs"
        stage = "title_hook"

        # 简化的search查询测试
        fts_query = '"小红书" OR "标题"'
        fts_rows = cursor.execute(
            """
            SELECT chunk_id, bm25(chunks_fts) AS score
            FROM chunks_fts WHERE chunks_fts MATCH ?
            ORDER BY score LIMIT 6
            """,
            (fts_query,),
        ).fetchall()

        print(f"\nSearch测试 (查询: '{query}'):")
        print(f"  FTS查询: {fts_query}")
        print(f"  返回 {len(fts_rows)} 个结果")

        # 获取第一个结果的详细信息
        if fts_rows:
            first_result = fts_rows[0]
            chunk_row = cursor.execute(
                "SELECT * FROM chunks WHERE chunk_id = ?", (first_result['chunk_id'],)
            ).fetchone()

            if chunk_row:
                print(f"\n  示例结果:")
                print(f"    chunk_id: {chunk_row['chunk_id']}")
                print(f"    title: {chunk_row['title']}")
                print(f"    status: {chunk_row['status']}")
                print(f"    platforms: {chunk_row['platforms']}")
                print(f"    stages: {chunk_row['stages']}")

        print("✅ Search查询功能正常")
    except Exception as e:
        print(f"❌ Search查询失败: {e}")
        return False

    conn.close()

    print("\n" + "=" * 60)
    print("✅ 数据库验证完成！所有检查都通过。")
    print("=" * 60)
    return True


if __name__ == "__main__":
    db_path = Path(__file__).parent.parent / "data" / "hybrid_rag.sqlite"

    if not db_path.exists():
        print(f"❌ 数据库文件不存在: {db_path}")
        exit(1)

    success = verify_database(db_path)
    exit(0 if success else 1)