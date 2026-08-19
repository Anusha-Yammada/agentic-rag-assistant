import time
import json
import os
from typing import List, Dict, Any, Optional
from app.core.config import settings

class EvaluationLoggerService:
    """Logs LLM, retrieval, latency, and tool execution metrics for RAG observability."""

    def __init__(self):
        self.log_file = settings.METRICS_LOG_FILE
        self.memory_logs: List[Dict[str, Any]] = []

    def log_run(
        self,
        query: str,
        latency_ms: float,
        tools_called: List[str],
        retrieved_sources: List[Dict[str, Any]],
        status: str = "success",
        error_message: Optional[str] = None
    ) -> Dict[str, Any]:
        """Records a completed agent run with evaluation metrics."""
        
        # Calculate retrieval metrics
        scores = [s.get("score", 0.0) for s in retrieved_sources]
        avg_retrieval_score = round(sum(scores) / len(scores), 4) if scores else 0.0
        max_retrieval_score = round(max(scores), 4) if scores else 0.0

        entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "query": query,
            "latency_ms": round(latency_ms, 2),
            "tools_called": tools_called,
            "source_count": len(retrieved_sources),
            "avg_retrieval_score": avg_retrieval_score,
            "max_retrieval_score": max_retrieval_score,
            "status": status,
            "error_message": error_message
        }

        self.memory_logs.append(entry)
        self._persist_to_file(entry)
        return entry

    def get_summary_metrics(self) -> Dict[str, Any]:
        """Calculates aggregated observability metrics."""
        if not self.memory_logs:
            return {
                "total_queries": 0,
                "avg_latency_ms": 0.0,
                "tool_usage_breakdown": {},
                "avg_retrieval_score": 0.0,
                "failure_rate": 0.0
            }

        total = len(self.memory_logs)
        total_latency = sum(l["latency_ms"] for l in self.memory_logs)
        total_failures = sum(1 for l in self.memory_logs if l["status"] != "success")
        
        tool_counts: Dict[str, int] = {}
        retrieval_scores = []

        for l in self.memory_logs:
            for t in l["tools_called"]:
                tool_counts[t] = tool_counts.get(t, 0) + 1
            if l["source_count"] > 0:
                retrieval_scores.append(l["avg_retrieval_score"])

        return {
            "total_queries": total,
            "avg_latency_ms": round(total_latency / total, 2),
            "tool_usage_breakdown": tool_counts,
            "avg_retrieval_score": round(sum(retrieval_scores) / len(retrieval_scores), 4) if retrieval_scores else 0.0,
            "failure_rate": round(total_failures / total, 4),
            "recent_logs": self.memory_logs[-10:]
        }

    def _persist_to_file(self, entry: Dict[str, Any]):
        """Appends metric log entry to disk JSON file."""
        try:
            os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass

evaluation_logger = EvaluationLoggerService()
