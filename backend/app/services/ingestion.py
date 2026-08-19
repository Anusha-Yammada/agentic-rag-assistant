import json
import uuid
import re
from typing import List, Dict, Any
from app.db.vector_store import vector_store

class DocumentIngestionService:
    """Service handling text extraction, chunking, and vector index ingestion."""

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 400, overlap: int = 50) -> List[str]:
        """Splits raw text into overlapping paragraphs or token windows."""
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks = []
        current_chunk = ""

        for p in paragraphs:
            if len(current_chunk) + len(p) <= chunk_size:
                current_chunk = f"{current_chunk}\n\n{p}".strip()
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = p

        if current_chunk:
            chunks.append(current_chunk)

        # Fallback if text has no double newlines
        if not chunks and text.strip():
            words = text.split()
            for i in range(0, len(words), 60):
                chunks.append(" ".join(words[i:i+70]))

        return chunks or [text]

    def ingest_document(self, filename: str, content: str, mime_type: str = "text/plain") -> Dict[str, Any]:
        """Ingests a document string into chunked vector entries."""
        doc_id = f"doc_{uuid.uuid4().hex[:8]}"
        title = filename.replace("_", " ").replace("-", " ").rsplit(".", 1)[0].title()

        # Extract text based on file format
        clean_text = content
        if filename.endswith(".json"):
            try:
                data = json.loads(content)
                clean_text = json.dumps(data, indent=2)
            except Exception:
                clean_text = content

        text_chunks = self.chunk_text(clean_text)
        chunk_objects = []

        for idx, chunk in enumerate(text_chunks):
            chunk_objects.append({
                "chunk_id": f"{doc_id}_chunk_{idx+1}",
                "document_id": doc_id,
                "title": title,
                "content": chunk,
                "metadata": {
                    "filename": filename,
                    "chunk_index": idx + 1,
                    "total_chunks": len(text_chunks),
                    "mime_type": mime_type
                }
            })

        count = vector_store.add_documents(chunk_objects)

        return {
            "document_id": doc_id,
            "filename": filename,
            "title": title,
            "chunks_indexed": count,
            "status": "indexed"
        }

ingestion_service = DocumentIngestionService()
