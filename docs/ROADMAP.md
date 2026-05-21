# Phased Implementation Roadmap

## Phase 0 — Foundation (Current Scaffold)

**Duration**: 2–3 weeks

- [x] Repository structure, shared `oi-common` library
- [x] Docker Compose: Kafka, Neo4j, Qdrant, Prometheus, Grafana
- [x] Service skeletons with health/metrics
- [x] Kafka topic contracts and event schemas
- [x] API Gateway routing
- [x] Architecture documentation

**Exit criteria**: `docker compose up` healthy; metrics visible in Grafana.

---

## Phase 1 — MVP Operational Loop

**Duration**: 6–8 weeks

### Ingestion
- [ ] Alertmanager webhook adapter
- [ ] Prometheus metric snapshot adapter (basic)
- [ ] Schema validation + dead-letter topic `operational.dlq`

### Graph
- [ ] Topology bulk import API
- [ ] Blast-radius Cypher queries with depth limits
- [ ] Kafka consumer for `operational.topology` events

### Vector
- [ ] Embedding pipeline (local model via inference service)
- [ ] Incident/postmortem collections with metadata filters
- [ ] Hybrid search API

### Incident Intelligence
- [ ] End-to-end: incident → correlate changes → graph + vector → report
- [ ] Publish to `operational.intelligence.reports`
- [ ] REST: `POST /api/v1/incidents/analyze`

### Inference
- [ ] Ollama/vLLM adapter
- [ ] Prompt templates with evidence-only context (anti-hallucination guardrails)

### Operations
- [ ] Integration tests with Testcontainers
- [ ] Load test: 1k events/sec ingestion
- [ ] Runbooks in `docs/runbooks/`

**Exit criteria**: Demo incident analysis workflow per `MVP_SCOPE.md`.

---

## Phase 2 — Multi-Agent Intelligence

**Duration**: 8–10 weeks

- [ ] Intelligence Engine agent registry
- [ ] Change Risk module (PR/config diff ingestion)
- [ ] Failure Prediction module (weak signal scoring)
- [ ] Organizational Memory (ownership patterns, recurring motifs)
- [ ] Kubernetes Helm charts + mTLS
- [ ] OIDC authentication at gateway
- [ ] Loki/Tempo ingestion adapters

---

## Phase 3 — Domain Depth

**Duration**: 10–12 weeks

- [ ] Streaming autotuning (Kafka/Flink metric analyzers)
- [ ] Infra Cost Intelligence (utilization + waste heuristics)
- [ ] Temporal memory (time-series feature store integration)
- [ ] Causal graph refinement (probabilistic edges)
- [ ] Multi-tenant isolation (namespace per tenant)

---

## Phase 4 — Enterprise Scale

**Duration**: ongoing

- [ ] Kafka RF=3, Neo4j cluster, Qdrant distributed
- [ ] Federated graphs (multi-cluster topology)
- [ ] Custom model fine-tuning pipeline (air-gapped)
- [ ] SOC2-ready audit exports
- [ ] Partner integrations (PagerDuty, ServiceNow, ArgoCD)

---

## Risk Register

| Risk | Phase | Mitigation |
|------|-------|------------|
| Neo4j write hotspots | 1–2 | Partition graphs by tenant; async projection |
| LLM hallucination in incidents | 1 | Evidence-bound prompts; structured output schema |
| Kafka ops burden | 0–1 | KRaft migration in Phase 2; managed option for cloud-adjacent |
| Embedding quality | 1 | Domain-tuned local models in Phase 3 |
| Consumer lag under burst | 2 | HPA on lag; backpressure at ingestion |

---

## Team Topology (Recommended)

| Squad | Owns |
|-------|------|
| Platform | Compose/K8s, Kafka, observability |
| Graph & Memory | Neo4j, Qdrant, schemas |
| Intelligence | Agents, inference, incident/change modules |
| Integrations | Webhooks, adapters, customer onboarding |
