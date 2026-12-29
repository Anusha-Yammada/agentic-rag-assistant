import json
from typing import Optional

from langchain_core.tools import tool

from app.db.vector_store import vector_store
from app.services.clinic_schedule import find_open_slots


@tool(response_format="content_and_artifact")
def search_knowledge_base(query: str) -> tuple[str, list[dict]]:
    """Search clinic policy documents. Use for questions about rules, processes, refills, referrals, records or visits."""
    sources = vector_store.search_similarity(query)
    if not sources:
        return "No relevant passages found.", []
    passages = "\n\n".join(f"[{i}] {s['title']}: {s['content']}" for i, s in enumerate(sources, 1))
    return passages, sources


@tool
def lookup_open_appointments(specialty: str, day: Optional[str] = None) -> str:
    """Look up open appointment slots for a specialty (cardiology, dermatology, primary care), optionally on one weekday."""
    return json.dumps(find_open_slots(specialty, day))


TOOLS = [search_knowledge_base, lookup_open_appointments]
