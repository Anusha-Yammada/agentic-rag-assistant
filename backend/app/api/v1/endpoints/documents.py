from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.db.vector_store import vector_store
from app.services.ingestion import ingestion_service

router = APIRouter()


class TextDocument(BaseModel):
    filename: str
    content: str


def _ingest(filename: str, content: str, mime_type: str = "text/plain"):
    if not content.strip():
        raise HTTPException(status_code=400, detail="Document is empty.")
    return ingestion_service.ingest_document(filename, content, mime_type)


@router.post("/upload")
def upload_document(file: UploadFile = File(...)):
    """Index an uploaded UTF-8 text, Markdown or JSON file."""
    try:
        content = file.file.read().decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=415, detail="Only UTF-8 text files (.txt, .md, .json) are supported.")
    return _ingest(file.filename or "uploaded_doc.txt", content, file.content_type or "text/plain")


@router.post("/text")
def add_text_document(document: TextDocument):
    """Index pasted text."""
    return _ingest(document.filename, document.content)


@router.get("")
def list_documents():
    return {"documents": vector_store.list_indexed_documents()}


@router.delete("/{document_id}")
def delete_document(document_id: str):
    if not vector_store.delete_document(document_id):
        raise HTTPException(status_code=404, detail=f"Document {document_id} not found.")
    return {"status": "success", "deleted_document_id": document_id}
