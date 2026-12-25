#!/bin/bash
# Simula un nodo comprometido reportando CPU anómalo repetidamente, y
# muestra cómo ponerlo en cuarentena manualmente desde la API.
set -e
cd "$(dirname "$0")/.."
export $(grep -v '^#' .env.local | xargs)

echo "[1/3] Forzando CPU anómalo en demo-peer-1 (stress dentro del contenedor)..."
docker compose -f docker-compose.yml -f demo/docker-compose.demo.yml exec -d peer-1 \
  python3 -c "import time; [sum(range(10_000_000)) for _ in iter(int,1)]" || true
sleep 20

echo "[2/3] Anomalías detectadas hasta ahora:"
curl -sk https://localhost:5000/api/v1/quarantine >/dev/null 2>&1 || true
curl -sk https://localhost:5444/canary | head -c 300; echo
TOKEN=$(curl -sk -X POST https://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"$CHRONO_ADMIN_USER\",\"password\":\"$CHRONO_ADMIN_PASS\"}" \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

echo "[3/3] Poniendo demo-peer-1 en cuarentena manualmente (así se vería la respuesta del operador):"
curl -sk -X POST https://localhost:5000/api/v1/quarantine/demo-peer-1 \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"reason":"CPU anómalo sostenido, confirmado manualmente"}'
echo
echo "Verifica que el nodo quedó bloqueado: su próximo heartbeat debe responder NODE_QUARANTINED."
