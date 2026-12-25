#!/bin/bash
# Levanta Chrono Shield Onion + 2 nodos peer simulados, todo en una red
# Docker privada aislada. Pensado para que alguien lo pruebe en una VM
# propia sin tocar infraestructura real.
set -e
cd "$(dirname "$0")/.."

[ -f .env.local ] || { echo "Falta .env.local (CHRONO_JWT_SECRET, CHRONO_ADMIN_PASS_HASH, etc.)"; exit 1; }
export $(grep -v '^#' .env.local | xargs)

echo "[1/4] Levantando el nodo principal..."
docker compose up -d chrono-core
echo "Esperando a que el nodo principal esté listo..."
until docker compose exec chrono-core python3 -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" 2>/dev/null; do
  sleep 2
done

echo "[2/4] Generando tokens de enrolamiento de un solo uso..."
PEER1_TOKEN=$(docker compose exec chrono-core python backend/security/enroll.py new-token --ttl 600 --label demo-peer-1 | tail -1)
PEER2_TOKEN=$(docker compose exec chrono-core python backend/security/enroll.py new-token --ttl 600 --label demo-peer-2 | tail -1)

echo "[3/4] Obteniendo el fingerprint de la CA..."
CA_SHA256=$(docker compose exec chrono-core openssl x509 -in backend/certs/ca.crt -noout -fingerprint -sha256 | cut -d= -f2)

export PEER1_TOKEN PEER2_TOKEN CA_SHA256

echo "[4/4] Levantando los nodos peer simulados..."
docker compose -f docker-compose.yml -f demo/docker-compose.demo.yml up -d peer-1 peer-2

echo
echo "Listo. Dashboard: https://localhost:5000  (usuario: \$CHRONO_ADMIN_USER)"
echo "Para ver anomalías:    curl -k https://localhost:5000/mesh/anomalies"
echo "Para ver el canary:    curl -k https://localhost:5444/canary"
echo "Para simular un ataque: demo/simulate_attack.sh"
