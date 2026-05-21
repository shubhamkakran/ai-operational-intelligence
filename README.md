# AI Operational Intelligence Platform

A **local-first Operational Intelligence Layer** for enterprises — reason over operational history, topology, and temporal memory to predict failures, explain causality, and optimize infrastructure **without cloud AI dependencies**.

> Not a chatbot. Not "ChatGPT for logs." An evidence-driven intelligence layer that thinks like Staff+ SRE, Platform, and Data Engineering leaders.

## Core Capabilities (Roadmap)

| Module | Description |
|--------|-------------|
| **Incident Intelligence** | Root cause hypotheses, blast radius, change correlation |
| **Failure Prediction** | Weak signals before outages (Phase 2) |
| **Change Risk** | PR/config risk scoring (Phase 2) |
| **Infra Cost Intelligence** | Waste detection (Phase 3) |
| **Streaming Autotuning** | Kafka/Flink/Spark recommendations (Phase 3) |
| **Organizational Memory** | Recurring motifs, ownership patterns (Phase 2) |
| **Topology + Lineage** | Neo4j dependency reasoning (MVP) |

## Architecture

```
Clients → API Gateway → [Ingestion | Graph | Vector | Incident | Intelligence Engine]
                              ↓
                         Apache Kafka
                              ↓
                    Neo4j + Qdrant + Local Inference
                              ↓
                    Prometheus + Grafana
```

See [docs/architecture/backend.md](docs/architecture/backend.md) for full backend design, [docs/architecture/local-deployment.md](docs/architecture/local-deployment.md) for deployment, and [docs/ROADMAP.md](docs/ROADMAP.md) for phased delivery.

## Repository Structure

```
ai-operational-intelligence/
├── docs/                    # Architecture, MVP scope, roadmap
├── libs/oi-common/          # Shared config, schemas, Kafka, metrics
├── services/
│   ├── api-gateway/         # Unified API entry
│   ├── ingestion/           # Event ingestion → Kafka
│   ├── graph-service/       # Neo4j topology & blast radius
│   ├── vector-service/      # Qdrant embeddings
│   ├── incident-intelligence/
│   ├── intelligence-engine/ # Agent orchestration
│   └── inference/           # Local LLM gateway
├── deploy/                  # Prometheus & Grafana config
├── schemas/events/          # JSON Schema contracts
├── scripts/                 # Seed & demo utilities
├── docker-compose.yml
└── docker-compose.dev.yml
```

## Quick Start

### Prerequisites

- Docker 24+ and Docker Compose v2
- 16 GB RAM recommended
- (Optional) Ollama on host for LLM narratives

### Run the stack

```bash
cp .env.example .env
make up
# or: docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d --build
```

Wait until services are healthy (~2–3 min on first build).

| Endpoint | URL |
|----------|-----|
| API Gateway | http://localhost:8080 |
| Grafana | http://localhost:3000 (admin / admin) |
| Prometheus | http://localhost:9090 |
| Neo4j Browser | http://localhost:7474 |
| Qdrant | http://localhost:6333 |

### Demo workflow

```bash
make seed    # Load sample topology into Neo4j
make demo    # Analyze a sample incident
make health  # Aggregate service health
```

Or use the gateway directly:

```bash
curl -X POST http://localhost:8080/api/v1/incidents/incidents/analyze \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-api-key" \
  -d '{
    "incident_id": "INC-001",
    "title": "Payment failures",
    "severity": "high",
    "affected_services": ["payment-service", "order-service"],
    "tenant_id": "default"
  }'
```

## API Overview

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/health` | Aggregate health (gateway) |
| POST | `/api/v1/events` | Ingest operational event (via `ingestion` proxy) |
| POST | `/api/v1/topology/nodes` | Upsert graph node (via `graph` proxy) |
| POST | `/api/v1/incidents/analyze` | Full incident intelligence report |

Gateway proxy pattern: `/api/v1/{service}/{downstream-path}` with header `X-API-Key`.

## Technology Stack

| Layer | Technology |
|-------|------------|
| APIs | Python 3.11, FastAPI, Uvicorn |
| Event bus | Apache Kafka (Confluent 7.6) |
| Graph | Neo4j 5.16 |
| Vector | Qdrant 1.7 |
| Metrics | Prometheus |
| Dashboards | Grafana |
| Inference | Ollama-compatible adapter (optional) |

## Configuration

All services use `OI_*` environment variables (see [libs/oi-common/oi_common/config.py](libs/oi-common/oi_common/config.py)).

Key variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `OI_KAFKA_BOOTSTRAP` | `kafka:9092` | Kafka brokers |
| `OI_NEO4J_URI` | `bolt://neo4j:7687` | Graph database |
| `OI_QDRANT_HOST` | `qdrant` | Vector store |
| `OI_API_KEY` | — | Gateway API key |

## Development

```bash
# Install shared lib locally
pip install -e libs/oi-common

# Run a single service
cd services/incident-intelligence && pip install -e . && uvicorn app.main:app --reload --port 8104
```

## Documentation

- [MVP Scope](docs/MVP_SCOPE.md)
- [Backend Architecture](docs/architecture/backend.md)
- [Local Deployment](docs/architecture/local-deployment.md)
- [Agent Design](docs/architecture/agents.md)
- [Data Flow](docs/architecture/data-flow.md)
- [Implementation Roadmap](docs/ROADMAP.md)

## License

Proprietary — enterprise deployment. Adjust license as needed for your organization.
