"""ADK 2.0 Graph Workflow (Starter): Shopfloor Copilot."""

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


class TriageDecision(BaseModel):
    route: Literal["telemetry", "sop", "combined"] = Field(
        description="'telemetry' for BigQuery data; 'sop' for SOPs; 'combined' for both."
    )
    machine_id: str | None = Field(default=None)
    normalized_query: str = Field(description="Clean restatement for specialist agents.")


shopfloor_router_agent = Agent(
    name="shopfloor_router_agent",
    model=MODEL_NAME,
    output_schema=TriageDecision,
    instruction="""You are the AIMfg Shopfloor Triage Router.
Classify the user's manufacturing question into exactly one route:
- `telemetry`: machine metrics, vibration values, temperatures, defect counts, or maintenance logs.
- `sop`: procedures, thresholds, Lockout-Tagout (LOTO) steps, or quality escalation policies.
- `combined`: BOTH machine data/history AND troubleshooting, inspection, or safety procedures.

Return valid JSON matching the TriageDecision schema.""",
)


def _extract_text(payload: object) -> str:
    if isinstance(payload, str):
        return payload
    parts = getattr(payload, "parts", None)
    if parts:
        return "\n".join(p.text for p in parts if getattr(p, "text", None))
    return str(payload)


def dispatch_route(node_input: str | dict | TriageDecision | object) -> Event:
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


telemetry_bq_agent = create_telemetry_agent()
sop_rag_agent = create_sop_rag_agent()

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


def format_shift_brief(node_input: object) -> Event:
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


# TODO (Module 3 — Task 3.3): Wire the ADK 2.0 parallel Fan-Out/Fan-In sub-workflow
# (`combined_join` + `combined_workflow`) and conditional root `shopfloor_workflow`.
combined_workflow = None
shopfloor_workflow = None

root_agent = shopfloor_workflow
