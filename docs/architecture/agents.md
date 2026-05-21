# Agent Architecture

## Overview

Intelligence is delivered through **specialized agents** orchestrated by the Intelligence Engine — not a single monolithic LLM prompt.

```
┌─────────────────────────────────────────────────────────┐
│              Intelligence Engine                         │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐ │
│  │  Registry   │  │  Reason Loop │  │ Evidence Builder│ │
│  └──────┬──────┘  └──────┬───────┘  └────────┬────────┘ │
└─────────┼────────────────┼───────────────────┼──────────┘
          │                │                   │
    ┌─────┴─────┬──────────┴──────┬────────────┴─────┐
    ▼           ▼                 ▼                  ▼
 Incident   Change-Risk    Failure-Prediction   Cost (P3)
 Agent      Agent (P2)     Agent (P2)           Agent
```

## Agent Contract

Each agent implements `BaseAgent`:

- `agent_id`: stable identifier
- `run(ctx: AgentContext) -> AgentResult`
- Output must be **structured JSON** suitable for audit and automation
- Confidence score mandatory (0.0–1.0)

## Reasoning Loop (Phase 1+)

1. **Observe** — consume Kafka event or API trigger
2. **Gather evidence** — graph queries, vector search, temporal filters
3. **Hypothesize** — rank causes (rules + LLM with evidence-only context)
4. **Validate** — cross-check against topology constraints
5. **Publish** — `operational.intelligence.reports` + API response

## Anti-Patterns Avoided

| Anti-pattern | Our approach |
|--------------|--------------|
| ChatGPT-for-logs | Structured evidence bundle before any LLM call |
| RAG-only answers | Graph causality + temporal correlation required |
| Single prompt | Agent registry with domain boundaries |
| Cloud LLM dependency | Local inference adapter with stub degradation |

## MVP Agents

| Agent | Status | Delegates to |
|-------|--------|--------------|
| `incident` | Registered (stub in engine) | `incident-intelligence` service |
| `change-risk` | Phase 2 | — |
| `failure-prediction` | Phase 2 | — |

## LLM Guardrails

- System prompt enforces evidence-only answers
- User prompt contains JSON evidence, not raw log dumps
- Temperature ≤ 0.3 for incident summaries
- Fallback: structured report without narrative if inference unavailable
