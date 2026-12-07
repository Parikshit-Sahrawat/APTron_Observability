# APTron Observability

**Understand every scheduled workflow, system and service — from one self-hosted operations workspace.**

APTron is an observability platform in active development for operations teams, SREs and service providers. It aims to connect scheduled job execution evidence with infrastructure health, logs, API availability, synthetic checks and real-user experience. Its design prioritizes customer-owned deployment, traceable evidence and clear operator workflows.

> **Development preview — not a production release.** The main branch is a historical development baseline and does not contain every current APTron candidate. Some screens and internal names still use OpsControl. Security remediation, runtime qualification, independent license/NOTICE review and staging acceptance are outstanding. Use isolated synthetic data only; do not expose this build publicly.

[Explore the architecture](#architecture) · [Try the local development demo](#local-development-demo) · [Learn and contribute](#learn-and-contribute) · [Security](SECURITY.md)

## What APTron is being built to do

| Capability | Product direction / maturity |
| --- | --- |
| Scheduled workflows | SOS JobScheduler 1.x / JS7 and log-backed monitoring; real scheduler certification pending |
| Compute and logs | Windows/Linux resource health, process/service visibility and log collection; compatibility qualification ongoing |
| API monitoring | Availability, latency, status and TLS checks; existing historical implementation, current release validation pending |
| Synthetic monitoring and RUM | First-class browser/API checks and privacy-conscious real-user monitoring; staged implementation and acceptance pending |
| Alerts and investigation | Evidence-linked analysis, customer-scoped operational views and audited actions; integrated acceptance pending |
| Collector | Authenticated telemetry, checkpoint/retry and upgrade/rollback; candidate security and durability qualification pending |

APTron is intended to observe and explain outcomes, not silently control customer workloads. Kubernetes/OpenShift and a standalone incidents module are outside the current product scope. Historical ETL records and integrations remain preserved.

## Architecture

The **target** central topology is a single customer Linux host with Docker Compose and three steady-state services. External monitored collectors are separate; migrations run as a one-shot task. The existing local developer demo below has a different topology and is not this qualified release.

```mermaid
flowchart LR
    U[Operator] --> G[HTTPS gateway and frontend]
    G --> A[API and monitoring engine]
    A --> P[(PostgreSQL)]
    C[Collector on monitored resources] -->|Authenticated telemetry| G
    S[Scheduled jobs, hosts and logs] --> C
    A --> M[API, synthetic and RUM processing]
```

| Layer | Technologies |
| --- | --- |
| Frontend | React, Vite, browser automation with Playwright |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Data | PostgreSQL; SQLite in applicable collection/runtime components |
| Collection | OpenTelemetry-compatible collection; native collector migration under qualification |
| Delivery | Docker Compose, GitHub Actions, SBOM and vulnerability scanning |

### Historical visual reference

![Historical OpsControl development dashboard, light theme](docs/images/product/overview-light.png)

This is an actual historical development screenshot, **not the final APTron UI**. The [capture manifest](docs/images/product/capture.json) identifies its source revision, synthetic services and limitations. Current APTron screenshots will replace this reference after verified staging.

## Local development demo

For a trusted, disposable machine: install Git, Docker Engine with Compose and BuildKit, Bash and Python 3. Keep ports 5173, 8000 and 8443 free. Use fictional sources and no customer credentials. These commands are present in the development baseline but were not rerun for this documentation change.

```bash
git clone https://github.com/Parikshit-Sahrawat/APTron_Observability.git
cd APTron_Observability
bash scripts/demo-up.sh
docker compose -f docker-compose.demo.yml ps
```

Open http://127.0.0.1:5173. The development script prints the local endpoints and stores the generated demo-admin password in `.demo-private/admin-password`. Keep that file private. The demo publishes ports on loopback only; do not change this to public access.

```bash
curl -fsS http://127.0.0.1:8000/health
docker compose -f docker-compose.demo.yml down
```

The health endpoint is only a basic readiness check. Stopping without deleting volumes preserves local data. A successful demo is not evidence of production security, genuine scheduler support or final staging acceptance.

## Learn and contribute

Start with the architecture above and the [technology radar](docs/planning/APTRON_TECHNOLOGY_RADAR.md). For contributors, the repository provides these test entry points (run in an appropriately configured development environment):

```bash
make test-unit
make test-security
```

Historical guides below may contain outdated names, scope or revision-specific commands. They are being reconciled; do not use superseded production instructions.

- [Development quickstart (historical)](docs/QUICKSTART.md)
- [Authentication and roles](docs/AUTHENTICATION.md)
- [Collector ingestion gateway](docs/COLLECTOR_INGESTION_GATEWAY.md)
- [Security review checklist](docs/SECURITY_RELEASE_CHECKLIST.md)
- [Historical Pentaho architecture](docs/architecture/ARCH_ETL_001_V16.md)
- [Original historical README, preserved verbatim](docs/archive/README-pentaho-baseline-2026-10.md)

For a contribution, open a focused issue describing the problem, expected behavior, version and reproduction using synthetic data. Submit a small pull request with relevant tests, without changing security thresholds or unrelated files. Do not post tokens, credentials or customer data; see the [security policy](SECURITY.md) for private disclosure.

## Release and licensing

The project is intended for open-source, customer-self-hosted distribution. Final license selection, third-party notices and accountable release review are pending; this README does not grant a license or claim production readiness. Staging and production acceptance are distinct. Current engineering work is tracked in [pull requests](https://github.com/Parikshit-Sahrawat/APTron_Observability/pulls).

*Built for operators who need to understand what happened, why it matters, and what to investigate next.*
