# Separar la CA del nodo operativo

El nodo operativo (dashboard + mesh) nunca necesita `ca.key`: solo necesita `ca.crt` para
verificar certificados de peers. La llave privada de la CA solo la usa el listener de
enrolamiento (`enroll_server.py`, puerto 5444) para firmar CSR nuevas. Esto permite separar
físicamente ambas piezas sin cambiar código.

## Arquitectura

```
Host operativo (siempre en línea)        Host de enrolamiento (puede estar offline casi siempre)
┌─────────────────────────────┐          ┌──────────────────────────────┐
│ mesh_server.py  (5443)      │          │ enroll_server.py (5444)      │
│ api.py          (5000)      │          │ security/enroll.py           │
│ certs/ca.crt   (solo público)│          │ certs/ca.crt + ca.key        │
└─────────────────────────────┘          └──────────────────────────────┘
```

## Pasos

1. En el **host de enrolamiento** (puede ser una laptop que enciendes solo para enrolar un
   nodo nuevo, o una VM aparte):
   ```bash
   mkdir -p certs
   # genera o copia aquí ca.crt y ca.key (nunca copies ca.key al host operativo)
   python -m backend.security.enroll new-token --ttl 600 --label "nodo-nuevo-oficina-bogota"
   # entrega ese token al operador del nodo nuevo por un canal aparte (no por el mismo CSR)
   CHRONO_CA_KEY=certs/ca.key python backend/enroll_server.py
   ```

2. En el **host operativo**, copia solo `ca.crt` (nunca `ca.key`) a `certs/`.

3. El nodo nuevo llama a `/enroll` en el host de enrolamiento con su CSR y el token de un
   solo uso; recibe su certificado firmado. El host de enrolamiento puede apagarse de
   inmediato después.

## Qué cambia en el estado declarado

- Antes: "la CA vive en el mismo nodo que firma certificados de peers" (🚧 no resuelto).
- Ahora: la separación es una decisión de despliegue, no una limitación de código. Se marca
  como 🔧 **arquitectura disponible, requiere desplegar `enroll_server.py` en un host
  separado** — no se declara ✅ hasta validar este despliegue en un entorno real con dos
  hosts distintos.

## Qué NO resuelve esto todavía

- `rotate_ca.sh` sigue asumiendo que `ca.key` está en el mismo directorio donde corre; para
  rotar con la CA separada, hay que correrlo en el host de enrolamiento y redistribuir el
  nuevo `ca.crt` a los nodos operativos.
