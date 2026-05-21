# Local-First Deployment Architecture

## Deployment Model

The platform targets three deployment modes with **one codebase**:

| Mode | Use Case | Orchestration |
|------|----------|---------------|
| **Local Dev** | Engineer laptop | `docker compose -f docker-compose.yml -f docker-compose.dev.yml up` |
| **On-Prem Single Node** | POC, small team, air-gap lab | `docker compose up -d` |
| **Enterprise Cluster** | Production (Phase 2+) | Kubernetes + Helm (roadmap) |

## Network Topology (Compose)

```
                    ┌──────────────────────────────────────┐
                    │         oi-network (bridge)          │
                    │                                      │
  Host :8080 ──────►│  api-gateway                         │
  Host :3000 ──────►│  grafana ◄── prometheus                │
                    │                                      │
                    │  ingestion, graph, vector, incident, │
                    │  intelligence-engine, inference      │
                    │                                      │
                    │  kafka ◄── zookeeper                 │
                    │  neo4j                               │
                    │  qdrant                              │
                    └──────────────────────────────────────┘
```

**No outbound internet required** after images are loaded (air-gap: `docker save` / private registry).

## Volume Strategy

| Volume | Purpose | Backup |
|--------|---------|--------|
| `kafka-data` | Event retention | Snapshot + replay from source systems |
| `neo4j-data` | Topology graph | Neo4j backup dump |
| `qdrant-data` | Embeddings | Collection export |
| `prometheus-data` | Metrics TSDB | Optional; short retention |
| `grafana-data` | Dashboards/users | Provisioned as code in repo |
| `inference-models` | Local LLM weights | External media in air-gap |

## Resource Sizing (Minimum On-Prem)

| Component | CPU | RAM | Disk |
|-----------|-----|-----|------|
| Kafka + ZK | 2 | 4 GB | 50 GB |
| Neo4j | 2 | 4 GB | 20 GB |
| Qdrant | 2 | 4 GB | 20 GB |
| App services (×6) | 4 | 8 GB | — |
| Inference (optional) | 4+ GPU | 16+ GB | 50+ GB |
| Prometheus + Grafana | 1 | 2 GB | 10 GB |
| **Total (no GPU)** | **16 cores** | **32 GB** | **150 GB** |

## Configuration Layers

1. **`.env`** — host ports, passwords, feature flags
2. **`deploy/prometheus/prometheus.yml`** — scrape targets
3. **`deploy/grafana/provisioning/`** — datasources, dashboards
4. **Service env** — `OI_KAFKA_BOOTSTRAP`, `OI_NEO4J_URI`, etc. (see `oi-common` settings)

## Air-Gapped Procedure

1. Build/pull images on connected bastion
2. `docker save` → transfer → `docker load` on secure host
3. Copy repo + `.env.example` → `.env`
4. `docker compose up -d`
5. Run `scripts/seed_topology.py` and `scripts/seed_sample_incident.sh`
6. Verify Grafana dashboards and `/api/v1/health`

## High Availability Path (Phase 2+)

- Kafka: 3+ brokers, RF=3
- Neo4j: causal cluster
- Qdrant: distributed cluster
- Services: K8s deployments with HPA on consumer lag
- Inference: dedicated GPU node pool with request queue

## Observability of the Platform

The platform eats its own dogfood:

- Every service exposes `/metrics` (Prometheus client)
- Structured JSON logs to stdout (Loki-compatible P2)
- Correlation IDs from gateway through Kafka headers
- SLOs: ingestion success rate, analysis latency, consumer lag

## Compliance Considerations

- Data residency: all processing on customer hardware
- Encryption at rest: enable Neo4j/Qdrant volume encryption (host/LUKS)
- Encryption in transit: TLS termination at ingress (K8s cert-manager P2)
- Audit trail: Kafka topics + `operational.intelligence.reports`
- PII: ingestion schemas exclude raw PII by contract; redaction hooks in ingestion service
