from app.services.ingestion import ingestion_service


def test_chunks_respect_size_and_keep_sections_together():
    text = "# Title\n\n## One\nFirst section.\n\n## Two\nSecond section."
    chunks = ingestion_service.chunk_text(text, chunk_size=35, overlap=0)
    assert all(len(c) <= 35 for c in chunks)
    assert any("## Two" in c and "Second section." in c for c in chunks)
