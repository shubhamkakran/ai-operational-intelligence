# Platform Vision

## What We Are Building

An **Operational Intelligence Layer** — a local-first system that reasons over enterprise operational data the way elite Staff+ engineers do: causality, blast radius, weak signals, and organizational memory.

## Core Differentiator

| Generic AI Ops | This Platform |
|----------------|---------------|
| Chat over logs | Evidence-bound structured intelligence |
| RAG-only | Graph + temporal + vector fusion |
| Cloud LLM | On-prem, air-gap capable |
| What failed | **Why** it failed and what happens next |

## Enterprise Moat

- **Topology-native reasoning** — dependencies and lineage are first-class, not inferred ad hoc
- **Temporal memory** — incidents correlated with changes in time windows
- **Organizational learning** — recurring motifs and ownership concentration (Phase 2+)
- **Compliance posture** — no data leaves the perimeter

## Why Competitors Fail

- Bolt-on copilots lack dependency graphs and change correlation
- Cloud-only solutions fail banking/gov air-gap requirements
- Log search tools answer questions but do not **predict** or **optimize**

## Example Operational Reasoning Chain

1. Alert: `payment-service` error rate > 5%
2. System queries graph: `order-service → payment-service → kafka-billing`
3. System finds deployment on `payment-service` 18 minutes prior
4. Vector search returns similar incident INC-2023-088 (checkpoint restart)
5. Report: hypothesis = deployment regression; blast radius = 3 downstream services; confidence = 0.72

## Technical Risks

See [ROADMAP.md](ROADMAP.md) risk register — Neo4j write hotspots, LLM hallucination, Kafka operational burden.
