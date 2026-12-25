import os, sys
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MARCA = b"ONION1"

def crear_clave(ruta):
    fd = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(AESGCM.generate_key(bit_length=256))

def cifrar(clave, origen, destino):
    origen, destino = Path(origen).resolve(), Path(destino).resolve()
    if not origen.is_dir() or destino == origen or origen in destino.parents:
        raise ValueError("Carpetas no válidas")
    aes, n = AESGCM(Path(clave).read_bytes()), 0
    for f in origen.rglob("*"):
        if f.is_file() and not f.is_symlink():
            sal = destino / (str(f.relative_to(origen)) + ".chronoenc")
            sal.parent.mkdir(parents=True, exist_ok=True)
            nonce = os.urandom(12)
            sal.write_bytes(MARCA + nonce + aes.encrypt(nonce, f.read_bytes(), MARCA))
            n += 1
    return n

def descifrar(clave, archivo, salida):
    d = Path(archivo).read_bytes()
    if d[:6] != MARCA:
        raise ValueError("No es un archivo de Onion")
    claro = AESGCM(Path(clave).read_bytes()).decrypt(d[6:18], d[18:], MARCA)
    with open(salida, "xb") as f:
        f.write(claro)

if __name__ == "__main__":
    ordenes = {"clave": (crear_clave, 1), "cifrar": (cifrar, 3), "descifrar": (descifrar, 3)}
    fn, k = ordenes.get(sys.argv[1] if len(sys.argv) > 1 else "", (None, 0))
    if not fn or len(sys.argv) != k + 2:
        sys.exit("Uso: clave RUTA | cifrar CLAVE ORIGEN DESTINO | descifrar CLAVE ARCHIVO SALIDA")
    r = fn(*sys.argv[2:])
    print("Listo" if r is None else f"Archivos cifrados: {r}")
