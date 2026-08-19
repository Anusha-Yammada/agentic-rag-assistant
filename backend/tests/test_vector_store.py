from app.db.vector_store import vector_store

def test_vector_store_add_and_search():
    chunks = [{
        "chunk_id": "test_chunk_1",
        "document_id": "doc_test",
        "title": "Test Security Document",
        "content": "Data encryption policy requires TLS 1.3 for all microservices.",
        "metadata": {"source": "unit_test"}
    }]
    
    count = vector_store.add_documents(chunks)
    assert count == 1
    
    search_results = vector_store.search_similarity("encryption policy", top_k=1)
    assert len(search_results) > 0
    assert "encryption" in search_results[0]["content"].lower()
