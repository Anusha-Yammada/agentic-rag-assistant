from typing import Dict, Any, List
from app.db.vector_store import vector_store
from app.services.mock_tools import mock_business_api

def search_knowledge_base_tool(query: str, top_k: int = 3) -> Dict[str, Any]:
    """Tool: Searches uploaded vector documents for semantic matches."""
    results = vector_store.search_similarity(query=query, top_k=top_k)
    return {
        "tool": "search_knowledge_base",
        "query": query,
        "results_count": len(results),
        "sources": results
    }

def lookup_business_status_tool(service_name: str = "all") -> Dict[str, Any]:
    """Tool: Look up status and uptime metrics from mock enterprise backend API."""
    result = mock_business_api.check_system_status(service_name=service_name)
    return {
        "tool": "lookup_business_status",
        "query_service": service_name,
        "result": result
    }

def lookup_enterprise_policy_tool(topic: str) -> Dict[str, Any]:
    """Tool: Look up SLA and customer support policies from mock enterprise backend API."""
    result = mock_business_api.lookup_enterprise_policy(topic=topic)
    return {
        "tool": "lookup_enterprise_policy",
        "topic": topic,
        "result": result
    }
