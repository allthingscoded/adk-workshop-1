#!/usr/bin/env python3
"""Deploys Shopfloor Copilot (ADK 2.0) to Gemini Enterprise Agent Platform Runtime
with auto-provisioned Agent Identity enabled.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
import vertexai
from vertexai import agent_engines

REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env")

# Allow choosing 'starter' or 'solution_code' (defaults to solution_code for reliability)
SOURCE_MODE = os.environ.get("DEPLOY_SOURCE", "solution_code")
sys.path.insert(0, str(REPO_ROOT / SOURCE_MODE))

from shopfloor_copilot.agent import root_agent  # noqa: E402


def main() -> None:
    project_id = os.environ["GOOGLE_CLOUD_PROJECT"]
    raw_loc = os.environ.get("VERTEX_REGION") or os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
    location = "us-central1" if raw_loc == "global" else raw_loc
    staging_bucket = os.environ.get("STAGING_BUCKET", f"gs://{project_id}-aimfg-workshop")

    print(f"Deploying Shopfloor Copilot ({SOURCE_MODE}) to Agent Platform Runtime...")
    print(f"  Project:        {project_id}")
    print(f"  Location:       {location}")
    print(f"  Staging Bucket: {staging_bucket}")

    vertexai.init(
        project=project_id,
        location=location,
        staging_bucket=staging_bucket,
    )

    adk_app = agent_engines.AdkApp(
        agent=root_agent,
        enable_tracing=True,
    )

    # Change into the source parent dir so extra_packages archives `shopfloor_copilot/`
    # at the top level of dependencies.tar.gz (importable as `shopfloor_copilot`).
    os.chdir(REPO_ROOT / SOURCE_MODE)

    remote_agent = agent_engines.create(
        agent_engine=adk_app,
        display_name="aimfg-shopfloor-copilot",
        description="AIMfg 3-Agent ADK 2.0 Workflow (Router + BigQuery MCP + Vertex AI RAG)",
        requirements=[
            "google-adk[mcp]>=2.0.0",
            "google-cloud-aiplatform[adk,agent_engines]>=1.95.0",
            "google-auth>=2.35.0",
            "pydantic>=2.9.0",
            "python-dotenv>=1.0.1",
        ],
        # Ship our local agent package at top level of dependencies.tar.gz
        extra_packages=["shopfloor_copilot"],
        env_vars={
            "GOOGLE_GENAI_USE_VERTEXAI": "TRUE",
            "GOOGLE_CLOUD_LOCATION": "global",
            "GOOGLE_API_ENABLE_RUNTIME_BOUND_TOKEN": "false",
            "BQ_PROJECT_ID": project_id,
            "BQ_DATASET": os.environ.get("BQ_DATASET", "aimfg_shopfloor"),
            "RAG_CORPUS_RESOURCE_NAME": os.environ.get("RAG_CORPUS_RESOURCE_NAME", ""),
            "GEMINI_MODEL": os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
        },
        # Enables cryptographically verifiable Agent Identity (Module 4)
        identity_type="AGENT_IDENTITY",
    )

    print("\nDeployment succeeded!")
    print(f"  Resource Name: {remote_agent.resource_name}")
    print("\nNext: Inspect your auto-provisioned Agent Identity in Module 4.")


if __name__ == "__main__":
    main()
