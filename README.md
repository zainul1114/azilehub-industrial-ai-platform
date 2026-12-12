# AzileHub Industrial AI Platform

**Industrial MLOps · LLMOps · AIOps**

A self-hosted reference platform for industrial analytics, machine learning lifecycle management, AI-assisted operations and infrastructure observability. The project uses simulated industrial data and a single GPU-enabled Linux server with Docker Compose.

> Status: development reference implementation. Deployment and GPU integration have not been runtime validated. Synthetic predictions are illustrative and must not be used to control real equipment or make safety-critical maintenance decisions.

## Overall architecture

![AzileHub Industrial AI Platform architecture](docs/images/architecture.png)

The diagram represents the logical platform layers, not a sequential request path. Data ingestion writes to PostgreSQL; Python services train and serve models, while MLflow tracks experiments and model versions. Keycloak protects user access. Alloy and the observability backends collect telemetry across services independently of the inference path.

## Industrial use cases

| Use case | Approach | Outputs |
| --- | --- | --- |
| Plant efficiency | KPI calculations, Random Forest, XGBoost | OEE, energy consumption, throughput, energy per unit |
| Asset health | Isolation Forest, Random Forest | Anomaly detection and fault classification; health scoring planned |
| Predictive maintenance | XGBoost regression | Illustrative remaining useful life (RUL) |
| AIOps | Metrics, logs and distributed traces | Platform availability, resource usage and service performance |

OEE = Availability × Performance × Quality. Industrial KPIs describe the simulated plant; AIOps telemetry describes the software and infrastructure running the platform.

## Technology stack

| Layer | Components |
| --- | --- |
| Infrastructure | Linux, Docker Compose, NVIDIA Container Toolkit |
| Data | Python, NumPy, Pandas, PostgreSQL |
| MLOps | Scikit-learn, XGBoost, MLflow, FastAPI |
| Security | Keycloak, OIDC, RBAC |
| LLMOps | LiteLLM, vLLM, FastMCP |
| Observability | Grafana Alloy, Prometheus, Loki, Jaeger, Grafana, Node Exporter, cAdvisor, DCGM Exporter |
| Portal | Streamlit |

## Phase-wise implementation roadmap

Each phase has an acceptance gate. The initial code is a reference scaffold; no phase is marked runtime-complete yet.

| Phase | Focus | Initial status |
| --- | --- | --- |
| 1 | Infrastructure foundation | Scaffold included |
| 2 | Industrial data engineering | Batch simulation included |
| 3 | Industrial MLOps | Training and serving included |
| 4 | Security and access management | Portal OIDC/RBAC scaffold |
| 5 | LLMOps and MCP | Independent services included |
| 6 | AIOps observability | Telemetry configuration included |
| 7 | Industrial operations portal | Portal scaffold included |
| 8 | Production readiness | Planned |

### Phase 1 — Infrastructure foundation

Prepare the Linux host, Docker Engine, Compose, NVIDIA drivers and Container Toolkit. Establish container networking, PostgreSQL persistence, service configuration and generated secrets. Keep backend ports private.

**Deliverables:** Compose configuration, environment template, setup script and persistent volumes.

**Acceptance:** Compose validates, PostgreSQL is healthy, persistence survives a restart and GPU visibility is verified where applicable.

### Phase 2 — Industrial data engineering

Generate reproducible synthetic sensor, production and energy records. Calculate availability, performance, quality, OEE and energy per unit. Define schema and data quality checks. Extend the batch generator with continuous ingestion and optional public dataset loaders later.

**Deliverables:** Synthetic dataset, PostgreSQL tables and ingestion workflow.

**Acceptance:** Records are reproducible, timestamps and units are consistent, missing values and invalid ranges are handled, and KPI calculations pass tests.

### Phase 3 — Industrial MLOps

Train five demo models for OEE, energy, anomalies, faults and RUL. Track parameters, metrics and artifacts in MLflow; register models and serve predictions through FastAPI. Add leakage-aware validation, model promotion gates and reproducible dataset versions.

**Deliverables:** Training pipeline, model registry, inference API and prediction records.

**Acceptance:** All five models are registered, inference smoke tests pass, and evaluation metrics and limitations are documented.

### Phase 4 — Security and access management

Integrate Keycloak with Streamlit using OIDC. Validate operator, engineer and administrator roles. Extend authorization to backend APIs and administrative services; implement department access, TLS and secret rotation.

**Deliverables:** Realm and client templates, portal login and role policy.

**Acceptance:** Allowed users can sign in, forbidden actions are rejected server-side, and production endpoints use trusted TLS before external exposure.

### Phase 5 — LLMOps and private MCP

Serve a local instruction model with vLLM and expose a unified model alias through LiteLLM. Deploy Documentation MCP and Industrial Knowledge MCP as private read-only services. Add authenticated tool calling and bounded retrieval so the assistant can explain simulated KPIs and documentation without controlling equipment.

**Deliverables:** GPU inference profile, gateway configuration, two MCP servers and assistant integration.

**Acceptance:** Chat requests succeed, both MCP tools can be invoked through an authorized client, and assistant answers identify their data sources. Automatic MCP tool calling is currently planned.

### Phase 6 — AIOps observability

Collect host, container, GPU and application metrics with Prometheus and exporters. Collect logs with Alloy and Loki and export traces to Jaeger. Provision Grafana data sources, then implement dashboards and alert rules for service availability, latency, errors and resource utilization.

**Deliverables:** Telemetry configuration, dashboards, alert rules and troubleshooting runbooks.

**Acceptance:** Metrics, logs and traces are visible; a controlled test request is traceable and a test alert is delivered. Custom dashboards and alerts are planned.

### Phase 7 — Industrial operations portal

Build a unified Streamlit experience for plant efficiency, asset health, predictive maintenance, model management and the industrial assistant. Present industrial dashboards separately from infrastructure dashboards. Label synthetic values and model uncertainty clearly.

**Deliverables:** Role-aware portal, industrial visualizations and Grafana dashboards.

**Acceptance:** Each use case displays consistent database-backed results and role restrictions are verified.

### Phase 8 — Production readiness

Introduce CI checks, pinned images, vulnerability scanning, backup and restore tests, model drift monitoring, audit logging and operational runbooks. Validate resource limits, recovery and access controls. Any future automation should remain advisory or require human approval; no direct equipment control is in scope.

**Deliverables:** CI pipeline, security baseline, recovery procedures and release checklist.

**Acceptance:** Integration tests pass, restore is demonstrated and known risks are documented before release.

## Repository structure

```text
azilehub-industrial-ai-platform/
├── README.md
├── compose.yaml
├── .env.example
├── .gitignore
├── app/                  # Training, API, portal and MCP
├── config/               # Service configuration and secret templates
├── scripts/              # Setup and smoke tests
└── docs/
    ├── deployment.md
    └── images/
        └── architecture.png
```

## Getting started

Suggested lab resources: 16 CPU cores, 64 GB RAM, 200 GB disk and 16 GB GPU VRAM (actual requirements depend on the model). Docker Compose 2.30+ is required for the GPU syntax. GPU inference is optional for the initial ML workflow.

```bash
python3 scripts/setup.py
docker compose config -q
docker compose up -d --build --scale trainer=0
docker compose run --rm trainer
bash scripts/smoke.sh
```

Read [deployment instructions and limitations](docs/deployment.md) before running the stack. Configure the `industrial.local` hostname as described there. Use an isolated lab network; HTTP and Keycloak development mode are not production security configurations.

Optional GPU services:

```bash
docker compose --profile gpu up -d vllm litellm dcgm-exporter
```

## Security and contribution

Never commit `.env`, generated realm/client secrets, real plant data, tokens or model caches. Review staged files before publishing. Keep changes phase-scoped and include validation evidence. License selection is pending; Apache-2.0 is proposed, subject to maintainer approval and third-party dependency terms.
