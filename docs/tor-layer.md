# Capa Tor: publicar el canary/enrolamiento como onion service

Esta capa es opcional y aparte del resto del sistema. El mesh mTLS, el dashboard
administrativo, las alertas y el warrant canary funcionan exactamente igual sin ella.

## Qué hace

Publica el listener de enrolamiento (puerto 5444, que ya expone `/canary` y `/ca.crt`
de forma pública y de solo lectura) como un onion service v3 efímero. Esto permite que
cualquiera verifique el warrant canary sin conocer la IP real del nodo.

**No publica** el mesh mTLS (5443) ni el dashboard administrativo (5000): esos canales
siguen privados y fuera de Tor.

## Requisitos

1. Tor instalado y corriendo con el puerto de control habilitado. En el `torrc`:
   ```
   ControlPort 9051
   CookieAuthentication 1
   ```
2. Variables de entorno:
   ```bash
   export CHRONO_TOR_ENABLED=true
   export CHRONO_TOR_HOST=127.0.0.1
   export CHRONO_TOR_CONTROL_PORT=9051
   export CHRONO_TOR_HS_TARGET_PORT=5444   # listener de enrolamiento/canary
   export CHRONO_TOR_HS_VIRTUAL_PORT=443
   ```
3. Instalar dependencias: `pip install -r requirements.txt` (incluye `stem`).

## Uso

```bash
python -m backend.tor.manage_onion
```

Imprime la dirección `.onion` y mantiene el servicio activo hasta `Ctrl+C`.

## Por qué efímero y no persistente

La llave del onion service vive en memoria del proceso de Tor, no en disco. Esto reduce
el riesgo si el nodo se ve comprometido (no hay una llave de dirección `.onion` que robar),
a cambio de que la dirección cambia cada vez que se publica. Para una dirección estable
habría que guardar y reusar la llave (`key_type`/`key_content` en `hidden_service.py`) —
**no implementado todavía**, porque eso exige decidir dónde se guarda esa llave con el
mismo cuidado que hoy se le da a `ca.key`.

## Estado real

🔧 **Código implementado y probado con mocks de `stem`** (ver `tests/tor/test_hidden_service.py`).
**No verificado todavía contra un proceso Tor real end-to-end.** Antes de anunciarlo como
funcional a terceros, pruébalo así:

```bash
# terminal 1
python -m backend.tor.manage_onion

# terminal 2 (con Tor Browser abierto, o torsocks instalado)
curl --socks5-hostname 127.0.0.1:9050 http://<direccion>.onion/canary
```

Si esa llamada devuelve el JSON del canary, el servicio está funcionando de verdad.
