from typing import List, Dict, Any, TypedDict, Optional

class AgentState(TypedDict):
    """LangGraph state object passed between nodes in the workflow."""
    query: str
    session_id: str
    messages: List[Dict[str, str]]
    next_action: str
    tools_to_call: List[Dict[str, Any]]
    tool_results: List[Dict[str, Any]]
    retrieved_sources: List[Dict[str, Any]]
    final_answer: Optional[str]
    execution_steps: List[Dict[str, Any]]
    latency_ms: float
    error: Optional[str]
