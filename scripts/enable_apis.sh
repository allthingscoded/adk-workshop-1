#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="${1:-${GOOGLE_CLOUD_PROJECT:-$(gcloud config get-value project 2>/dev/null)}}"
if [[ -z "${PROJECT_ID}" || "${PROJECT_ID}" == "(unset)" ]]; then
  echo "Usage: ./scripts/enable_apis.sh <GCP_PROJECT_ID>"
  exit 1
fi

echo "Enabling required Google Cloud APIs for project: ${PROJECT_ID}..."

gcloud services enable \
  aiplatform.googleapis.com \
  vectorsearch.googleapis.com \
  bigquery.googleapis.com \
  storage.googleapis.com \
  agentregistry.googleapis.com \
  modelarmor.googleapis.com \
  networkservices.googleapis.com \
  networksecurity.googleapis.com \
  iam.googleapis.com \
  cloudresourcemanager.googleapis.com \
  logging.googleapis.com \
  monitoring.googleapis.com \
  cloudtrace.googleapis.com \
  --project="${PROJECT_ID}"

echo ""
echo "Enabling Managed Remote BigQuery MCP server endpoint (bigquery.googleapis.com)..."
gcloud beta services mcp enable bigquery.googleapis.com --project="${PROJECT_ID}" || \
  echo "[NOTE] If 'gcloud beta services mcp enable' is not available in your gcloud version, run 'gcloud components update' or verify BigQuery MCP is already active via BigQuery API."

echo ""
echo "API enablement complete for ${PROJECT_ID}."
