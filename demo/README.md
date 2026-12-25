# Demo de Chrono Shield Onion

Paquete pensado para que una empresa lo pruebe en un entorno virtual
privado (una VM propia, aislada), sin tocar ningún nodo real.

## Qué levanta

- El nodo principal (dashboard JWT + mesh mTLS + canary + enrolamiento).
- Dos nodos "peer" simulados que se enrolan solos y mandan heartbeat.

## Requisitos

- Docker y Docker Compose.
- Un archivo `.env.local` en la raíz del repo con al menos:
  ```
  CHRONO_JWT_SECRET=algo-largo-y-aleatorio
  CHRONO_ADMIN_USER=admin
  CHRONO_ADMIN_PASS=una-clave-de-prueba
  CHRONO_ADMIN_PASS_HASH=<hash scrypt de esa clave>
  ```
  (El hash se genera con `python -c "from werkzeug.security import generate_password_hash as g; print(g('una-clave-de-prueba'))"`.)

## Uso

```bash
chmod +x demo/run_demo.sh demo/simulate_attack.sh
demo/run_demo.sh
```

Esto deja todo corriendo en una red Docker aislada. Luego:

```bash
demo/simulate_attack.sh
```

para ver una anomalía detectada y cómo se pone un nodo en cuarentena
manualmente desde la API del dashboard.

## Estado real de este paquete

🔧 Implementado con los archivos reales del proyecto (`Dockerfile`,
`docker-compose.yml`, `mesh_client.py`). **No probado todavía end-to-end
en un Docker real** — pruébalo tú antes de enviarlo a un tercero. Si
`CHRONO_ENROLL_TOKEN`/`CHRONO_CA_SHA256` no calzan con lo que espera
`enroll_client.py`, revisa ese archivo y ajusta `run_demo.sh`.

La cuarentena **automática** al detectar un patrón coordinado entre
varios nodos todavía no está conectada — hoy solo existe la cuarentena
manual (vía API, con JWT de admin). Ver `docs/containment.md`.
