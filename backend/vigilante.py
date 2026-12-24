import hashlib, json, os, sys, time, urllib.request
from pathlib import Path

DATA = Path(os.getenv("CHRONO_DATA_DIR") or Path(__file__).parent / "data")

def huella(ruta):
    try:
        return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()
    except FileNotFoundError:
        return None
    except OSError:
        return "ILEGIBLE"

def enviar(url, evento):
    try:
        req = urllib.request.Request(url, json.dumps(evento).encode(), {"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5).close()
        return True
    except Exception as e:
        print("Alerta pendiente:", type(e).__name__, file=sys.stderr)
        return False

def revisar(archivos, data=DATA, webhook=None):
    data = Path(data)
    data.mkdir(parents=True, exist_ok=True)
    estado = data / "vigilante.json"
    s = json.loads(estado.read_text()) if estado.exists() else {"h": {}, "pend": []}
    eventos = []
    for a in archivos:
        actual = huella(a)
        if a in s["h"] and s["h"][a] != actual:
            eventos.append({"fecha": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                            "archivo": a, "antes": s["h"][a], "despues": actual})
        s["h"][a] = actual
    with (data / "auditoria.jsonl").open("a") as f:
        for e in eventos:
            f.write(json.dumps(e) + "\n")
    s["pend"] = [e for e in s["pend"] + eventos if not enviar(webhook, e)] if webhook else []
    tmp = estado.with_suffix(".tmp")
    tmp.write_text(json.dumps(s))
    tmp.replace(estado)
    return eventos

if __name__ == "__main__":
    if not sys.argv[1:]:
        sys.exit("Uso: python backend/vigilante.py ARCHIVO...")
    while True:
        for e in revisar(sys.argv[1:], webhook=os.getenv("CHRONO_WEBHOOK")):
            print("CAMBIO:", e["archivo"], e["fecha"], flush=True)
        time.sleep(10)
