# AzileHub Industrial AI — development reference deployment
Synthetic data only. Not production validated; no PLC/SCADA connections or control. Linux Docker Compose with GPU support optional. Use a trusted isolated lab network. Suggested starting resources: 16 CPU, 64 GB RAM, 200 GB disk, 16 GB GPU VRAM (actual needs vary). Docker Compose 2.30+ for gpus syntax.

## Start
1. Add `industrial.local` mapped to the server IP in the browser machine hosts file. The portal container uses Docker host-gateway; ensure that gateway reaches Keycloak. On a remote host check firewall and routing. HTTP is for lab use only.
2. `python3 scripts/setup.py` generates local secrets once. Never commit generated config or .env.
3. `docker compose config -q` then `docker compose up -d --build --scale trainer=0`.
4. `docker compose run --rm trainer` trains five demo models and populates PostgreSQL. Re-running replaces the demo table and moves demo aliases.
5. Open http://industrial.local:8080, sign in to Keycloak admin console with admin and password in .env. In azilehub realm create a user, set a password, assign operator or engineer realm role. Open http://industrial.local:8501.
6. Optional GPU: install NVIDIA driver and Container Toolkit; verify GPU visibility with nvidia-smi. `docker compose --profile gpu up -d vllm litellm dcgm-exporter`. Model download requires internet and disk space. GPU image tags and compatibility must be checked on target host.
7. Grafana and MLflow bind to server loopback; use SSH tunnels for ports 3000 and 5000. Change Grafana initial admin password. Prometheus GPU targets will be down without GPU profile.

## Validate
`docker compose ps`; `docker compose logs --tail=100 trainer api alloy`; `docker compose exec api python -c "import requests; print(requests.get('http://localhost:8000/health').json())"`. Test prediction with the script below. Verify Grafana data sources and inspect metrics/logs/traces in Explore. MCP endpoints are internal at http://documentation-mcp:8000/mcp and http://industrial-mcp:8000/mcp; use an MCP client inside the network.

## Scope and limitations
Five model training workflows, model aliases, synthetic data, prediction API, Streamlit OIDC role checks, two read-only MCP servers, optional GPU gateway and telemetry configuration. Portal assistant currently uses aggregate context directly, not MCP tool calling. No continuous ingestion, public dataset loader, prebuilt Grafana dashboards, alert rules, model promotion approval, production SSO for Grafana/MLflow, API-level RBAC, TLS, or automated remediation. Asset anomaly output is -1/+1, not a calibrated health score. Synthetic RUL is illustrative, not validated. MLflow and API are internal trusted services; isolate them from untrusted containers. Docker socket and privileged cAdvisor have host-level security implications. Keycloak dev mode uses local persistent storage. Jaeger storage is ephemeral. Pin and scan images before deployment. No live container or GPU testing was performed.
