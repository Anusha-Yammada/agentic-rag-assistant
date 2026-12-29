"""Measure retrieval on labelled questions. Run from backend/: python -m evaluation.run_eval"""
import json
from pathlib import Path

from app.db.vector_store import VectorStoreManager
from app.services.ingestion import DocumentIngestionService

ROOT = Path(__file__).parent


def evaluate() -> dict:
    store = VectorStoreManager()
    ingestion = DocumentIngestionService(store)
    for path in sorted((ROOT.parent / "sample_docs").glob("*.md")):
        ingestion.ingest_document(path.name, path.read_text(encoding="utf-8"))

    cases = json.loads((ROOT / "retrieval_cases.json").read_text(encoding="utf-8"))
    ranks, refused, misses = [], [], []
    for case in cases:
        hits = store.search_similarity(case["question"])
        if case["file"] is None:
            refused.append(not hits)
            if hits:
                misses.append(f"should refuse: {case['question']} (score {hits[0]['score']})")
            continue
        rank = next((i for i, h in enumerate(hits, 1)
                     if h["metadata"]["filename"] == case["file"] and case["must_contain"] in h["content"]), None)
        ranks.append(rank)
        if rank != 1:
            misses.append(f"rank {rank}: {case['question']}")
    n = len(ranks)
    return {
        "answerable": n,
        "recall_at_1": round(sum(r == 1 for r in ranks) / n, 3),
        "recall_at_3": round(sum(r is not None for r in ranks) / n, 3),
        "mrr": round(sum(1 / r for r in ranks if r) / n, 3),
        "unanswerable": len(refused),
        "refused": sum(refused),
        "misses": misses,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
