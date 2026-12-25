from flask import Flask, jsonify, request, send_from_directory
from werkzeug.security import check_password_hash
import time
PROCESS_START_TIME = time.time()
import logging
import os
import sys
import jwt
import psutil
import ssl
from security.crypto import ensure_tls_certificates, verify_code_integrity

logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "module": "%(name)s", "message": "%(message)s"}',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("ChronoShieldCore")

app = Flask(__name__, static_folder="../frontend", static_url_path="")

JWT_SECRET = os.environ.get("CHRONO_JWT_SECRET")
ADMIN_USER = os.environ.get("CHRONO_ADMIN_USER")
ADMIN_PASS_HASH = os.environ.get("CHRONO_ADMIN_PASS_HASH")
SUPPORT_USER = os.environ.get("CHRONO_SUPPORT_USER")
SUPPORT_PASS_HASH = os.environ.get("CHRONO_SUPPORT_PASS_HASH")

for name, val in [("CHRONO_JWT_SECRET", JWT_SECRET), ("CHRONO_ADMIN_USER", ADMIN_USER), ("CHRONO_ADMIN_PASS_HASH", ADMIN_PASS_HASH)]:
    if not val:
        logger.critical(f"{name} no está definida. El nodo no puede arrancar sin credenciales.")
        sys.exit(1)

PROCESS_START_TIME = time.time()
request_history = {}

def check_rate_limit(client_ip, max_requests=30, window_seconds=60):
    now = time.time()
    if client_ip not in request_history:
        request_history[client_ip] = []
    request_history[client_ip] = [t for t in request_history[client_ip] if now - t < window_seconds]
    if len(request_history[client_ip]) >= max_requests:
        return False
    request_history[client_ip].append(now)
    return True

STARTUP_CHECKSUMS = verify_code_integrity([__file__])

@app.route("/")
def serve_dashboard():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "HEALTHY",
        "service": "chrono-shield-core",
        "node_environment": "production",
        "uptime_seconds": int(time.time() - PROCESS_START_TIME),
        "integrity_status": "VERIFIED"
    }), 200

@app.route("/metrics", methods=["GET"])
def prometheus_metrics():
    def safe(fn):
        try:
            return fn()
        except Exception as e:
            logger.warning(f"Métrica no disponible en este host: {e}")
            return None

    mem = safe(psutil.virtual_memory)
    disk = safe(lambda: psutil.disk_usage('/'))
    metrics = [
        ("chrono_cpu_percent", "Real-time CPU utilization percentage",
         safe(lambda: psutil.cpu_percent(interval=None))),
        ("chrono_memory_percent", "Real-time System RAM usage percentage",
         mem.percent if mem else None),
        ("chrono_disk_percent", "Root filesystem usage percentage",
         disk.percent if disk else None),
        ("chrono_active_connections", "Total active inet network sockets",
         safe(lambda: len(psutil.net_connections(kind='inet')))),
    ]
    out = ""
    for name, help_text, value in metrics:
        if value is None:
            continue
        out += f"# HELP {name} {help_text}\n# TYPE {name} gauge\n{name} {value}\n\n"
    return out, 200, {'Content-Type': 'text/plain; charset=utf-8'}

@app.route("/api/v1/auth/login", methods=["POST"])
def login():
    client_ip = request.remote_addr
    if not check_rate_limit(client_ip, max_requests=10, window_seconds=60):
        return jsonify({"error": "RATE_LIMIT_EXCEEDED"}), 429

    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")

    role = None
    if username == ADMIN_USER and check_password_hash(ADMIN_PASS_HASH, password):
        role = "admin"
    elif SUPPORT_USER and SUPPORT_PASS_HASH and username == SUPPORT_USER and check_password_hash(SUPPORT_PASS_HASH, password):
        role = "support"

    if role is None:
        logger.warning(f"Intento de login fallido desde IP: {client_ip} (usuario: {username})")
        return jsonify({"error": "INVALID_CREDENTIALS", "message": "Usuario o contraseña incorrectos."}), 401

    permissions = ["telemetry:read", "node:control"] if role == "admin" else ["telemetry:read"]
    payload = {
        "sub": username,
        "role": role,
        "iat": time.time(),
        "exp": time.time() + 3600,
        "permissions": permissions
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    logger.info(f"Login exitoso para usuario: {username} desde IP: {client_ip}")
    return jsonify({"access_token": token, "token_type": "Bearer", "expires_in": 3600}), 200

@app.route("/api/v1/telemetry", methods=["GET"])
def get_secure_telemetry():
    client_ip = request.remote_addr
    if not check_rate_limit(client_ip, max_requests=20):
        return jsonify({"error": "RATE_LIMIT_EXCEEDED"}), 429

    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "UNAUTHORIZED", "message": "Falta token Bearer JWT."}), 401

    token = auth_header.split(" ")[1]
    try:
        decoded_payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "TOKEN_EXPIRED", "message": "El token JWT ha expirado."}), 401
    except jwt.InvalidTokenError:
        logger.warning(f"Token JWT manipulado o inválido detectado desde IP: {client_ip}")
        return jsonify({"error": "INVALID_TOKEN", "message": "Firma criptográfica inválida."}), 401

    cpu_stats = psutil.cpu_times_percent(interval=None)
    mem_stats = psutil.virtual_memory()
    disk_stats = psutil.disk_usage('/')

    return jsonify({
        "status": "SECURE_TELEMETRY_STREAM",
        "node_identity": "chrono-shield-primary-node",
        "timestamp": time.time(),
        "client_ip": client_ip,
        "token_subject": decoded_payload.get("sub"),
        "metrics": {
            "cpu_user_pct": cpu_stats.user,
            "cpu_system_pct": cpu_stats.system,
            "cpu_idle_pct": cpu_stats.idle,
            "memory_total_mb": round(mem_stats.total / (1024 * 1024), 2),
            "memory_available_mb": round(mem_stats.available / (1024 * 1024), 2),
            "memory_percent": mem_stats.percent,
            "disk_total_gb": round(disk_stats.total / (1024**3), 2),
            "disk_free_gb": round(disk_stats.free / (1024**3), 2),
            "disk_percent": disk_stats.percent,
            "active_sockets": len(psutil.net_connections(kind='inet'))
        },
        "security_audit": {
            "jwt_algorithm": "HS256",
            "rate_limiting_active": True,
            "code_checksums": STARTUP_CHECKSUMS
        }
    }), 200

# y exige el permiso "node:control" (que login() ya le da al rol admin).

from security import revocation  # noqa: E402  (ya existe security/__init__.py)


def _require_control(request):
    """Decodifica el JWT y exige el permiso node:control. Devuelve (payload, None) o (None, response)."""
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None, (jsonify({"error": "UNAUTHORIZED", "message": "Falta token Bearer JWT."}), 401)
    token = auth_header.split(" ")[1]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None, (jsonify({"error": "TOKEN_EXPIRED"}), 401)
    except jwt.InvalidTokenError:
        return None, (jsonify({"error": "INVALID_TOKEN"}), 401)
    if "node:control" not in payload.get("permissions", []):
        return None, (jsonify({"error": "FORBIDDEN", "message": "Requiere permiso node:control."}), 403)
    return payload, None


@app.route("/api/v1/quarantine", methods=["GET"])
def list_quarantine():
    payload, err = _require_control(request)
    if err:
        return err
    return jsonify({"quarantined": revocation.list_quarantined()}), 200


@app.route("/api/v1/quarantine/<node_id>", methods=["POST"])
def put_quarantine(node_id):
    payload, err = _require_control(request)
    if err:
        return err
    data = request.get_json(silent=True) or {}
    reason = data.get("reason", "Cuarentena manual")
    revocation.quarantine(node_id, reason, auto=False)
    logger.warning("Nodo puesto en cuarentena manualmente: %s (%s) por %s",
                   node_id, reason, payload.get("sub"))
    return jsonify({"node_id": node_id, "status": "QUARANTINED"}), 200


@app.route("/api/v1/quarantine/<node_id>", methods=["DELETE"])
def delete_quarantine(node_id):
    payload, err = _require_control(request)
    if err:
        return err
    released = revocation.release(node_id)
    if released:
        logger.warning("Nodo liberado de cuarentena: %s por %s", node_id, payload.get("sub"))
    return jsonify({"node_id": node_id, "status": "RELEASED" if released else "NOT_QUARANTINED"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
