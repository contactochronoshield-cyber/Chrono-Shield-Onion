# Chrono Shield Onion

### Autonomous Network Security · Secure Mesh Infrastructure · Distributed Threat Intelligence

[![GitHub stars](https://img.shields.io/github/stars/contactochronoshield-cyber/Chrono-Shield-Onion?style=for-the-badge)](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/contactochronoshield-cyber/Chrono-Shield-Onion?style=for-the-badge)](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/network/members)
[![GitHub issues](https://img.shields.io/github/issues/contactochronoshield-cyber/Chrono-Shield-Onion?style=for-the-badge)](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/issues)
[![License](https://img.shields.io/github/license/contactochronoshield-cyber/Chrono-Shield-Onion?style=for-the-badge)](LICENSE)

**A distributed cybersecurity platform for secure mesh networking, intelligent threat detection, cryptographic integrity and automated network containment.**

Chrono Shield Onion is developed by **Chrono Shield Networks** to protect distributed infrastructure through authenticated node communication, behavioral monitoring and coordinated security response.

[Repository](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion) · [Issues](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/issues)

![Chrono Shield Onion: mesh mTLS y detección de anomalías](docs/img/banner-onion.png)

<img src="docs/img/rack-onion.jpg" alt="Panel de Chrono Shield Onion en un rack" width="420">

---

## Secure network infrastructure

Chrono Shield Onion combines secure mesh communication, distributed monitoring and threat containment in one architecture.

The platform provides mechanisms to authenticate network peers, monitor node behavior, correlate anomalies across infrastructure and isolate affected nodes.

## Core capabilities

| Capability | Description |
|---|---|
| Secure mesh networking | Authenticated peer communication using mutual TLS. |
| Peer identity verification | Validates authenticated node identities. |
| Distributed monitoring | Tracks heartbeats and node behavior. |
| Anomaly correlation | Correlates suspicious patterns across multiple nodes. |
| Automated quarantine | Applies containment through the revocation subsystem. |
| Quarantine API | Allows authorized operators to quarantine and release nodes. |
| Configuration integrity | SHA-256 configuration fingerprints. |
| Cryptographic canary | RSA-2048 signatures with SHA-256 verification. |
| Persistent security state | SQLite-backed quarantine records. |
| Audit logging | Append-oriented security event records. |
| Observability | Prometheus metrics and Grafana dashboard assets. |
| File encryption | AES-256-GCM encryption support. |
| Onion integration | Optional Tor onion service support. |

## Secure mesh networking

The mesh architecture uses mutual TLS to establish authenticated communication between participating nodes.

- Peer registration and heartbeat reporting.
- Authenticated peer identity resolution.
- Node-level monitoring.
- Configuration integrity verification.
- Distributed anomaly correlation.
- Security event recording.

## Distributed threat detection

Chrono Shield Onion combines node-level monitoring with cross-node correlation.

- CPU anomaly monitoring.
- Peer behavior observation.
- Heartbeat monitoring.
- Configuration fingerprint verification.
- Coordinated anomaly detection.

## Automated threat containment

The mesh correlation watcher connects anomaly detection to the revocation subsystem.

When a coordinated anomaly pattern triggers containment, affected nodes can be quarantined automatically.

Quarantine records are persisted in SQLite. The heartbeat handler verifies the authenticated peer identity and rejects quarantined nodes with HTTP 403.

Authorized operators can also manage quarantine through the REST API.

### Quarantine API

| Method | Endpoint | Function |
|---|---|---|
| GET | `/api/v1/quarantine` | List quarantined nodes. |
| POST | `/api/v1/quarantine/<node_id>` | Quarantine a node. |
| DELETE | `/api/v1/quarantine/<node_id>` | Release a node. |

Control operations require JWT authorization with the `node:control` permission.

**Quarantine a node**

```bash
curl -X POST "https://YOUR_HOST/api/v1/quarantine/NODE_ID" \
  -H "Authorization: Bearer YOUR_JWT" \
  -H "Content-Type: application/json" \
  -d '{"reason":"Operator initiated containment"}'
```

**List quarantined nodes**

```bash
curl "https://YOUR_HOST/api/v1/quarantine" \
  -H "Authorization: Bearer YOUR_JWT"
```

**Release a node**

```bash
curl -X DELETE "https://YOUR_HOST/api/v1/quarantine/NODE_ID" \
  -H "Authorization: Bearer YOUR_JWT"
```

## Cryptographic security

| Technology | Application |
|---|---|
| mTLS | Authenticated encrypted peer communication. |
| RSA-2048 / SHA-256 | Signed canary verification. |
| SHA-256 | Configuration integrity fingerprints. |
| AES-256-GCM | Authenticated file encryption. |
| JWT | Permission-controlled API operations. |

## Monitoring and observability

- Prometheus-compatible metrics.
- Grafana dashboard assets.
- Node heartbeat visibility.
- Security event logging.
- Quarantine state inspection.
- File integrity monitoring.

## HTTPS and Tor integration

The project includes Caddy configuration for HTTPS reverse proxy deployments and optional Tor onion service integration.

## Architecture

```text
                 CHRONO SHIELD ONION
                          |
             +------------+------------+
             |                         |
        Secure Mesh               Security API
             |                         |
       Mutual TLS                  JWT Control
             |                         |
       +-----+------+            +-----+------+
       |            |            |            |
     Node A       Node B      Quarantine    Audit
       |            |
       +------------+
             |
   Distributed Monitoring
             |
    Anomaly Correlation
             |
   Automated Containment
             |
   Persistent Revocation
```

## Deployment

```bash
git clone https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion.git
cd Chrono-Shield-Onion
docker compose build
docker compose up -d
docker compose ps
```

## Testing

```bash
pytest -q
python -m compileall -q backend
```

## Use cases

- Distributed enterprise networks.
- Private network infrastructure.
- Industrial and operational environments.
- Multi-node computing environments.
- Authenticated infrastructure communication.
- Distributed security monitoring and containment.

## Technology stack

| Area | Technologies |
|---|---|
| Backend | Python |
| API | Flask |
| Secure communication | Mutual TLS |
| Cryptography | RSA, SHA-256, AES-256-GCM |
| Persistence | SQLite |
| Authentication | JWT |
| Metrics | Prometheus |
| Dashboards | Grafana |
| HTTPS proxy | Caddy |
| Onion networking | Tor |
| Deployment | Docker |
| Automation | GitHub Actions |

## Project activity

[Stars](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/stargazers) · [Forks](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/forks) · [Contributors](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/graphs/contributors) · [Commit history](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/commits/main) · [Issues](https://github.com/contactochronoshield-cyber/Chrono-Shield-Onion/issues)

## Contributing

Developers and infrastructure security specialists are welcome to explore the codebase, report issues and contribute improvements.

- Fork the repository.
- Create a feature branch.
- Submit your changes.
- Open a pull request.

## About Chrono Shield Networks

Chrono Shield Onion is part of the cybersecurity and sovereign infrastructure ecosystem developed by Chrono Shield Networks.

Website: https://chronoshieldnetworks.com

GitHub: https://github.com/contactochronoshield-cyber

**Chrono Shield Networks: secure connectivity, distributed intelligence, infrastructure under your control.**
