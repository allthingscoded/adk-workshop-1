"""Specialist Agent 2: Shopfloor Telemetry Analyst using Managed BigQuery MCP."""

import os
import google.auth
import google.auth.transport.requests
from google.adk import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

BIGQUERY_MCP_URL = "https://bigquery.googleapis.com/mcp"


def _get_gcp_auth_headers() -> dict[str, str]:
    """Fetch fresh Application Default Credentials / Agent Identity OAuth headers."""
    credentials, _ = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    credentials.refresh(google.auth.transport.requests.Request())
    headers: dict[str, str] = {"Authorization": f"Bearer {credentials.token}"}
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("BQ_PROJECT_ID")
    if project_id:
        headers["x-goog-user-project"] = project_id
    return headers


def build_bigquery_mcp_toolset() -> McpToolset:
    """Connect to Google Cloud's Managed Remote BigQuery MCP server (read-only)."""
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


def create_telemetry_agent() -> Agent:
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "<PROJECT_ID>")
    dataset = os.environ.get("BQ_DATASET", "aimfg_shopfloor")
    model_name = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")

    return Agent(
        name="telemetry_bq_agent",
        model=model_name,
        description=(
            "Queries BigQuery shopfloor machine telemetry and maintenance logs "
            "via Google Cloud's Managed BigQuery MCP server."
        ),
        instruction=f"""You are the AIMfg Shopfloor Telemetry Analyst.
Use the BigQuery MCP tools to answer quantitative questions about factory equipment.

Target BigQuery project: `{project_id}`
Target dataset: `{dataset}`
Available tables:
1. `{project_id}.{dataset}.machine_telemetry`
   (columns: event_timestamp, plant_zone, line_id, machine_id, machine_type,
    vibration_mm_s, spindle_temp_c, rpm, batch_units, defect_units, alert_status)
2. `{project_id}.{dataset}.maintenance_logs`
   (columns: work_order_id, logged_date, machine_id, line_id, technician_role,
    issue_summary, root_cause, action_taken, downtime_minutes, status)

Rules:
- Always use `execute_sql_readonly` with fully qualified table names.
- Calculate defect rate as `ROUND(SAFE_DIVIDE(defect_units, batch_units) * 100, 2)` when asked about quality.
- Present concise bullet points with exact numbers, timestamps, and work order IDs.
""",
        tools=[build_bigquery_mcp_toolset()],
    )
