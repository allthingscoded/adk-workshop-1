"""ADK 2.0 Graph Workflow: Shopfloor Copilot (Router + BigQuery MCP + Vertex AI RAG).

Demonstrates ADK 2.0's Graph-Based Workflow Runtime:
  1. Typed Pydantic contract for triage routing (`TriageDecision`)
  2. Conditional routing edges (`telemetry`, `sop`, `combined`)
  3. Parallel Fan-Out / Fan-In (`JoinNode`) for hybrid telemetry + SOP incident queries
  4. Mixing LLM Agents with deterministic Python formatting nodes
"""

import json
import os
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google.adk import Agent, Event, Workflow
from google.adk.workflow import JoinNode, START
from google.genai import types

from .rag_agent import create_sop_rag_agent
from .telemetry_agent import create_telemetry_agent

load_dotenv(override=True)
MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")


# 1. Typed Data Contract between Router LLM and Deterministic Dispatcher
class TriageDecision(BaseModel):
    route: Literal["telemetry", "sop", "combined"] = Field(
        description=(
            "'telemetry' for BigQuery sensor/log metrics only; "
            "'sop' for safety/SOP/policy questions only; "
            "'combined' when the user needs BOTH live machine data AND SOP/safety steps."
        )
    )
    machine_id: str | None = Field(
        default=None,
        description="Extracted machine ID if mentioned (e.g., CNC-02, PRESS-04).",
    )
    normalized_query: str = Field(
        description="Clean restatement of the operator's request for downstream specialists."
    )


# 2. Agent 1: Router / Triage Classifier Agent
shopfloor_router_agent = Agent(
    name="shopfloor_router_agent",
    model=MODEL_NAME,
    output_schema=TriageDecision,
    instruction="""You are the AIMfg Shopfloor Triage Router.
Classify the user's manufacturing question into exactly one route:
- `telemetry`: asks for machine metrics, vibration values, temperatures, defect counts, or maintenance logs.
- `sop`: asks for procedures, thresholds, Lockout-Tagout (LOTO) steps, or quality escalation policies.
- `combined`: asks for BOTH machine data/history AND troubleshooting, inspection, or safety procedures.

Return valid JSON matching the TriageDecision schema.""",
)


def _extract_text(payload: object) -> str:
    if isinstance(payload, str):
        return payload
    parts = getattr(payload, "parts", None)
    if parts:
        return "\n".join(p.text for p in parts if getattr(p, "text", None))
    return str(payload)


# 3. Deterministic Python Router Node (emits ADK 2.0 Event with `route`)
def dispatch_route(node_input: str | dict | TriageDecision | object) -> Event:
    """Deterministically inspects the router's typed decision and sets Event.route."""
    if isinstance(node_input, TriageDecision):
        decision = node_input
    elif isinstance(node_input, dict):
        decision = TriageDecision(**node_input)
    else:
        decision = TriageDecision(**json.loads(_extract_text(node_input)))

    context_prefix = f"[Machine: {decision.machine_id}] " if decision.machine_id else ""
    return Event(
        output=f"{context_prefix}{decision.normalized_query}",
        route=decision.route,
    )


# 4. Specialist Agents (Agent 2 = BigQuery MCP, Agent 3 = Vertex AI RAG)
telemetry_bq_agent = create_telemetry_agent()
sop_rag_agent = create_sop_rag_agent()


# 5. Synthesis Agent for Combined Fan-In Branch
combined_synthesis_agent = Agent(
    name="combined_synthesis_agent",
    model=MODEL_NAME,
    instruction="""You are the AIMfg Shift Supervisor Assistant.
You receive combined findings from `telemetry_bq_agent` (BigQuery telemetry & maintenance logs)
and `sop_rag_agent` (Vertex AI RAG SOP guidance).
Synthesize ONLY the provided findings into one Shift Incident Brief with:
(1) Telemetry & Logs, (2) Safety & Inspection Steps (cite exact SOP IDs from the SOP findings),
and (3) Recommended Immediate Action. Never invent work orders, timestamps, or SOP IDs.""",
)


# 6. Deterministic Final Formatting Node (no LLM tokens spent on boilerplate)
def format_shift_brief(node_input: object) -> Event:
    """Adds a consistent AIMfg Shopfloor Copilot header & safety footer."""
    text = _extract_text(node_input)
    formatted = (
        "=== AIMfg Shopfloor Copilot Brief ===\n\n"
        f"{text.strip()}\n\n"
        "---\n"
        "Safety Notice: Always verify physical zero-energy state (SOP-002 LOTO) "
        "before performing any hands-on equipment maintenance."
    )
    return Event(
        content=types.Content(role="model", parts=[types.Part(text=formatted)]),
        output=formatted,
    )


# 7. Nested Fan-Out / Fan-In Sub-Workflow for `combined` requests
combined_join = JoinNode(name="combined_join")

combined_workflow = Workflow(
    name="combined_telemetry_and_sop_workflow",
    edges=[
        # Fan-Out: run BigQuery MCP Agent and RAG SOP Agent in parallel
        (START, telemetry_bq_agent),
        (START, sop_rag_agent),
        # Fan-In: wait for both specialist outputs, then merge into synthesis agent
        (telemetry_bq_agent, combined_join),
        (sop_rag_agent, combined_join),
        (combined_join, combined_synthesis_agent),
    ],
)


# 8. Root ADK 2.0 Graph Workflow
shopfloor_workflow = Workflow(
    name="aimfg_shopfloor_copilot",
    edges=[
        (START, shopfloor_router_agent),
        (shopfloor_router_agent, dispatch_route),
        # Conditional routing based on Event.route
        (
            dispatch_route,
            {
                "telemetry": telemetry_bq_agent,
                "sop": sop_rag_agent,
                "combined": combined_workflow,
            },
        ),
        (telemetry_bq_agent, format_shift_brief),
        (sop_rag_agent, format_shift_brief),
        (combined_workflow, format_shift_brief),
    ],
)

# Standard ADK entrypoint picked up by `adk web`, `agents-cli`, and Agent Runtime
root_agent = shopfloor_workflow
