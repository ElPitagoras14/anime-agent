from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from .state import AgenState
from .nodes import (
    agent_node,
    execute_tool_node,
    retry_node,
    should_retry_edge,
    should_continue_edge,
)


builder = StateGraph(AgenState)
builder.add_node("agent", agent_node)
builder.add_node("execute_tool", execute_tool_node)
builder.add_node("retry", retry_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges(
    "agent",
    should_continue_edge,
    {
        "execute_tool": "execute_tool",
        "end": END,
    },
)
builder.add_conditional_edges(
    "execute_tool",
    should_retry_edge,
)
builder.add_edge("retry", "agent")

memory = MemorySaver()

graph = builder.compile(checkpointer=memory)
