from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.services.ingestion import ingestion_service
from app.db.vector_store import vector_store

router = APIRouter()

class DirectIngestRequest(BaseModel):
    filename: str
    content: str
    mime_type: Optional[str] = "text/plain"

@router.post("/upload")
async def upload_document(
    file: Optional[UploadFile] = File(None),
    raw_document: Optional[DirectIngestRequest] = None
):
    """Uploads document via file form upload or JSON payload and indexes vector chunks."""
    if file:
        content_bytes = await file.read()
        try:
            content_str = content_bytes.decode("utf-8")
        except UnicodeDecodeError:
            content_str = content_bytes.decode("latin-1", errors="ignore")
        
        result = ingestion_service.ingest_document(
            filename=file.filename or "uploaded_doc.txt",
            content=content_str,
            mime_type=file.content_type or "text/plain"
        )
        return result

    elif raw_document:
        result = ingestion_service.ingest_document(
            filename=raw_document.filename,
            content=raw_document.content,
            mime_type=raw_document.mime_type
        )
        return result

    raise HTTPException(status_code=400, detail="Provide either a file upload or JSON raw_document payload.")

@router.get("")
def list_documents():
    """Lists indexed documents and stats."""
    return {"documents": vector_store.list_indexed_documents()}

@router.delete("/{document_id}")
def delete_document(document_id: str):
    """Deletes document chunks from vector index."""
    success = vector_store.delete_document(document_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Document {document_id} not found.")
    return {"status": "success", "deleted_document_id": document_id}
