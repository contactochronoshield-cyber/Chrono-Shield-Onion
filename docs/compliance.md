# Mapeo de Chrono Shield Onion a estándares de seguridad industrial

Este documento traduce lo que el proyecto implementa hoy (ver estado real en el README) a los
marcos de referencia que suele exigir un área de seguridad OT/industrial. No declara
certificación: es un mapeo de ingeniería para acelerar una evaluación técnica.

## IEC 62443 (seguridad en sistemas de automatización y control industrial)

| Requisito de la norma | Qué hace Chrono Shield Onion | Estado |
|---|---|---|
| FR 1 — Identificación y autenticación de usuarios | Login con `scrypt` + JWT en el dashboard administrativo (puerto 5000) | ✅ implementado y probado |
| FR 1 — Identificación y autenticación de dispositivos | mTLS estricto (`CERT_REQUIRED`) con CA propia en el canal mesh (puerto 5443); cada peer tiene certificado único | ✅ implementado y probado |
| FR 3 — Integridad del sistema | Verificación de integridad por checksum SHA-256 contra baseline, en configuración y binarios en ejecución | ✅ implementado y probado |
| FR 3 — Detección de manipulación | Detección de anomalías: CPU sostenido, pérdida de peer, cambios de configuración no autorizados | ✅ implementado y probado |
| FR 6 — Monitoreo y respuesta oportuna a eventos | Correlación entre nodos (`COORDINATED_PATTERN`) cuando varios nodos reportan la misma anomalía en una ventana corta | ✅ implementado y probado |
| FR 7 — Disponibilidad de recursos | `supervisor.py` reinicia dashboard y canal mesh automáticamente ante caída | ✅ implementado y probado |
| Zonas y conductos (segmentación) | Doble canal con niveles de autenticación distintos (dashboard vs. mesh) | ✅ implementado |
| Gestión del ciclo de vida de credenciales | Rotación de CA vía `rotate_ca.sh`; enrolamiento con tokens efímeros de un solo uso (`security/enroll.py`) | 🔧 disponible, invocación manual |
| Separación de la autoridad de firma del nodo operativo | `enroll_server.py` firma CSR con tokens de un solo uso; el nodo operativo (mesh/dashboard) nunca toca `ca.key`. Ver [ca-separation.md](ca-separation.md) | 🔧 arquitectura disponible, requiere desplegar en host separado |
| Attestation de hardware (TPM / Secure Boot) | No disponible en el hardware actual | ⚠️ fuera de alcance declarado |

## NIST SP 800-82 (Guide to Industrial Control Systems Security)

| Área de la guía | Qué hace Chrono Shield Onion | Estado |
|---|---|---|
| Autenticación de red y segmentación | mTLS con CA propia para el canal mesh; dashboard separado por JWT | ✅ implementado |
| Monitoreo continuo de integridad | Warrant canary: firma RSA-2048/SHA-256 cada 60 s, verificable externamente (`openssl dgst -verify`) | ✅ implementado y probado |
| Detección de anomalías de comportamiento | CPU anómalo, pérdida de conectividad, manipulación de configuración | ✅ implementado y probado |
| Observabilidad / métricas | Endpoint `/metrics` en formato Prometheus (`chrono_cpu_percent`, `chrono_memory_percent`, `chrono_disk_percent`, `chrono_active_connections`) | ✅ implementado |
| Integración con sistemas de monitoreo (Grafana/SIEM) | Dashboard importable en `grafana/grafana-dashboard.json` | ✅ implementado |
| Captura de metadatos de red a nivel de kernel (eBPF) | — | 🚧 fase 2, no implementado aún |
| Resiliencia operativa | Supervisor con recuperación automática (<15 s verificado) | ✅ implementado y probado |
| Gestión de vulnerabilidades | Canal de reporte definido en SECURITY.md | ✅ implementado |

## Qué significa esto para una evaluación técnica

- Las filas marcadas ✅ están cubiertas por pruebas automatizadas en CI (ver pipeline de GitHub Actions).
- Las filas 🔧 y 🚧 son brechas reales y conocidas, no ocultas: aparecen también en el README y en SECURITY.md.
- Este documento no sustituye una auditoría de un tercero. Es un punto de partida para que un equipo de
  seguridad OT priorice qué validar primero.

*Última actualización: diciembre de 2026.*
