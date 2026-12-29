from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from app.core.config import settings
from app.api.v1.router import api_router
from app.services.ingestion import ingestion_service

def load_initial_sample_documents():
    """Index the synthetic sample documents at startup."""
    for path in sorted((Path(__file__).parent.parent / "sample_docs").glob("*.md")):
        ingestion_service.ingest_document(path.name, path.read_text(encoding="utf-8"), "text/markdown")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load sample docs
    load_initial_sample_documents()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="LangGraph agent with tool calling, retrieval, source citations and evaluation logging. Synthetic data only.",
    version="1.0.0",
    lifespan=lifespan
)

# Include API v1 router
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "docs_url": "/docs",
        "api_v1": "/api/v1"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
