# Module 3: Build, Test Locally, Evaluate & Deploy (~45 min)

In this hands-on module, you will complete the 3-agent **Shopfloor Copilot** using ADK 2.0, test it locally in the web UI, run automated evaluations with **`agents-cli`**, and deploy it to **Gemini Enterprise Agent Platform Runtime** with **Agent Identity** enabled.

> **Using Antigravity?** Because you ran `uvx google-agents-cli setup` in Module 1, your coding assistant already has the ADK 2.0, eval, and deploy skills loaded! You can either write the code below directly or ask Antigravity to help explain and implement each `TODO`.

---

## Step 3.1: Connect Agent 2 to Managed BigQuery MCP (10 min)

Open [`starter/shopfloor_copilot/telemetry_agent.py`](../starter/shopfloor_copilot/telemetry_agent.py) and locate **`TODO (Module 3 — Task 3.1)`**.

Replace the `raise NotImplementedError(...)` inside `build_bigquery_mcp_toolset()` with:

```python
    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=BIGQUERY_MCP_URL,
            timeout=30,
        ),
        # Fetch a fresh OAuth token for every MCP request (your ADC locally,
        # the agent's own Agent Identity once deployed)
        header_provider=lambda _ctx: _get_gcp_auth_headers(),
        # Enforce least-privilege read-only SQL & metadata inspection tools
        tool_filter=[
            "list_dataset_ids",
            "list_table_ids",
            "get_table_info",
            "execute_sql_readonly",
        ],
    )
```

**Why this matters:**
- `BIGQUERY_MCP_URL` (`https://bigquery.googleapis.com/mcp`) requires zero local servers or containers.
- `tool_filter` ensures the LLM can only read schemas and run `SELECT` queries (`execute_sql_readonly`), never mutate production tables.

---

## Step 3.2: Connect Agent 3 to Agent Platform RAG (5 min)

Open [`starter/shopfloor_copilot/rag_agent.py`](../starter/shopfloor_copilot/rag_agent.py) and locate **`TODO (Module 3 — Task 3.2)`**.

Replace the `raise NotImplementedError(...)` inside `build_sop_rag_tool()` with:

```python
    return VertexAiRagRetrieval(
        name="retrieve_shopfloor_sops",
        description=(
            "Retrieves verified AIMfg plant Standard Operating Procedures (SOP-001 CNC Vibration, "
            "SOP-002 Lockout-Tagout Safety, SOP-003 Quality Defect Escalation)."
        ),
        rag_resources=[rag.RagResource(rag_corpus=corpus_name)],
        similarity_top_k=5,
    )
```

---

## Step 3.3: Wire the ADK 2.0 Graph Workflow (10 min)

Open [`starter/shopfloor_copilot/agent.py`](../starter/shopfloor_copilot/agent.py) and locate **`TODO (Module 3 — Task 3.3)`**.

Replace `combined_workflow = None` and `shopfloor_workflow = None` with the ADK 2.0 **Fan-Out / Fan-In** sub-workflow and **Conditional Routing** root graph:

```python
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
```

> **Tip:** Stuck on a syntax typo? Compare your files against `solution_code/shopfloor_copilot/`.

---

## Step 3.4: Test Locally with `adk web` / `agents-cli playground` (8 min)

Launch the local interactive ADK developer UI pointing at your `starter/` directory:

```bash
uv run adk web starter
```
*(Alternatively, you can run `agents-cli playground` from the project root.)*

Open the local URL printed in the terminal (usually `http://127.0.0.1:8000`), select **`shopfloor_copilot`**, and test all 3 routes:

1. **Telemetry route (BigQuery MCP):**
   > *"Which machines had CRITICAL vibration alerts in BigQuery this week?"*
   - Inspect the trace panel: confirm `dispatch_route` emitted `route="telemetry"` and `telemetry_bq_agent` invoked `execute_sql_readonly`.
2. **SOP route (Vertex AI RAG):**
   > *"What are the mandatory 6 Lockout-Tagout steps before inspecting a CNC spindle?"*
   - Confirm `route="sop"` and `sop_rag_agent` cited **SOP-002**.
3. **Combined route (ADK 2.0 Fan-Out / Fan-In):**
   > *"CNC-02 is alerting on vibration again. Show its open work orders and give me the inspection checklist and bearing replacement trigger."*
   - Confirm **both** `telemetry_bq_agent` and `sop_rag_agent` ran in parallel, merged in `combined_synthesis_agent`, and finished with the deterministic `format_shift_brief` safety footer!

Press `Ctrl+C` in the terminal when finished testing locally.

---

## Step 3.5: Run Automated Evaluations with `agents-cli` (5 min)

Before deploying to production, verify quality and accuracy against our 4 manufacturing test cases in [`tests/eval/datasets/shopfloor_eval.json`](../tests/eval/datasets/shopfloor_eval.json):

```bash
agents-cli eval run \
  --dataset tests/eval/datasets/shopfloor_eval.json \
  --metrics general_quality
```

> **What to look for:**
> - `agents-cli` executes each prompt, grades the traces with LLM-as-a-judge, and saves `.json` and `.html` reports under `artifacts/grade_results/`.
> - Try `agents-cli eval analyze` if any test case scores below `0.75` to inspect root causes.
> - In CI/CD, you can enforce quality gates with `--fail-under general_quality=0.75`.

---

## Step 3.6: Deploy to Agent Platform Runtime (7 min)

Now deploy **Shopfloor Copilot** to **Gemini Enterprise Agent Platform (Managed Agent Runtime)** with **`identity_type="AGENT_IDENTITY"`** enabled.

### Option A: Deploy via `agents-cli` (Coding Assistant Prompt)
In **Antigravity** (or Gemini CLI), prompt your assistant:
> *"Using your google-agents-cli-deploy skill, deploy `starter/shopfloor_copilot` to Agent Platform Runtime in `us-central1` with Agent Identity enabled."*

### Option B: One-Command Python Deployment Script
Run the included deployment script (set `DEPLOY_SOURCE=starter` to deploy your code, or leave default `solution_code`):

```bash
DEPLOY_SOURCE=starter uv run python scripts/deploy_agent_platform.py
```

Copy the **`Resource Name`** printed at the end—you will use it in Module 4:
```text
projects/<PROJECT_NUMBER>/locations/us-central1/reasoningEngines/<ENGINE_ID>
```

---

## Module 3 Checkpoint

You now have a live, 3-agent ADK 2.0 Graph Workflow running on **Gemini Enterprise Agent Platform**, evaluated with `agents-cli`, and connected to both **Managed BigQuery MCP** and **Vertex AI RAG Engine**!

**Next:** [Module 4 — Agent Identity, Agent Gateway & Model Armor](./module-4-identity-gateway-model-armor.md)
