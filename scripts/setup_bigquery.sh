#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="${1:-${GOOGLE_CLOUD_PROJECT:-$(gcloud config get-value project 2>/dev/null)}}"
DATASET="${BQ_DATASET:-aimfg_shopfloor}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="${SCRIPT_DIR}/../data/bigquery"

if [[ -z "${PROJECT_ID}" || "${PROJECT_ID}" == "(unset)" ]]; then
  echo "Usage: ./scripts/setup_bigquery.sh <GCP_PROJECT_ID>"
  exit 1
fi

echo "Creating BigQuery dataset '${PROJECT_ID}:${DATASET}' (if not exists)..."
bq --project_id="${PROJECT_ID}" mk --force --dataset \
  --location=US \
  --description="AIMfg Smart Factory Workshop - Machine Telemetry & Maintenance Logs" \
  "${PROJECT_ID}:${DATASET}"

echo "Loading machine_telemetry.csv..."
bq --project_id="${PROJECT_ID}" load \
  --replace \
  --source_format=CSV \
  --skip_leading_rows=1 \
  --autodetect \
  "${PROJECT_ID}:${DATASET}.machine_telemetry" \
  "${DATA_DIR}/machine_telemetry.csv"

echo "Loading maintenance_logs.csv..."
bq --project_id="${PROJECT_ID}" load \
  --replace \
  --source_format=CSV \
  --skip_leading_rows=1 \
  --autodetect \
  "${PROJECT_ID}:${DATASET}.maintenance_logs" \
  "${DATA_DIR}/maintenance_logs.csv"

echo ""
echo "Verifying row counts:"
bq --project_id="${PROJECT_ID}" query --use_legacy_sql=false \
  "SELECT 'machine_telemetry' AS table_name, COUNT(*) AS rows FROM \`${PROJECT_ID}.${DATASET}.machine_telemetry\`
   UNION ALL
   SELECT 'maintenance_logs' AS table_name, COUNT(*) AS rows FROM \`${PROJECT_ID}.${DATASET}.maintenance_logs\`"

echo ""
echo "BigQuery sample data ready!"
