from langgraph.graph import MessagesState


class AgentState(MessagesState):
    """Conversation state. LangGraph appends messages and checkpoints them per session."""
