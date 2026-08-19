from fastapi import APIRouter
from app.services.evaluation import evaluation_logger

router = APIRouter()

@router.get("/metrics")
def get_evaluation_metrics():
    """Returns evaluation metrics (latency, tool counts, retrieval quality)."""
    return evaluation_logger.get_summary_metrics()
