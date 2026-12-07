# Module 1: Cloud Setup, Antigravity IDE, `agents-cli` & Sample Data (~20 min)

In this module, you will verify your Google Cloud project, enable the required APIs, install **Google Antigravity** (or your preferred coding assistant), set up **`agents-cli`** and **ADK 2.0**, and seed the sample AIMfg manufacturing datasets in BigQuery and Vertex AI RAG Engine.

---

## Step 1.1: Verify Your GCP Project & Authentication (5 min)

1. Open a terminal (on your laptop or in **Cloud Shell**).
2. Log in to Google Cloud and configure your target Project ID:

```bash
export GOOGLE_CLOUD_PROJECT="YOUR_PROJECT_ID"
export GOOGLE_CLOUD_LOCATION="us-central1"

gcloud auth login
gcloud config set project "${GOOGLE_CLOUD_PROJECT}"
gcloud auth application-default login
gcloud auth application-default set-quota-project "${GOOGLE_CLOUD_PROJECT}"
```

3. Verify your account has sufficient permissions (Project Owner or Editor + IAM Admin + Model Armor Admin + BigQuery Admin for workshop setup):

```bash
gcloud config list --format="table(core.account, core.project)"
```

---

## Step 1.2: Enable Required Google Cloud APIs (3 min)

Run the provided helper script to enable Vertex AI, BigQuery, Managed BigQuery MCP, Cloud Storage, Agent Registry, Model Armor, Network Services/Security, and Cloud Observability APIs:

```bash
chmod +x scripts/*.sh
./scripts/enable_apis.sh "${GOOGLE_CLOUD_PROJECT}"
```

> **What just happened?**
> - `bigquery.googleapis.com` activates Google Cloud's **Managed Remote BigQuery MCP Server** at `https://bigquery.googleapis.com/mcp` (note: if `gcloud beta services mcp enable` prints `does not have MCP endpoint`, that is expected on newer gcloud builds—continue).
> - `aiplatform.googleapis.com` and `vectorsearch.googleapis.com` enable Gemini models, Vertex AI RAG Engine (Serverless mode), and Agent Platform Runtime.
> - `agentregistry.googleapis.com` and `modelarmor.googleapis.com` prepare your project for Module 4 governance.

---

## Step 1.3: Install Your Coding IDE / Assistant (5 min)

### Option A (Recommended): Google Antigravity
**Google Antigravity** is Google's agent-first coding IDE and CLI designed to work natively with Gemini Enterprise Agent Platform and `agents-cli` skills.

1. Download and install **Google Antigravity** from [antigravity.google](https://antigravity.google) (Desktop App + optional Antigravity CLI).
2. Sign in with your Google account and open this workshop folder (`aimfg-multi-agent-workshop/`) in Antigravity.

### Option B: Bring Your Own IDE or Coding Assistant
Prefer another tool? `agents-cli` works seamlessly with:
- **Gemini CLI** (`npm install -g @google/gemini-cli`)
- **Claude Code** or **Codex**
- **VS Code** / **Cursor** / **Cloud Shell Editor** (with integrated terminal)

---

## Step 1.4: Install `uv`, `agents-cli`, and ADK 2.0 (4 min)

1. Install **`uv`** (fast Python package & virtualenv manager) if you don't already have it:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Install **`google-agents-cli`** (`agents-cli`) and register its 7 Google Cloud Agent Platform skills into your coding assistant (Antigravity, Gemini CLI, Claude Code, etc.):

```bash
uvx google-agents-cli setup
```

> Follow the interactive prompts to:
> - Select your coding assistant (e.g., **Antigravity** or **Gemini CLI**)
> - Choose **Google Cloud / Vertex AI** and confirm your `GOOGLE_CLOUD_PROJECT` and `us-central1` region.

3. Install **ADK 2.0** (`google-adk>=2.0.0`) and all workshop Python dependencies into a local virtual environment:

```bash
uv sync
```

4. Create your `.env` file from the template and fill in your `GOOGLE_CLOUD_PROJECT`:

```bash
cp .env.example .env
# Edit .env (or use sed on Linux/macOS):
sed -i.bak "s/your-gcp-project-id/${GOOGLE_CLOUD_PROJECT}/g" .env && rm -f .env.bak
```

---

## Step 1.5: Load Sample AIMfg Manufacturing Data (3 min)

Now load the two datasets our agents will query in Module 3:

1. **BigQuery (`aimfg_shopfloor` dataset):** Loads `machine_telemetry.csv` (10 sensor records across `CNC-01`, `CNC-02`, `ROBOT-A1`, `PRESS-04`) and `maintenance_logs.csv` (5 work orders):

```bash
./scripts/setup_bigquery.sh "${GOOGLE_CLOUD_PROJECT}"
```

2. **Vertex AI RAG Engine (`aimfg-shopfloor-sops` corpus):** First switch `us-central1` to **Serverless mode** (prevents `400 INVALID_ARGUMENT` Spanner-mode restrictions on newer projects), then upload `SOP-001`, `SOP-002`, and `SOP-003` to Cloud Storage and index them in Vertex AI RAG:

```bash
TOKEN=$(gcloud auth print-access-token)
curl -sS -X PATCH \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"ragManagedDbConfig": {"serverless": {}}}' \
  "https://us-central1-aiplatform.googleapis.com/v1beta1/projects/${GOOGLE_CLOUD_PROJECT}/locations/us-central1/ragEngineConfig"

uv run python scripts/setup_rag.py
```

*(Tip: If `uv sync` / `uv run` returns `401 Unauthorized` against a corporate PyPI mirror, run `uv sync --frozen --default-index https://pypi.org/simple` and prefix `uv run` commands with `UV_NO_SYNC=1`.)*

---

## Module 1 Checkpoint

Run the verification script to confirm everything is green before moving to Module 2:

```bash
./scripts/verify_env.sh
```

You should see `[OK]` for `gcloud`, `bq`, `python3`, `uv`, active GCP project, ADC token, `agents-cli`, and `google-adk`, plus a populated `RAG_CORPUS_RESOURCE_NAME` in `.env`.

**Next:** [Module 2 — Solution Walkthrough & ADK 2.0 Deep-Dive](./module-2-solution-walkthrough.md)
