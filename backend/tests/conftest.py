from pathlib import Path

import pytest

from app.db.vector_store import vector_store
from app.services.ingestion import ingestion_service


@pytest.fixture
def sample_docs():
    """Index the sample documents in the shared store, then remove them."""
    ids = [
        ingestion_service.ingest_document(p.name, p.read_text(encoding="utf-8"))["document_id"]
        for p in (Path(__file__).parent.parent / "sample_docs").glob("*.md")
    ]
    yield
    for doc_id in ids:
        vector_store.delete_document(doc_id)
