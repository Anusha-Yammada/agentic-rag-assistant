import json
import re
import uuid
from typing import Any, List, Optional

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from app.core.config import settings
from app.services.clinic_schedule import OPEN_SLOTS

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]
NO_ANSWER = "I can't find that in the indexed documents."


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 3}


class OfflineRulesModel(BaseChatModel):
    """Rule-based stand-in for an LLM, so the graph runs with no API key.

    It is not a language model. It picks a tool with keyword rules and answers by
    quoting the best-matching sentences from the retrieved passages.
    """

    @property
    def _llm_type(self) -> str:
        return "offline-rules"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "OfflineRulesModel":
        return self

    def _generate(self, messages: List[BaseMessage], stop: Optional[List[str]] = None, run_manager: Any = None, **kwargs: Any) -> ChatResult:
        last = messages[-1]
        question = next(m.text for m in reversed(messages) if isinstance(m, HumanMessage))
        reply = self._answer(question, last) if isinstance(last, ToolMessage) else self._call_tool(question)
        return ChatResult(generations=[ChatGeneration(message=reply)])

    def _call_tool(self, question: str) -> AIMessage:
        q = question.lower()
        specialty = next((s for s in OPEN_SLOTS if s in q), None)
        if specialty and re.search(r"\b(open|opening|openings|available|availability|slot|slots)\b", q):
            name, args = "lookup_open_appointments", {"specialty": specialty, "day": next((d for d in DAYS if d in q), None)}
        else:
            name, args = "search_knowledge_base", {"query": question}
        return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": uuid.uuid4().hex}])

    def _answer(self, question: str, result: ToolMessage) -> AIMessage:
        if result.name == "lookup_open_appointments":
            data = json.loads(result.content)
            lines = [f"- {day.title()}: {', '.join(slots) or 'no openings'}" for day, slots in data["open_slots"].items()]
            return AIMessage(content=f"Open {data['specialty']} slots:\n" + "\n".join(lines))
        if not result.artifact:
            return AIMessage(content=NO_ANSWER)
        # Quote the two sentences of the top passage that share most words with the question.
        body = re.sub(r"^#+ .*$", "", result.artifact[0]["content"], flags=re.M)
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if s.strip()]
        best = sorted(sentences, key=lambda s: len(_words(s) & _words(question)), reverse=True)[:2]
        return AIMessage(content=" ".join(s for s in sentences if s in best) + " [1]")


def get_llm() -> BaseChatModel:
    """Return the configured chat model. A misconfigured provider raises instead of silently falling back."""
    if settings.LLM_PROVIDER == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=settings.OPENAI_MODEL, api_key=settings.OPENAI_API_KEY, temperature=0)
    if settings.LLM_PROVIDER == "azure_openai":
        from langchain_openai import AzureChatOpenAI
        return AzureChatOpenAI(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            temperature=0,
        )
    if settings.LLM_PROVIDER == "offline":
        return OfflineRulesModel()
    raise ValueError(f"Unknown LLM_PROVIDER '{settings.LLM_PROVIDER}'. Use offline, openai or azure_openai.")
