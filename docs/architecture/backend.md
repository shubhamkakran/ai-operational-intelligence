# Backend Architecture

## Design Principles

1. **Event-sourced operational truth** — Kafka is the system of record for signals; services are stateless processors with durable projections (Neo4j, Qdrant).
2. **Causal reasoning over retrieval** — Graph traversal + temporal windows + embeddings; LLM synthesizes structured evidence, not raw log search.
3. **Local-first** — Inference, storage, observability run on-prem; adapters are interfaces, not vendor lock-in.
4. **Modular intelligence** — Domain modules (incident, prediction, change-risk) share orchestration, not monolithic logic.
5. **Enterprise operability** — Metrics, health, idempotent consumers, schema versioning, graceful degradation.

## Logical Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Clients / Integrations                             │
│         (Alertmanager, CI webhooks, K8s operators, custom agents)            │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │ HTTPS
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         API Gateway (FastAPI)                                │
│              auth · routing · rate limits · request correlation              │
└───────┬─────────────┬─────────────┬─────────────┬─────────────┬─────────────┘
        │             │             │             │             │
        ▼             ▼             ▼             ▼             ▼
┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐
│ Ingestion │ │  Graph    │ │  Vector   │ │ Incident  │ │Intelligence│
│  Service  │ │  Service  │ │  Service  │ │Intelligence│ │  Engine   │
└─────┬─────┘ └─────┬─────┘ └─────┬─────┘ └─────┬─────┘ └─────┬─────┘
      │             │             │             │             │
      └─────────────┴──────┬──────┴─────────────┴─────────────┘
                           │
                           ▼
              ┌────────────────────────┐
              │   Apache Kafka         │
              │  (operational.*)       │
              └───────────┬────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        ▼                 ▼                 ▼
   ┌─────────┐      ┌──────────┐     ┌──────────┐
   │ Neo4j   │      │ Qdrant   │     │Inference │
   │ (graph) │      │ (vector) │     │ (local)  │
   └─────────┘      └──────────┘     └──────────┘
```

## Service Responsibilities

| Service | Responsibility | Stores |
|---------|----------------|--------|
| **api-gateway** | External API, aggregates health, proxies to modules | None |
| **ingestion** | Normalize webhooks/batch → Kafka; validate schemas | None |
| **graph-service** | Topology CRUD, blast-radius, lineage queries | Neo4j |
| **vector-service** | Embedding upsert/search, collection management | Qdrant |
| **incident-intelligence** | Incident lifecycle, correlation, reports | Consumes Kafka; calls graph/vector |
| **intelligence-engine** | Multi-step reasoning orchestration, agent loops | None (orchestrator) |
| **inference** | Local LLM gateway (vLLM/Ollama-compatible API) | Model cache volume |

## Kafka Topic Design

| Topic | Partition Key | Retention | Consumers |
|-------|---------------|-----------|-----------|
| `operational.signals` | `tenant_id:source_id` | 7d | graph, vector, intelligence |
| `operational.incidents` | `incident_id` | 30d | incident-intelligence |
| `operational.changes` | `tenant_id:service` | 30d | incident-intelligence, change-risk (P2) |
| `operational.topology` | `tenant_id` | compacted | graph-service |
| `operational.intelligence.reports` | `incident_id` | 90d | downstream automation |

**Why Kafka**: decouples burst ingestion from slow reasoning; replay for model upgrades; audit trail for regulated environments.

## Agent / Reasoning Model (MVP)

```
Incident Event
    → Temporal filter (changes ± window)
    → Graph: blast_radius(incident.services)
    → Vector: similar_incidents(embedding)
    → Evidence bundle (structured JSON)
    → Inference: synthesize report (optional in MVP stub)
    → Publish operational.intelligence.reports
```

Phase 2 adds specialized agents (prediction, change-risk, cost) registered with the intelligence-engine **agent registry**.

## API Conventions

- Version prefix: `/api/v1`
- Correlation header: `X-Correlation-ID` propagated to Kafka headers
- Idempotency: `Idempotency-Key` on ingestion writes
- Errors: RFC 7807 Problem Details

## Data Models (Core)

- **OperationalEvent**: envelope with `event_type`, `tenant_id`, `source`, `timestamp`, `payload`, `correlation_id`
- **TopologyNode**: `id`, `kind` (service|job|topic|cluster), `labels`, `metadata`
- **Incident**: `id`, `severity`, `status`, `affected_services[]`, `timeline[]`
- **IntelligenceReport**: `incident_id`, `summary`, `root_cause_hypothesis`, `contributing_systems[]`, `blast_radius`, `correlated_changes[]`, `similar_incidents[]`, `confidence`

## Scaling Strategy

| Layer | Scale approach | Bottleneck |
|-------|----------------|------------|
| Ingestion | Horizontal pods, partition by tenant | Kafka broker disk |
| Consumers | Consumer group per service | Neo4j write lock on hot nodes |
| Graph reads | Read replicas (Neo4j cluster) | Deep traversals — cap depth |
| Vector | Qdrant sharding by collection | Embedding batch size |
| Inference | GPU pool + queue (Kafka or Redis stream P2) | GPU memory |

## Failure Modes & Mitigations

| Failure | Impact | Mitigation |
|---------|--------|------------|
| Kafka unavailable | No new intelligence | Buffer at ingestion (disk queue P2); alert |
| Neo4j slow | Blast radius stale | Cache hot subgraphs; timeout + partial report |
| Qdrant down | No similar incidents | Degrade to graph-only report |
| Inference OOM | No narrative summary | Return structured evidence only |
| Consumer lag | Stale analysis | Autoscale consumers; lag alerts in Grafana |

## Security (MVP)

- API keys via gateway (env-configured)
- Inter-service: internal Docker network; mTLS in K8s Phase 2
- Secrets: `.env` / Docker secrets; no keys in images
- Audit: Kafka retention + report topic immutability (append-only)

## Technology Choices

| Component | Choice | Rationale |
|-----------|--------|-----------|
| API | FastAPI | Async, OpenAPI, Python ML ecosystem |
| Bus | Kafka | Durable, replay, enterprise standard |
| Graph | Neo4j | Cypher for dependency/causal paths |
| Vector | Qdrant | Local, filterable metadata, performant |
| Metrics | Prometheus | De facto SRE standard |
| Dashboards | Grafana | Rich ops dashboards |
| Shared lib | `oi-common` | DRY for config, Kafka, metrics, schemas |
