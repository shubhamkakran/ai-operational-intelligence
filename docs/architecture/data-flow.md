# Data Flow

## Primary Flow: Incident Analysis

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as API Gateway
    participant Incident as Incident Intelligence
    participant Graph as Graph Service
    participant Vector as Vector Service
    participant Kafka
    participant Neo4j
    participant Qdrant

    Client->>Gateway: POST /incidents/incidents/analyze
    Gateway->>Incident: Forward request
    Incident->>Graph: POST /topology/blast-radius
    Graph->>Neo4j: Cypher traversal
    Neo4j-->>Graph: Subgraph nodes
    Graph-->>Incident: affected_nodes
    Incident->>Vector: POST /vectors/search
    Vector->>Qdrant: Similarity query
    Qdrant-->>Vector: Top-k incidents
    Vector-->>Incident: similar_incidents
    Incident->>Incident: Build IntelligenceReport
    Incident->>Kafka: operational.intelligence.reports
    Incident-->>Gateway: IntelligenceReport
    Gateway-->>Client: JSON response
```

## Ingestion Flow

```mermaid
flowchart LR
    subgraph Sources
        AM[Alertmanager]
        CI[CI Webhooks]
        K8s[K8s Events]
    end

    subgraph Ingestion
        IG[Ingestion Service]
    end

    subgraph Kafka
        T1[operational.signals]
        T2[operational.incidents]
        T3[operational.changes]
        T4[operational.topology]
    end

    AM --> IG
    CI --> IG
    K8s --> IG
    IG --> T1
    IG --> T2
    IG --> T3
    IG --> T4
```

## Memory Projections

| Stream | Projection | Purpose |
|--------|------------|---------|
| `operational.topology` | Neo4j | Dependency / blast radius |
| `operational.incidents` | Qdrant | Similar incident retrieval |
| `operational.changes` | Time-index (P2) | Change correlation |
| `operational.intelligence.reports` | Archive | Audit + automation |

## Correlation Model

- **Correlation ID** propagates: HTTP header → Kafka header → downstream logs
- **Temporal window**: changes within `[incident.start - 2h, incident.start + 30m]`
- **Topological closure**: downstream of `affected_services` up to `max_depth`
