#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/rag_chunks.jsonl")
    parser.add_argument("--qdrant-path", default="data/qdrant")
    parser.add_argument("--collection", default="jichuang_ops_v1")
    parser.add_argument("--model", default="BAAI/bge-m3")
    parser.add_argument("--batch-size", type=int, default=24)
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    input_path = root / args.input
    qdrant_path = root / args.qdrant_path
    rows = [json.loads(line) for line in input_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    model = SentenceTransformer(args.model, trust_remote_code=True)
    probe = model.encode(["维度探测"], normalize_embeddings=True)
    vector_size = len(probe[0])
    client = QdrantClient(path=str(qdrant_path))
    if client.collection_exists(args.collection):
        client.delete_collection(args.collection)
    client.create_collection(
        collection_name=args.collection,
        vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
    )

    for start in range(0, len(rows), args.batch_size):
        batch = rows[start : start + args.batch_size]
        vectors = model.encode(
            [row["embedding_text"] for row in batch],
            batch_size=args.batch_size,
            normalize_embeddings=True,
            show_progress_bar=True,
        )
        points = []
        for row, vector in zip(batch, vectors):
            payload = {
                "chunk_id": row["chunk_id"],
                "title": row["title"],
                "title_path": row["title_path"],
                "platforms": row["platforms"],
                "stages": row["stages"],
                "domain": row["domain"],
                "status": row["status"],
                "risk_level": row["risk_level"],
                "retrieval_boost": row["retrieval_boost"],
                "source": row["source"],
            }
            points.append(
                models.PointStruct(
                    id=start + len(points) + 1,
                    vector=vector.tolist(),
                    payload=payload,
                )
            )
        client.upsert(collection_name=args.collection, points=points)
    print(json.dumps({"collection": args.collection, "points": len(rows), "vector_size": vector_size}, ensure_ascii=False))


if __name__ == "__main__":
    main()
