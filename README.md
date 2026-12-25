# Chrono Shield Onion

![Chrono Shield Onion: mesh mTLS y detección de anomalías](docs/img/banner-onion.png)

![Estrellas](https://img.shields.io/github/stars/contactochronoshield-cyber/Chrono-Shield-Onion) ![Licencia](https://img.shields.io/badge/license-Apache_2.0-blue)

Si el proyecto te sirve, apóyalo con una ⭐.

[


](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/actions)

> Nodo perimetral con mesh mTLS estricto, detección distribuida de anomalías y un *warrant canary* criptográfico que cualquiera puede verificar por su cuenta.

*English: a perimeter node for critical infrastructure with a strict-mTLS mesh, distributed anomaly detection and a cryptographic warrant canary that anyone can verify independently.*

Parte de [Chrono Shield Networks](https://chronoshieldnetworks.com). Desarrollo activo: cada componente declara su estado real (✅ probado · 🔧 listo pero requiere hardware · 🚧 fase 2 · ⚠️ limitación declarada).

## Qué hace

- **Canal mesh nodo a nodo** con mTLS estricto y CA propia; los peers nuevos se registran solos.
- **Detección de anomalías**: CPU sostenido, pérdida de un peer y manipulación de configuración (SHA-256 contra baseline).
- **Correlación entre nodos**: si varios nodos reportan lo mismo en una ventana corta, se marca `COORDINATED_PATTERN`.
- **Warrant canary**: firma RSA-2048/SHA-256 cada 60 segundos, con firma verificable por terceros.
- **Métricas Prometheus** en `/metrics`.
- **Vigilancia de archivos con alertas**: `vigilante.py` monitorea archivos críticos (ej. configuración del router) por hash SHA-256, registra cada cambio en un log de auditoría append-only y opcionalmente notifica por webhook.
- **Acceso HTTPS con registro**: Caddy expone el dashboard en `https://localhost:8443` (certificado autofirmado para uso local) con log de accesos a archivo; el puerto se ata a 127.0.0.1, no se expone a internet por defecto.
- **Cifrado de archivos en reposo** (`cifrar.py`): utilidad de línea de comandos, AES-256-GCM, clave de 256 bits. Independiente del mesh y de la capa Tor.

## Servicios adicionales (docker-compose.override.yml)

- `vigilante`: contenedor aparte que corre `vigilante.py` sobre los archivos listados en `CHRONO_ARCHIVOS` (por defecto `/vigilados/router.conf`), con `CHRONO_WEBHOOK` opcional para alertas.
- `https`: Caddy como proxy inverso con TLS hacia el dashboard, log de accesos en `/data/accesos.log`.

Estado: 🔧 implementado y con pruebas unitarias (`tests/test_vigilante.py`, `tests/test_cifrar.py`); no desplegado aún en un entorno de producción real.

## Qué se ve en esta imagen

<img src="docs/img/rack-onion.jpg" alt="Panel de Chrono Shield Onion en un rack" width="420">

Imagen ilustrativa del panel en un rack. La tabla lista los nodos de la red, con el rol y la capa de protección de cada uno.

## Dos canales, dos niveles de autenticación

| Canal | Puerto | Autenticación |
|---|---|---|
| Dashboard administrativo | 5000 | Login con scrypt + JWT, rate limiting |
| Mesh nodo a nodo | 5443 | mTLS estricto (`CERT_REQUIRED`), CA propia |

## Endpoints

| Ruta | Para qué |
|---|---|
| `/metrics` | Métricas en formato Prometheus |
| `/mesh/heartbeat` | Los peers reportan su estado |
| `/mesh/anomalies` | Consulta de anomalías detectadas |
| `/mesh/canary` | Declaración firmada + clave pública |

## Contención automática

Cuando `correlation_watcher()` detecta un patrón coordinado (`COORDINATED_PATTERN`:
el mismo tipo de anomalía reportado por varios nodos en una ventana corta), los nodos
involucrados se ponen en cuarentena automáticamente: sus próximos heartbeats se
rechazan con `NODE_QUARANTINED` hasta que un administrador los libere.

Control manual (requiere JWT con permiso `node:control`):
- `GET /api/v1/quarantine` — lista nodos en cuarentena
- `POST /api/v1/quarantine/<node_id>` — pone un nodo en cuarentena a mano
- `DELETE /api/v1/quarantine/<node_id>` — libera un nodo

Estado: 🔧 implementado y probado (`tests/test_revocation.py`); pendiente de
probarse en un despliegue real con tráfico de ataque simulado (ver `demo/`).

## Demo descargable

Paquete en [`demo/`](demo/) para que un tercero pruebe mesh + detección + cuarentena
en una VM aislada, sin tocar infraestructura real. Ver [`demo/README.md`](demo/README.md).

## Grafana

Dashboard importable en [`grafana/grafana-dashboard.json`](grafana/grafana-dashboard.json), con
las métricas reales que expone `/metrics` (CPU, memoria, disco, conexiones activas).

## Separar la CA del nodo operativo

El nodo operativo (mesh + dashboard) nunca necesita la llave privada de la CA. Guía completa
en [`docs/ca-separation.md`](docs/ca-separation.md).

## Capa Tor (opcional)

Tor es una capa aparte: el resto del sistema no depende de ella.

🔧 **Implementado, pendiente de verificación end-to-end.** Publica el canal de enrolamiento/canary como onion service v3. Probado con mocks de `stem`, no todavía contra un proceso Tor real. Guía completa en [docs/tor-layer.md](docs/tor-layer.md).

## Inicio rápido

```bash
git clone https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion.git
cd Chrono-Shield-Onion
pip install -r requirements.txt
python -m pytest
```

El repositorio incluye deploy_node.sh y docker-compose.yml para desplegar un nodo.

## Seguridad

Para reportar vulnerabilidades, ver SECURITY.md. Las limitaciones conocidas están declaradas abajo, en la sección de estado.
## Especificaciones Técnicas y Estado de Implementación

> Chrono Shield Onion es un nodo perimetral de infraestructura crítica en desarrollo activo. Cada componente indica su estado real de implementación, validado por pruebas automatizadas (CI) y pruebas manuales de integración end-to-end.

### 1.1 Recolección Real y Capa de Datos
✅ **Implementado y probado** — Endpoint `/metrics` en formato Prometheus (CPU, memoria, disco, conexiones activas) vía `psutil`. Cubierto por test automatizado en CI.

🚧 **Fase 2 — Diseño en curso** — Captura de metadatos de red a nivel de kernel vía eBPF. Requiere Linux con soporte BPF completo; planeado para nodos Beelink N100.

### 1.2 Inmutabilidad del Sistema Operativo
🔧 **Código implementado, listo para activación en Linux completo** — Módulo `btrfs_manager.py` con snapshots atómicos de solo lectura y remontaje read-only. Requiere host con filesystem btrfs y root (Beelink N100). No aplica a nodos móviles Termux.

### 1.3 Escalabilidad (Prometheus + Grafana)
✅ **Implementado y probado** — Endpoint `/metrics` listo para scraping por agentes Prometheus.

🚧 **Fase 2** — Integración de dashboards Grafana.

### 1.4 Seguridad Crítica: Autenticación, mTLS y Canal Mesh
✅ **Implementado y probado en producción local** — Autenticación por login (usuario + contraseña con hash `scrypt`), emisión de JWT firmado, rate limiting anti fuerza-bruta, y verificación de integridad de código (SHA-256). Suite de tests automatizados corriendo en CI en cada push a `main`.

✅ **Implementado y probado** — **Arquitectura de doble canal**: el dashboard administrativo (puerto 5000) opera sobre autenticación JWT; el canal mesh nodo-a-nodo (puerto 5443) exige mTLS estricto (`CERT_REQUIRED`) a nivel de socket con CA propia generada vía OpenSSL, incluyendo extensiones `keyUsage` y `subjectAltName` correctas para validación estricta de clientes TLS modernos.

✅ **Implementado y probado** — **Auto-registro de nodos peer**: `mesh_client.py` permite que cualquier router nuevo se una a la red generando su propio certificado firmado por la CA local y comenzando a enviar heartbeat automáticamente, sin configuración manual del nodo principal.

⚠️ **Corrección de alcance** — La verificación de integridad de código (checksum SHA-256 del binario en ejecución) se documenta como tal, no como "Hardware Attestation". Attestation de hardware respaldada por TPM/Secure Boot está fuera del alcance actual del hardware disponible.

🔧 **Limitación conocida** — La clave privada de la CA (`ca.key`) reside en el mismo nodo que firma certificados de peers. Para un despliegue multi-sede real, se requiere separar la autoridad de firma del nodo operativo (Fase 3).

### 1.5 Distribución en Red Mesh y Detección de Anomalías
✅ **Implementado y probado end-to-end** — Canal mesh con persistencia SQLite (sobrevive a reinicios del proceso, verificado). Cada nodo peer se autentica por certificado propio y reporta estado vía `/mesh/heartbeat`.

✅ **Implementado y probado** — **Detección distribuida de anomalías**: el nodo principal analiza cada heartbeat en tiempo real y detecta automáticamente (a) CPU anómalo sostenido por encima de umbral configurable, (b) pérdida de conectividad de un peer, y (c) manipulación no autorizada de archivos de configuración (comparación de checksums SHA-256 contra baseline). Los eventos quedan persistidos y consultables vía `/mesh/anomalies`.

✅ **Implementado y probado** — **Correlación de anomalías entre nodos**: si dos o más nodos distintos reportan el mismo tipo de anomalía dentro de una ventana de tiempo corta, el sistema lo marca como `COORDINATED_PATTERN` — señal de ataque coordinado contra la red, distinto de una falla aislada en un solo nodo.

### 1.6 Warrant Canary Criptográfico
✅ **Implementado y probado** — El nodo firma digitalmente (RSA-2048 / SHA-256) una declaración de integridad cada 60 segundos, incluyendo los checksums actuales de su configuración crítica. La firma se publica en `/mesh/canary` junto con la clave pública del nodo, permitiendo a cualquier tercero verificar la firma de forma independiente y detectar cambios en los checksums publicados. Verificado end-to-end: firma generada, publicada, y validada criptográficamente de forma externa (`openssl dgst -verify`).

⚠️ **Alcance declarado** — Esta es una señal técnica de integridad continua, no un instrumento legal. No sustituye avisos legales sobre órdenes judiciales; permite detectar cambios en lo vigilado, pero no protege si alguien controla el nodo y su llave de firma.

### 1.7 Resiliencia Operativa
✅ **Implementado y probado** — `supervisor.py`: proceso supervisor en Python que monitorea el dashboard y el canal mesh, reiniciándolos automáticamente si mueren. Verificado matando procesos a la fuerza (`kill -9`) y confirmando recuperación automática en menos de 15 segundos.

🔧 **Herramienta disponible, no automatizada** — `rotate_ca.sh`: script de rotación de CA (archiva certificados antiguos, genera nueva autoridad). Invocación manual o programable vía cron; los peers deben re-registrarse tras rotar.

### 1.8 Integración Continua (CI/CD)
✅ **Implementado y probado** — Pipeline de GitHub Actions con suite de tests automatizados (login, telemetría autenticada/no autenticada, métricas) y build de imagen Docker condicionado al éxito de los tests. Cache de dependencias pip habilitado.

---
**Leyenda:** ✅ Implementado y probado · 🔧 Código existente, pendiente de despliegue/activación · 🚧 Fase 2/3, en diseño


## Licencia

Apache 2.0. Ver [LICENSE](LICENSE).
