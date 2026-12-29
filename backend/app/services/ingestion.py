import uuid
from typing import Any, Dict, List

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.db.vector_store import VectorStoreManager, vector_store


class DocumentIngestionService:
    """Splits text into chunks and indexes them."""

    def __init__(self, store: VectorStoreManager):
        self.store = store

    @staticmethod
    def chunk_text(text: str, chunk_size: int = 400, overlap: int = 50) -> List[str]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size, chunk_overlap=overlap, separators=["\n## ", "\n\n", "\n", ". ", " ", ""]
        )
        return splitter.split_text(text)

    def ingest_document(self, filename: str, content: str, mime_type: str = "text/plain") -> Dict[str, Any]:
        doc_id = f"doc_{uuid.uuid4().hex[:8]}"
        title = filename.replace("_", " ").replace("-", " ").rsplit(".", 1)[0].title()
        chunks = self.chunk_text(content)
        count = self.store.add_documents([
            {
                "chunk_id": f"{doc_id}_chunk_{i}",
                "document_id": doc_id,
                "title": title,
                "content": chunk,
                "metadata": {"filename": filename, "chunk_index": i, "total_chunks": len(chunks), "mime_type": mime_type},
            }
            for i, chunk in enumerate(chunks, 1)
        ])
        return {"document_id": doc_id, "filename": filename, "title": title, "chunks_indexed": count, "status": "indexed"}


ingestion_service = DocumentIngestionService(vector_store)
