from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.agent.graph import agent_orchestrator

router = APIRouter()

class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = "default_session"

class ChatResponse(BaseModel):
    query: str
    session_id: str
    final_answer: str
    sources: List[Dict[str, Any]]
    execution_steps: List[Dict[str, Any]]
    latency_ms: float
    status: str

@router.post("", response_model=ChatResponse)
def chat_with_agent(payload: ChatRequest):
    """Processes query through LangGraph state orchestrator."""
    if not payload.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")

    result_state = agent_orchestrator.run(query=payload.query, session_id=payload.session_id)

    return ChatResponse(
        query=payload.query,
        session_id=payload.session_id,
        final_answer=result_state.get("final_answer") or "No answer generated.",
        sources=result_state.get("retrieved_sources", []),
        execution_steps=result_state.get("execution_steps", []),
        latency_ms=result_state.get("latency_ms", 0.0),
        status="success" if not result_state.get("error") else "error"
    )
