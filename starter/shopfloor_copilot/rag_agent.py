"""Specialist Agent 3 (Starter): Shopfloor SOP Knowledge Agent via Vertex AI RAG."""

import os
from google.adk import Agent
from google.adk.tools.retrieval.vertex_ai_rag_retrieval import VertexAiRagRetrieval
from vertexai import rag


def build_sop_rag_tool() -> VertexAiRagRetrieval:
    """Create the Vertex AI RAG Engine retrieval tool for plant SOPs."""
    corpus_name = os.environ.get("RAG_CORPUS_RESOURCE_NAME", "")
    if not corpus_name or "YOUR_CORPUS_ID" in corpus_name:
        raise ValueError(
            "RAG_CORPUS_RESOURCE_NAME is not configured. "
            "Run `uv run python scripts/setup_rag.py` in Module 1 first."
        )

    # TODO (Module 3 — Task 3.2): Replace this with VertexAiRagRetrieval(...)
    raise NotImplementedError("Complete Task 3B / Module 3 Task 3.2 in rag_agent.py")


def create_sop_rag_agent() -> Agent:
    model_name = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")

    return Agent(
        name="sop_rag_agent",
        model=model_name,
        description=(
            "Retrieves official manufacturing SOPs, LOTO safety checklists, and "
            "quality escalation policies from Agent Platform's Vertex AI RAG Engine."
        ),
        instruction="""You are the AIMfg Shopfloor SOP & Safety Specialist.
Always call `retrieve_shopfloor_sops` to ground your answer in official plant documentation.

Rules:
- Cite the exact SOP Document ID (e.g., SOP-001, SOP-002, SOP-003) for every threshold or step.
- Never invent safety procedures or suggest skipping Lockout-Tagout (LOTO).
- Present clear, numbered steps so a shift technician can follow them on a tablet.
""",
        tools=[build_sop_rag_tool()],
    )
