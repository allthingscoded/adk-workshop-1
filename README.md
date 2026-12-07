# Smart Factory Multi-Agent Workshop (AIMfg Edition)

> **Build, Evaluate, Deploy, and Govern a 3-Agent Manufacturing Assistant with ADK 2.0, `agents-cli`, Managed BigQuery MCP, Vertex AI RAG, Agent Identity, Agent Gateway, and Model Armor.**

This express hands-on workshop (~90–120 minutes) guides developers, solution architects, and manufacturing IT/OT teams through building **Shopfloor Copilot**—a practical multi-agent application inspired by Singapore's **AI Manufacturing Centre of Excellence ([AIMfg](https://www.aimfg.sg/))** focus on *Predictive Shopfloor* and *Quality Assurance*.

---

## What You Will Build

A 3-agent **ADK 2.0 Graph Workflow** application deployed to **Gemini Enterprise Agent Platform**:

1. **Shopfloor Triage & Router (`shopfloor_router`)** — Classifies an engineer's question and uses **ADK 2.0 Graph Workflows** (conditional edges + fan-out/fan-in) to route to the right specialist(s).
2. **Telemetry Analyst Agent (`telemetry_bq_agent`)** — Queries live shopfloor machine telemetry and maintenance logs in **BigQuery** via Google Cloud's **Managed Remote BigQuery MCP Server** (`https://bigquery.googleapis.com/mcp`).
3. **SOP Knowledge Agent (`sop_rag_agent`)** — Retrieves standard operating procedures (SOPs), Lockout-Tagout (LOTO) safety rules, and defect escalation policies from **Agent Platform's Vertex AI RAG Engine**.

You will then test locally, run automated evaluations via **`agents-cli`**, deploy to **Agent Platform Runtime**, and lock down the deployment with **Agent Identity**, **Agent Gateway**, and **Model Armor**.

---

## Workshop Agenda (~110 Minutes)

| Module | Topic | Duration | Guide |
| :--- | :--- | :---: | :--- |
| **Module 1** | GCP Setup, APIs, Antigravity IDE, `agents-cli`, ADK 2.0 & Sample Data | 20 min | [module-1-setup.md](./modules/module-1-setup.md) |
| **Module 2** | Solution Walkthrough & ADK 2.0 Architecture Deep-Dive | 15 min | [module-2-solution-walkthrough.md](./modules/module-2-solution-walkthrough.md) |
| **Module 3** | Build 3-Agent ADK 2.0 Workflow (BQ MCP + RAG), Local Test, Evals & Deploy | 45 min | [module-3-build-eval-deploy.md](./modules/module-3-build-eval-deploy.md) |
| **Module 4** | Enterprise Governance: Agent Identity, Agent Gateway & Model Armor | 30 min | [module-4-identity-gateway-model-armor.md](./modules/module-4-identity-gateway-model-armor.md) |

---

## Repository Layout

```text
aimfg-multi-agent-workshop/
├── README.md                          # You are here
├── .env.example                       # Environment variables template
├── pyproject.toml                     # Python 3.11+ dependencies (ADK 2.0, Vertex AI)
├── solution/
│   └── SOLUTION_DOCUMENT.md           # Customer-facing Solution Architecture Document
├── modules/
│   ├── module-1-setup.md              # Step-by-step Module 1 guide
│   ├── module-2-solution-walkthrough.md
│   ├── module-3-build-eval-deploy.md
│   └── module-4-identity-gateway-model-armor.md
├── data/
│   ├── bigquery/                      # Sample CNC/Assembly telemetry & maintenance logs
│   └── rag_docs/                      # Sample manufacturing SOPs (Vibration, LOTO, Quality)
├── scripts/
│   ├── verify_env.sh                  # Pre-flight GCP & CLI verification
│   ├── enable_apis.sh                 # One-command API enablement
│   ├── setup_bigquery.sh              # Creates dataset & loads sample CSVs
│   ├── setup_rag.py                   # Uploads SOPs to GCS & creates Vertex AI RAG Corpus
│   └── deploy_agent_platform.py       # Deploys ADK 2.0 app to Agent Runtime with Agent Identity
├── starter/                           # Pre-scaffolded starter code with TODOs (Module 3)
│   └── shopfloor_copilot/
├── solution_code/                     # Complete working reference implementation
│   └── shopfloor_copilot/
└── tests/
    └── eval/                          # Evaluation config & manufacturing test dataset
```

---

## Quick Start for Participants

- **Single Guided Beginner Handbook (Recommended):** Start with **[WORKSHOP_GUIDE.md](./WORKSHOP_GUIDE.md)** — a single, step-by-step document designed for beginners on Google Cloud, BigQuery, `agents-cli`, ADK 2.0, and Agent Platform.
- **Modular Guides:** Prefer module-by-module files? Start with **[Module 1: Environment & Cloud Setup](./modules/module-1-setup.md)**.

If you fall behind during Part 3 / Module 3, you can always copy the complete reference implementation from `solution_code/shopfloor_copilot/` into `starter/shopfloor_copilot/`.
