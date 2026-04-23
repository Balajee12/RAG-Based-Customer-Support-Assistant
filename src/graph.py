from typing import TypedDict
from langgraph.graph import StateGraph, END

from src.router import detect_intent, route
from src.retriever import retrieve
from src.llm import call_llm
from src.hitl import escalate


# ── State Schema ──────────────────────────────────────────────────────────────

class GraphState(TypedDict):
    query: str
    intent: str
    context: list[str]
    prompt: str
    answer: str


# ── Nodes ─────────────────────────────────────────────────────────────────────

def input_node(state: GraphState) -> GraphState:
    """Detects intent and sets it on state."""
    state["intent"] = detect_intent(state["query"])
    return state


def rag_node(state: GraphState) -> GraphState:
    """Retrieves context and generates answer via LLM."""
    chunks = retrieve(state["query"])
    context = "\n\n".join(chunks)

    prompt = (
        f"You are a helpful customer support assistant.\n"
        f"Use the context below to answer the user's question accurately.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {state['query']}\n\n"
        f"Answer:"
    )

    state["context"] = chunks
    state["prompt"] = prompt
    state["answer"] = call_llm(prompt)
    return state


def greeting_node(state: GraphState) -> GraphState:
    """Handles greetings without hitting the LLM."""
    state["answer"] = (
        "Hello! I'm your RAG-powered customer support assistant. "
        "How can I help you today?"
    )
    return state


def escalation_node(state: GraphState) -> GraphState:
    """Triggers HITL escalation."""
    state["answer"] = escalate(state["query"])
    return state


# ── Graph Builder ─────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    graph = StateGraph(GraphState)

    graph.add_node("input", input_node)
    graph.add_node("rag", rag_node)
    graph.add_node("greeting", greeting_node)
    graph.add_node("escalate", escalation_node)

    graph.set_entry_point("input")

    graph.add_conditional_edges(
        "input",
        route,
        {
            "rag": "rag",
            "greeting": "greeting",
            "escalate": "escalate",
        },
    )

    graph.add_edge("rag", END)
    graph.add_edge("greeting", END)
    graph.add_edge("escalate", END)

    return graph.compile()


# Singleton compiled graph
compiled_graph = build_graph()


def run_graph(query: str) -> str:
    result = compiled_graph.invoke({"query": query})
    return result["answer"]
