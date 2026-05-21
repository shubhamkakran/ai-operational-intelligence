# MVP Scope — AI Operational Intelligence Platform

## Vision (MVP)

Deliver a **local-first Operational Intelligence Layer** that ingests operational signals, builds topology and temporal memory, and produces **causal, actionable intelligence** — not chat-over-logs.

## MVP Goals

| Goal | Success Criteria |
|------|------------------|
| Local-first | Zero external AI/SaaS dependencies; air-gap capable |
| Event-driven core | All signals flow through Kafka with schema contracts |
| Graph + vector memory | Neo4j topology + Qdrant episodic/semantic retrieval |
| Incident intelligence | Summarize, correlate changes, estimate blast radius |
| Observable platform | Prometheus metrics + Grafana dashboards for every service |
| API surface | Unified FastAPI gateway for operators and automation |

## In Scope (MVP — Phase 0–1)

### Ingestion & Events
- Kafka topics for: `operational.signals`, `operational.incidents`, `operational.changes`, `operational.topology`
- Ingestion service: webhook + batch adapters (Prometheus alerts, generic JSON events)
- Event envelope schema with correlation IDs, tenant, source system

### Memory Systems
- **Neo4j**: service/asset nodes, `DEPENDS_ON`, `OWNED_BY`, `AFFECTED_BY` relationships
- **Qdrant**: incident summaries, runbook snippets, postmortem embeddings (collection per domain)
- Graph service API: upsert topology, query blast-radius subgraphs
- Vector service API: upsert/search with metadata filters

### Intelligence (MVP reasoning)
- Incident Intelligence service:
  - Ingest incident lifecycle events
  - Correlate with recent `operational.changes` in time window
  - Graph blast-radius query + vector similar-incident retrieval
  - Structured output: summary, contributing systems, change correlation, risk score
- Intelligence Engine: orchestrates graph + vector + (stub) local LLM inference pipeline

### API & Operations
- API Gateway: auth hooks (API key), routing to services, health aggregation
- Docker Compose stack: Kafka, Neo4j, Qdrant, Prometheus, Grafana, all services
- Health/readiness probes, structured logging, OpenTelemetry-ready hooks

### Observability
- `/metrics` on every FastAPI service
- Prometheus scrape configs + Grafana provisioning
- Platform SLO dashboards: ingestion lag, Kafka consumer lag, graph query latency

## Out of Scope (MVP)

- Full Flink/Spark autotuning agents
- Automated PR analysis (GitHub/GitLab integrations) — stub only
- Cost optimization ML models — schema placeholders only
- Multi-tenant billing, SSO (OIDC hooks documented, not implemented)
- Production K8s Helm charts (Phase 2)
- Fine-tuned domain LLMs (use pluggable local inference adapter)

## MVP Personas & Workflows

1. **SRE on-call**: POST incident → receive correlated systems + similar past incidents + blast radius
2. **Platform engineer**: Register topology → query dependency chain before change window
3. **Incident commander**: Timeline of signals + changes merged via correlation ID

## Non-Functional Requirements (MVP)

| Requirement | Target |
|-------------|--------|
| Throughput | 5k events/sec sustained (single-node Compose); horizontal scale path documented |
| Latency (p95) | Incident analysis < 10s for graphs < 10k nodes |
| Retention | Kafka 7d default; graph/vector durable volumes |
| Security | No outbound network required; secrets via env files |

## Definition of Done (MVP)

- [ ] `docker compose up` brings full stack healthy
- [ ] Sample incident + topology seed produces intelligence report via API
- [ ] Grafana shows service metrics and Kafka consumer lag
- [ ] All services pass health checks and export Prometheus metrics
- [ ] Architecture docs describe extension points for Phase 2 agents
