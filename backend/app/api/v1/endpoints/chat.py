from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agent.graph import agent_runner

router = APIRouter()


class ChatRequest(BaseModel):
    query: str
    session_id: str


class ChatResponse(BaseModel):
    query: str
    session_id: str
    final_answer: str
    sources: List[Dict[str, Any]]
    execution_steps: List[Dict[str, Any]]
    latency_ms: float
    model: str


@router.post("", response_model=ChatResponse)
async def chat_with_agent(payload: ChatRequest):
    """Run one conversation turn through the LangGraph agent."""
    if not payload.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")

    result = await agent_runner.run(payload.query, payload.session_id)
    if result["error"]:
        raise HTTPException(status_code=502, detail="The agent could not complete this request.")

    return ChatResponse(
        query=payload.query,
        session_id=payload.session_id,
        final_answer=result["final_answer"],
        sources=result["retrieved_sources"],
        execution_steps=result["execution_steps"],
        latency_ms=result["latency_ms"],
        model=agent_runner.model_name,
    )
