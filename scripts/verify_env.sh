#!/usr/bin/env bash
set -euo pipefail

echo "=== AIMfg Multi-Agent Workshop: Environment Verification ==="

check_cmd() {
  if command -v "$1" >/dev/null 2>&1; then
    echo "  [OK] $1 found: $(command -v "$1")"
  else
    echo "  [MISSING] $1 is not installed or not in PATH."
    MISSING=1
  fi
}

MISSING=0
check_cmd gcloud
check_cmd bq
check_cmd python3
check_cmd uv

echo ""
echo "--- Python Version ---"
python3 --version || true

echo ""
echo "--- GCP Configuration ---"
PROJECT_ID=$(gcloud config get-value project 2>/dev/null || true)
ACCOUNT=$(gcloud config get-value account 2>/dev/null || true)
if [[ -z "${PROJECT_ID}" || "${PROJECT_ID}" == "(unset)" ]]; then
  echo "  [WARN] No default GCP project set. Run: gcloud config set project YOUR_PROJECT_ID"
  MISSING=1
else
  echo "  [OK] Active GCP Project: ${PROJECT_ID}"
fi
echo "  [OK] Active GCP Account: ${ACCOUNT:-unset}"

echo ""
echo "--- Application Default Credentials (ADC) ---"
if gcloud auth application-default print-access-token >/dev/null 2>&1; then
  echo "  [OK] ADC token is valid."
else
  echo "  [WARN] ADC not configured. Run: gcloud auth application-default login"
  MISSING=1
fi

echo ""
echo "--- agents-cli & ADK Check ---"
if command -v agents-cli >/dev/null 2>&1; then
  echo "  [OK] agents-cli found: $(agents-cli --version 2>/dev/null || echo 'installed')"
else
  echo "  [INFO] agents-cli not yet installed. Run: uvx google-agents-cli setup"
fi

if uv run python -c "import google.adk; print(getattr(google.adk, '__version__', 'installed'))" >/dev/null 2>&1; then
  ADK_VER=$(uv run python -c "import google.adk; print(getattr(google.adk, '__version__', 'installed'))")
  echo "  [OK] google-adk installed: ${ADK_VER}"
else
  echo "  [INFO] google-adk not yet installed in venv. Run: uv sync"
fi

if [[ "${MISSING}" -ne 0 ]]; then
  echo ""
  echo "Some prerequisites need attention. Follow Module 1 to complete setup."
  exit 1
fi

echo ""
echo "All core prerequisites verified!"
