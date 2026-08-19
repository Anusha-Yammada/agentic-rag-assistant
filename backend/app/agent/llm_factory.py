from typing import List, Dict, Any
from app.core.config import settings

class SyntheticLLM:
    """Deterministic synthetic LLM for offline execution without external API dependencies."""

    def route_query(self, query: str) -> Dict[str, Any]:
        """Decides whether to search documents, query external business API, or give direct answer."""
        q_lower = query.lower()
        
        # System / API status lookup
        if any(w in q_lower for w in ["status", "system", "uptime", "health", "api", "latency", "degraded"]):
            return {
                "action": "call_tool",
                "tool": "lookup_business_status",
                "args": {"service_name": "all" if "all" in q_lower else "auth_service" if "auth" in q_lower else "payment_gateway"}
            }
        
        # Document search for policies, guidelines, specs, architecture
        if any(w in q_lower for w in ["policy", "doc", "sla", "document", "architecture", "security", "refund", "how", "what"]):
            return {
                "action": "call_tool",
                "tool": "search_knowledge_base",
                "args": {"query": query}
            }

        # Default to direct response or general tool call
        return {
            "action": "call_tool",
            "tool": "search_knowledge_base",
            "args": {"query": query}
        }

    def generate_synthesis(self, query: str, tool_results: List[Dict[str, Any]], retrieved_sources: List[Dict[str, Any]]) -> str:
        """Synthesizes context & tool results into structured response with citations."""
        if retrieved_sources:
            source_titles = ", ".join(list(set(s['title'] for s in retrieved_sources)))
            top_content = retrieved_sources[0]["content"]
            return f"Based on indexed knowledge documents ({source_titles}):\n\n{top_content}\n\n[Sources Cited: {source_titles}]"
        
        if tool_results:
            tr = tool_results[0]
            if tr.get("tool") == "lookup_business_status":
                data = tr.get("result", {})
                return f"**Enterprise System Status Report**:\n```json\n{data}\n```\nAll monitored services operational metrics updated."
            elif tr.get("tool") == "lookup_enterprise_policy":
                data = tr.get("result", {})
                return f"**Enterprise Policy Details**:\n{data.get('policy_text', 'No policy text found.')}"
        
        return f"Processed query '{query}'. No relevant documents found in knowledge base. Try uploading documents or checking system status."

def get_llm():
    """Returns configured LLM provider instance."""
    if settings.LLM_PROVIDER == "openai" and settings.OPENAI_API_KEY:
        try:
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(model=settings.OPENAI_MODEL, api_key=settings.OPENAI_API_KEY)
        except Exception:
            pass
    return SyntheticLLM()
