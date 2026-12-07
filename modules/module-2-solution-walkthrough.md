# Module 2: Solution Walkthrough & ADK 2.0 Deep-Dive (~15 min)

Before writing code, let's align on **what** we are building, **why** the architecture is structured this way, and **what makes ADK 2.0 different** from earlier agent frameworks.

---

## Step 2.1: Review the Customer Solution Document (7 min)

Open and review **[solution/SOLUTION_DOCUMENT.md](../solution/SOLUTION_DOCUMENT.md)** with the group.

Focus on three takeaways:

1. **The AIMfg Smart Factory Use Case:**
   - Shift supervisors and maintenance engineers need answers that span **structured telemetry** (BigQuery) and **unstructured SOPs/safety manuals** (Vertex AI RAG).
   - Example: *"CNC-02 just triggered a CRITICAL vibration alert. Show its open work orders and tell me the exact inspection and Lockout-Tagout steps."*
2. **Why 3 Agents Instead of 1 Monolithic Prompt?**
   - **Separation of Concerns:** `telemetry_bq_agent` focuses strictly on SQL generation against BigQuery; `sop_rag_agent` focuses strictly on grounded SOP citations.
   - **Tool Isolation Best Practice:** Keeping `VertexAiRagRetrieval` in its own specialist agent avoids tool-calling conflicts with MCP toolsets and lets you tune RAG `similarity_top_k` independently.
   - **Easier Evals & Least Privilege:** You can evaluate routing, SQL accuracy, and SOP grounding separately—and apply tighter security boundaries.
3. **Why Managed BigQuery MCP (`https://bigquery.googleapis.com/mcp`)?**
   - Zero custom database proxy or connector code to maintain.
   - Standardized **Model Context Protocol (MCP)** over Streamable HTTP with native Google Cloud IAM / OAuth and a read-only `tool_filter` (`execute_sql_readonly`).

---

## Step 2.2: What's New in ADK 2.0? (5 min)

In ADK 1.x, multi-agent systems relied heavily on an LLM orchestrator deciding on the fly which sub-agent to call next. While flexible, pure LLM routing can be non-deterministic, slow, and hard to audit in regulated manufacturing environments.

**ADK 2.0** introduces a **Graph-Based Workflow Runtime** (`Workflow`) that lets you combine deterministic software engineering with generative AI reasoning:

| Feature | Why It Matters in Manufacturing |
| :--- | :--- |
| **Explicit Graph (`Workflow` + `START` + `edges`)** | You declare exact paths between nodes. The LLM only handles reasoning; Python handles control flow and formatting. |
| **Typed Contracts (Pydantic `output_schema`)** | The router outputs a validated `TriageDecision` (`route`, `machine_id`, `normalized_query`)—no brittle string parsing. |
| **Conditional Routing Edges** | Deterministic Python node `dispatch_route()` emits `Event(route=...)` so ADK dispatches to `telemetry`, `sop`, or `combined`. |
| **Fan-Out / Fan-In** | For `combined` queries, ADK executes `telemetry_bq_agent` and `sop_rag_agent` **in parallel**, then merges both into `combined_synthesis_agent`. |
| **Deterministic Code Nodes** | `format_shift_brief()` appends a mandatory safety footer (reminding technicians of SOP-002 LOTO) with **0 LLM tokens** and **100% reliability**. |
| **Human-in-the-Loop (HITL) Ready** | ADK 2.0 graphs natively support pausing mid-graph for human sign-off (ideal future extension: approving a new maintenance work order). |

---

## Step 2.3: Inspect the Workshop Starter Files (3 min)

Open the `starter/shopfloor_copilot/` folder in Antigravity (or your IDE):

```text
starter/shopfloor_copilot/
├── telemetry_agent.py   # Agent 2: BigQuery MCP (TODO 3.1)
├── rag_agent.py         # Agent 3: Vertex AI RAG (TODO 3.2)
└── agent.py             # Agent 1 (Router) + ADK 2.0 Graph Workflow (TODO 3.3)
```

Notice how all boilerplate (auth helper, prompts, Pydantic schema, synthesis agent, and deterministic formatter) is already scaffolded so you can focus 100% on the core ADK 2.0, MCP, and RAG building blocks in Module 3!

**Next:** [Module 3 — Build, Test Locally, Evaluate & Deploy on Agent Platform](./module-3-build-eval-deploy.md)
