"""Cuarentena de nodos del mesh.

Guarda, en un sqlite local, qué node_id están en cuarentena y por qué.
mesh_server.py debe consultar is_quarantined(node_id) en cada heartbeat o
petición entrante y rechazarla si el nodo está en cuarentena.

Esto es un control a nivel de aplicación, verificado en cada petición al
mesh — no una CRL a nivel de TLS. Es intencional: así queda implementado
y probado con lo que el proyecto ya tiene (sqlite, patrón igual al de
security/enroll.py), sin depender de una reestructuración de la CA.
"""
import os
import sqlite3
import time
from contextlib import closing

DB = os.environ.get("CHRONO_QUARANTINE_DB", "data/quarantine.db")


def _db(path=None):
    path = path or DB
    os.makedirs(os.path.dirname(path) or ".", mode=0o700, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute(
        "CREATE TABLE IF NOT EXISTS quarantine ("
        "node_id TEXT PRIMARY KEY, reason TEXT NOT NULL, "
        "since REAL NOT NULL, auto INTEGER NOT NULL DEFAULT 0)"
    )
    os.chmod(path, 0o600)
    return con


def quarantine(node_id, reason, auto=False, db=None):
    """Pone un nodo en cuarentena. Idempotente: si ya estaba, actualiza el motivo."""
    with closing(_db(db)) as con, con:
        con.execute(
            "INSERT INTO quarantine(node_id, reason, since, auto) VALUES (?,?,?,?) "
            "ON CONFLICT(node_id) DO UPDATE SET reason=excluded.reason, auto=excluded.auto",
            (node_id, reason, time.time(), int(auto)),
        )


def release(node_id, db=None):
    """Saca a un nodo de cuarentena. Devuelve True si estaba en cuarentena."""
    with closing(_db(db)) as con, con:
        cur = con.execute("DELETE FROM quarantine WHERE node_id=?", (node_id,))
        return cur.rowcount == 1


def is_quarantined(node_id, db=None):
    with closing(_db(db)) as con:
        row = con.execute(
            "SELECT 1 FROM quarantine WHERE node_id=?", (node_id,)
        ).fetchone()
        return row is not None


def list_quarantined(db=None):
    with closing(_db(db)) as con:
        rows = con.execute(
            "SELECT node_id, reason, since, auto FROM quarantine ORDER BY since DESC"
        ).fetchall()
    return [
        {"node_id": r[0], "reason": r[1], "since": r[2], "auto": bool(r[3])}
        for r in rows
    ]
