from backend.security import revocation as r


def _db(tmp_path):
    return str(tmp_path / "quarantine.db")


def test_not_quarantined_by_default(tmp_path):
    db = _db(tmp_path)
    assert r.is_quarantined("nodo-1", db) is False


def test_quarantine_and_check(tmp_path):
    db = _db(tmp_path)
    r.quarantine("nodo-1", "CPU anómalo sostenido", auto=True, db=db)
    assert r.is_quarantined("nodo-1", db) is True

    rows = r.list_quarantined(db)
    assert len(rows) == 1
    assert rows[0]["node_id"] == "nodo-1"
    assert rows[0]["auto"] is True


def test_quarantine_is_idempotent_and_updates_reason(tmp_path):
    db = _db(tmp_path)
    r.quarantine("nodo-1", "motivo A", auto=True, db=db)
    r.quarantine("nodo-1", "motivo B", auto=False, db=db)
    rows = r.list_quarantined(db)
    assert len(rows) == 1
    assert rows[0]["reason"] == "motivo B"
    assert rows[0]["auto"] is False


def test_release(tmp_path):
    db = _db(tmp_path)
    r.quarantine("nodo-1", "motivo", db=db)
    assert r.release("nodo-1", db=db) is True
    assert r.is_quarantined("nodo-1", db) is False
    assert r.release("nodo-1", db=db) is False
