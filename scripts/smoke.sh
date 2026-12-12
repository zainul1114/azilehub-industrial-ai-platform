#!/usr/bin/env bash
set -euo pipefail
docker compose exec -T api python - <<'PY'
import requests
for name in ['plant-efficiency','energy','asset-health','fault','maintenance']:
 r=requests.post('http://localhost:8000/predict/'+name,json=dict(temperature=60,vibration=2,load=.7,rpm=1350,operating_hours=300),timeout=120); r.raise_for_status(); print(name,r.json())
PY
