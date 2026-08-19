from app.services.ingestion import ingestion_service

def test_chunk_text():
    sample_text = "Paragraph 1\n\nParagraph 2\n\nParagraph 3"
    chunks = ingestion_service.chunk_text(sample_text, chunk_size=30)
    assert len(chunks) >= 1

def test_ingest_document():
    res = ingestion_service.ingest_document(
        filename="unit_test_doc.txt",
        content="This is a test document content for unit testing.",
        mime_type="text/plain"
    )
    assert res["status"] == "indexed"
    assert res["chunks_indexed"] > 0
    assert res["filename"] == "unit_test_doc.txt"
