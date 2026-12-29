import uuid
from typing import Any, Dict, List

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from app.core.config import settings


class VectorStoreManager:
    """Chroma collection with local all-MiniLM-L6-v2 embeddings and cosine similarity. In memory only."""

    def __init__(self):
        self.collection = chromadb.EphemeralClient().create_collection(
            name=f"docs_{uuid.uuid4().hex}",
            embedding_function=DefaultEmbeddingFunction(),
            configuration={"hnsw": {"space": "cosine"}},
        )

    def add_documents(self, chunks: List[Dict[str, Any]]) -> int:
        self.collection.add(
            ids=[c["chunk_id"] for c in chunks],
            documents=[c["content"] for c in chunks],
            metadatas=[{**c["metadata"], "document_id": c["document_id"], "title": c["title"]} for c in chunks],
        )
        return len(chunks)

    def search_similarity(self, query: str, top_k: int = 3, score_threshold: float = settings.MIN_SIMILARITY) -> List[Dict[str, Any]]:
        """Return up to top_k chunks at or above the similarity threshold, best first."""
        found = self.collection.query(query_texts=[query], n_results=top_k)
        results = []
        for id_, content, meta, distance in zip(*(found[k][0] for k in ("ids", "documents", "metadatas", "distances"))):
            score = round(1 - distance, 4)
            if score >= score_threshold:
                results.append({
                    "id": id_, "document_id": meta["document_id"], "title": meta["title"],
                    "content": content, "score": score, "metadata": meta,
                })
        return results

    def list_indexed_documents(self) -> List[Dict[str, Any]]:
        stored = self.collection.get()
        docs: Dict[str, Dict[str, Any]] = {}
        for content, meta in zip(stored["documents"], stored["metadatas"]):
            doc = docs.setdefault(meta["document_id"], {
                "document_id": meta["document_id"], "title": meta["title"],
                "chunk_count": 0, "sample_snippet": content[:100] + "...",
            })
            doc["chunk_count"] += 1
        return list(docs.values())

    def delete_document(self, document_id: str) -> bool:
        ids = self.collection.get(where={"document_id": document_id})["ids"]
        if ids:
            self.collection.delete(ids=ids)
        return bool(ids)


vector_store = VectorStoreManager()
