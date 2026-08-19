import time
from typing import Dict, Any, List
from app.agent.state import AgentState
from app.agent.llm_factory import SyntheticLLM
from app.agent.tools import search_knowledge_base_tool, lookup_business_status_tool, lookup_enterprise_policy_tool
from app.services.evaluation import evaluation_logger

class LangGraphAgentOrchestrator:
    """Orchestrates agent state graph execution."""

    def __init__(self):
        self.synthetic_llm = SyntheticLLM()

    def router_node(self, state: AgentState) -> AgentState:
        """Node 1: Evaluates user query and decides tool selection or routing."""
        step_start = time.time()
        query = state["query"]
        
        routing_decision = self.synthetic_llm.route_query(query)
        
        state["execution_steps"].append({
            "step": "router_node",
            "decision": routing_decision,
            "duration_ms": round((time.time() - step_start) * 1000, 2)
        })

        if routing_decision["action"] == "call_tool":
            state["next_action"] = "execute_tools"
            state["tools_to_call"] = [{
                "name": routing_decision["tool"],
                "args": routing_decision.get("args", {})
            }]
        else:
            state["next_action"] = "generate_answer"

        return state

    def execute_tools_node(self, state: AgentState) -> AgentState:
        """Node 2: Executes selected tools (RAG search, business API lookups)."""
        step_start = time.time()
        tool_results = []
        retrieved_sources = []

        for tool_call in state.get("tools_to_call", []):
            name = tool_call["name"]
            args = tool_call["args"]

            if name == "search_knowledge_base":
                res = search_knowledge_base_tool(query=args.get("query", state["query"]))
                tool_results.append(res)
                retrieved_sources.extend(res.get("sources", []))
            elif name == "lookup_business_status":
                res = lookup_business_status_tool(service_name=args.get("service_name", "all"))
                tool_results.append(res)
            elif name == "lookup_enterprise_policy":
                res = lookup_enterprise_policy_tool(topic=args.get("topic", state["query"]))
                tool_results.append(res)

        state["tool_results"] = tool_results
        state["retrieved_sources"] = retrieved_sources
        state["next_action"] = "generate_answer"

        state["execution_steps"].append({
            "step": "execute_tools_node",
            "tools_called": [t["name"] for t in state["tools_to_call"]],
            "duration_ms": round((time.time() - step_start) * 1000, 2)
        })

        return state

    def generate_answer_node(self, state: AgentState) -> AgentState:
        """Node 3: Synthesizes final answer with source attributions."""
        step_start = time.time()
        
        answer = self.synthetic_llm.generate_synthesis(
            query=state["query"],
            tool_results=state.get("tool_results", []),
            retrieved_sources=state.get("retrieved_sources", [])
        )

        state["final_answer"] = answer
        state["next_action"] = "log_evaluation"

        state["execution_steps"].append({
            "step": "generate_answer_node",
            "duration_ms": round((time.time() - step_start) * 1000, 2)
        })

        return state

    def log_evaluation_node(self, state: AgentState) -> AgentState:
        """Node 4: Records evaluation telemetry for performance tracking."""
        step_start = time.time()
        
        tools_called = []
        for step in state["execution_steps"]:
            if "tools_called" in step:
                tools_called.extend(step["tools_called"])

        evaluation_logger.log_run(
            query=state["query"],
            latency_ms=state.get("latency_ms", 0.0),
            tools_called=tools_called,
            retrieved_sources=state.get("retrieved_sources", []),
            status="success" if not state.get("error") else "failed",
            error_message=state.get("error")
        )

        state["execution_steps"].append({
            "step": "log_evaluation_node",
            "duration_ms": round((time.time() - step_start) * 1000, 2)
        })

        return state

    def run(self, query: str, session_id: str = "default_session") -> AgentState:
        """Runs the complete LangGraph state machine execution flow."""
        start_time = time.time()
        
        state: AgentState = {
            "query": query,
            "session_id": session_id,
            "messages": [{"role": "user", "content": query}],
            "next_action": "router_node",
            "tools_to_call": [],
            "tool_results": [],
            "retrieved_sources": [],
            "final_answer": None,
            "execution_steps": [],
            "latency_ms": 0.0,
            "error": None
        }

        try:
            # Graph state machine execution pipeline
            state = self.router_node(state)
            if state["next_action"] == "execute_tools":
                state = self.execute_tools_node(state)
            state = self.generate_answer_node(state)
            
            state["latency_ms"] = round((time.time() - start_time) * 1000, 2)
            state = self.log_evaluation_node(state)
        except Exception as e:
            state["error"] = str(e)
            state["latency_ms"] = round((time.time() - start_time) * 1000, 2)
            state = self.log_evaluation_node(state)

        return state

agent_orchestrator = LangGraphAgentOrchestrator()
