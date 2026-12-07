"""Specialist Agent 2 (Starter): Shopfloor Telemetry Analyst via Managed BigQuery MCP."""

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
    # TODO (Module 3 — Task 3.1): Replace this with McpToolset(StreamableHTTPConnectionParams(...))
    raise NotImplementedError("Complete Task 3A / Module 3 Task 3.1 in telemetry_agent.py")


def create_telemetry_agent() -> Agent:
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "<PROJECT_ID>")
    dataset = os.environ.get("BQ_DATASET", "aimfg_shopfloor")
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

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
   - `alert_status` values are uppercase: `'NORMAL'`, `'WARNING'`, `'CRITICAL'`.
2. `{project_id}.{dataset}.maintenance_logs`
   (columns: work_order_id, logged_date, machine_id, line_id, technician_role,
    issue_summary, root_cause, action_taken, downtime_minutes, status)
   - `status` values are uppercase: `'OPEN'`, `'CLOSED'`.

Rules:
- Always use `execute_sql_readonly` with fully qualified table names.
- Format `event_timestamp` in SQL with `FORMAT_TIMESTAMP('%Y-%m-%d %H:%M:%S UTC', event_timestamp)` so timestamps are exact.
- Calculate defect rate as `ROUND(SAFE_DIVIDE(defect_units, batch_units) * 100, 2)`.
- Present concise bullet points with exact numbers, timestamps, and work order IDs.
""",
        tools=[build_bigquery_mcp_toolset()],
    )
