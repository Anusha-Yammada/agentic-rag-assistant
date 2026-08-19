from app.agent.graph import agent_orchestrator

def test_agent_graph_execution_doc_query():
    state = agent_orchestrator.run(query="What is the encryption policy?", session_id="test_session")
    assert state["final_answer"] is not None
    assert len(state["execution_steps"]) >= 3
    assert state["latency_ms"] > 0

def test_agent_graph_execution_tool_query():
    state = agent_orchestrator.run(query="Check auth_service system status and latency", session_id="test_session")
    assert state["final_answer"] is not None
    assert any("lookup_business_status" in step.get("tools_called", []) for step in state["execution_steps"])
