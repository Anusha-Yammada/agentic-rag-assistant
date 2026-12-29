import asyncio

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langgraph.graph.state import CompiledStateGraph

from app.agent.graph import AgentRunner
from app.agent.llm_factory import NO_ANSWER, OfflineRulesModel
from app.db.vector_store import vector_store


class ScriptedModel(GenericFakeChatModel):
    """Stands in for a tool-calling LLM: replies with a fixed list of messages."""

    def bind_tools(self, tools, **kwargs):
        return self


def call(name, **args):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": f"{name}-{args}"}])


def run(runner, query, session="s1"):
    return asyncio.run(runner.run(query, session))


def test_graph_is_langgraph():
    graph = AgentRunner(OfflineRulesModel()).graph
    assert isinstance(graph, CompiledStateGraph)
    assert {"agent", "tools"} <= set(graph.get_graph().nodes)


def test_policy_question_is_retrieved_and_cited(sample_docs):
    result = run(AgentRunner(OfflineRulesModel()), "What is the fee for a missed visit?")
    assert "$40" in result["final_answer"] and "[1]" in result["final_answer"]
    assert [s["step"] for s in result["execution_steps"]] == ["agent", "tools", "agent"]


def test_availability_question_uses_schedule_tool():
    result = run(AgentRunner(OfflineRulesModel()), "Any open cardiology slots on Monday?")
    assert result["execution_steps"][1]["tools_called"] == ["lookup_open_appointments"]
    assert "09:00" in result["final_answer"]


def test_off_topic_question_is_refused(sample_docs):
    result = run(AgentRunner(OfflineRulesModel()), "What is the capital of France?")
    assert result["final_answer"] == NO_ANSWER
    assert result["retrieved_sources"] == []


def test_model_can_chain_two_tools(sample_docs):
    model = ScriptedModel(messages=iter([
        call("search_knowledge_base", query="late cancellation fee"),
        call("lookup_open_appointments", specialty="cardiology", day="monday"),
        AIMessage(content="done"),
    ]))
    result = run(AgentRunner(model), "Fee and next slot?")
    assert result["final_answer"] == "done"
    assert [s["step"] for s in result["execution_steps"]] == ["agent", "tools", "agent", "tools", "agent"]


def test_endless_tool_calls_are_stopped():
    model = ScriptedModel(messages=iter(call("lookup_open_appointments", specialty="cardiology", day=str(i)) for i in range(99)))
    result = run(AgentRunner(model), "loop")
    assert result["error"].startswith("GraphRecursionError")


def test_memory_is_kept_per_session():
    runner = AgentRunner(OfflineRulesModel())
    run(runner, "Open cardiology slots?", "a")
    run(runner, "Open dermatology slots?", "a")
    run(runner, "Open cardiology slots?", "b")

    def human_turns(session):
        messages = runner.graph.get_state({"configurable": {"thread_id": session}}).values["messages"]
        return sum(m.type == "human" for m in messages)

    assert (human_turns("a"), human_turns("b")) == (2, 1)
