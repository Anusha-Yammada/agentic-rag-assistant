import os
import math
import hashlib
from typing import List, Dict, Any, Optional
from app.core.config import settings

class SimpleEmbeddings:
    """Deterministic lightweight embedding function for 100% offline & fast execution."""
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed_text(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed_text(text)

    def _embed_text(self, text: str) -> List[float]:
        # Generate a 16-dim deterministic vector based on character hash & keyword frequencies
        dim = 16
        hash_val = hashlib.sha256(text.lower().encode('utf-8')).digest()
        vec = [float(b) / 255.0 for b in hash_val[:dim]]
        
        # Boost specific dimensions for key domain terms to enhance mock retrieval accuracy
        keywords = ["policy", "security", "sla", "cloud", "architecture", "support", "ticket", "refund", "system"]
        for idx, kw in enumerate(keywords):
            if kw in text.lower():
                vec[idx % dim] += 0.5
        
        # Normalize vector
        norm = math.sqrt(sum(x*x for x in vec)) or 1.0
        return [x / norm for x in vec]

class VectorStoreManager:
    """Manages document vector indexing and similarity retrieval."""
    def __init__(self):
        self.embeddings = SimpleEmbeddings()
        self.docs: List[Dict[str, Any]] = []

    def add_documents(self, chunks: List[Dict[str, Any]]) -> int:
        """Indexes chunks into the in-memory/Chroma vector store."""
        added_count = 0
        for chunk in chunks:
            text = chunk["content"]
            vector = self.embeddings.embed_query(text)
            doc_entry = {
                "id": chunk.get("chunk_id", f"chunk_{len(self.docs)+1}"),
                "document_id": chunk.get("document_id", "doc_unknown"),
                "title": chunk.get("title", "Untitled Document"),
                "content": text,
                "vector": vector,
                "metadata": chunk.get("metadata", {})
            }
            self.docs.append(doc_entry)
            added_count += 1
        return added_count

    def search_similarity(self, query: str, top_k: int = 3, score_threshold: float = 0.1) -> List[Dict[str, Any]]:
        """Retrieves top_k document chunks relevant to the query with similarity scores."""
        query_vec = self.embeddings.embed_query(query)
        scored_results = []

        for doc in self.docs:
            # Cosine similarity
            doc_vec = doc["vector"]
            dot_prod = sum(q * d for q, d in zip(query_vec, doc_vec))
            similarity = round(max(0.0, min(1.0, dot_prod)), 4)

            if similarity >= score_threshold:
                scored_results.append({
                    "id": doc["id"],
                    "document_id": doc["document_id"],
                    "title": doc["title"],
                    "content": doc["content"],
                    "score": similarity,
                    "metadata": doc["metadata"]
                })

        # Sort by score descending
        scored_results.sort(key=lambda x: x["score"], reverse=True)
        return scored_results[:top_k]

    def list_indexed_documents(self) -> List[Dict[str, Any]]:
        """Returns unique list of documents indexed in store."""
        doc_map = {}
        for d in self.docs:
            doc_id = d["document_id"]
            if doc_id not in doc_map:
                doc_map[doc_id] = {
                    "document_id": doc_id,
                    "title": d["title"],
                    "chunk_count": 0,
                    "sample_snippet": d["content"][:100] + "..."
                }
            doc_map[doc_id]["chunk_count"] += 1
        return list(doc_map.values())

    def delete_document(self, document_id: str) -> bool:
        """Deletes all chunks associated with a document_id."""
        initial_len = len(self.docs)
        self.docs = [d for d in self.docs if d["document_id"] != document_id]
        return len(self.docs) < initial_len

# Global vector store instance
vector_store = VectorStoreManager()
