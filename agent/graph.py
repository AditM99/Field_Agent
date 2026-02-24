"""
LangGraph StateGraph definition for the FieldBrain diagnostic agent.

Flow: analyze_fault → lookup_parts → generate_recommendations → generate_report
"""

from typing import TypedDict, Annotated
import operator

from langgraph.graph import StateGraph, END

from agent.tools import analyze_fault, lookup_parts, generate_recommendations
from report.generator import generate_pdf_report


# ── State schema ──────────────────────────────────────────────────────────────

class FieldBrainState(TypedDict):
    fault_description: str        # Raw technician input
    fault_analysis: dict          # Structured output from LLM analysis
    retrieved_parts: list         # Top-5 FAISS results
    recommendations: list         # Ranked top-3 with reasoning
    report_path: str              # Absolute path to generated PDF


# ── Node functions ────────────────────────────────────────────────────────────

def node_analyze_fault(state: FieldBrainState) -> dict:
    """LLM node: extract structured fault info from raw description."""
    analysis = analyze_fault(state["fault_description"])
    return {"fault_analysis": analysis}


def node_lookup_parts(state: FieldBrainState) -> dict:
    """RAG node: semantic search for relevant parts."""
    parts = lookup_parts(state["fault_analysis"])
    return {"retrieved_parts": parts}


def node_generate_recommendations(state: FieldBrainState) -> dict:
    """LLM node: rank and explain top 3 parts."""
    recs = generate_recommendations(state["fault_analysis"], state["retrieved_parts"])
    return {"recommendations": recs}


def node_generate_report(state: FieldBrainState) -> dict:
    """Tool node: generate PDF service report."""
    path = generate_pdf_report(
        fault_description=state["fault_description"],
        fault_analysis=state["fault_analysis"],
        recommendations=state["recommendations"],
    )
    return {"report_path": path}


# ── Graph assembly ────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    graph = StateGraph(FieldBrainState)

    graph.add_node("analyze_fault", node_analyze_fault)
    graph.add_node("lookup_parts", node_lookup_parts)
    graph.add_node("generate_recommendations", node_generate_recommendations)
    graph.add_node("generate_report", node_generate_report)

    graph.set_entry_point("analyze_fault")
    graph.add_edge("analyze_fault", "lookup_parts")
    graph.add_edge("lookup_parts", "generate_recommendations")
    graph.add_edge("generate_recommendations", "generate_report")
    graph.add_edge("generate_report", END)

    return graph.compile()


# Singleton compiled graph
_agent = None

def get_agent():
    global _agent
    if _agent is None:
        _agent = build_graph()
    return _agent


def run_diagnosis(fault_description: str) -> FieldBrainState:
    """Run the full diagnostic pipeline and return final state."""
    agent = get_agent()
    initial_state = FieldBrainState(
        fault_description=fault_description,
        fault_analysis={},
        retrieved_parts=[],
        recommendations=[],
        report_path="",
    )
    result = agent.invoke(initial_state)
    return result
