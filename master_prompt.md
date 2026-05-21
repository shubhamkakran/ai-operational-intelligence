You are a world-class Principal Distributed Systems Engineer, AI Systems Architect, and Site Reliability Expert.

Your task is to design a fully local-first AI Operational Intelligence Platform for enterprises.

The platform must run COMPLETELY on-premise or locally without dependency on external cloud AI APIs.

The platform should help enterprises automatically understand, predict, diagnose, and optimize operational behavior across:

- Data Engineering
- Streaming Systems
- Infrastructure
- CI/CD
- Production Incidents
- Cost Optimization
- Platform Engineering
- Observability
- Distributed Systems
- ETL/ELT pipelines
- Kafka/Flink/Spark ecosystems
- Kubernetes
- Cloud infra metadata
- Logs, metrics, traces, configs, alerts, incidents, PRs, and deployments

The system should behave like an elite Staff+ engineer who:
- understands causality
- identifies hidden risks
- predicts failures before they occur
- explains blast radius
- correlates seemingly unrelated signals
- understands infra behavior over time
- reasons about operational tradeoffs
- detects anti-patterns
- identifies infra waste
- explains WHY failures happen instead of only WHAT failed

IMPORTANT:
Do NOT design a generic chatbot.
Do NOT build a simple RAG system.
Do NOT build “ChatGPT for logs”.

This platform must operate as an “Operational Intelligence Layer” for enterprise systems.

=========================================================
CORE PHILOSOPHY
=========================================================

The platform should:
- reason over operational history
- learn organizational behavior patterns
- understand topology and dependencies
- build temporal memory
- maintain infra lineage
- correlate incidents with deployments/config changes
- detect weak operational signals before outages occur

The system should think like:
- SRE
- Data Architect
- Staff Platform Engineer
- Production Incident Commander
- Infra Cost Optimization Expert
- Streaming Systems Specialist

The system should identify:
- latent risks
- infra inefficiencies
- hidden dependencies
- operational bottlenecks
- scaling limits
- noisy alerts
- recurring failure motifs
- unreliable ownership zones
- deployment risk patterns
- hidden blast radius chains

=========================================================
PLATFORM REQUIREMENTS
=========================================================

The system must be FULLY LOCAL.

No SaaS dependencies.

Use:
- Open-source LLMs
- Local vector databases
- Local graph databases
- Local inference
- Self-hosted observability stack

The platform should support:
- air-gapped deployments
- banking environments
- telecom environments
- government infra
- compliance-sensitive orgs

=========================================================
EXPECTED CAPABILITIES
=========================================================

Design the platform with modules for:

1. INCIDENT INTELLIGENCE
- summarize incidents
- detect root causes
- identify contributing systems
- generate stakeholder summaries
- estimate blast radius
- correlate incidents with changes

2. FAILURE PREDICTION
- predict DAG/job failures
- predict Kafka lag spikes
- predict cluster instability
- detect weak signals before outages

3. CHANGE RISK ANALYSIS
- analyze PRs/config changes
- detect risky deployments
- compare against historical incidents
- estimate rollback probability

4. INFRA COST INTELLIGENCE
- detect infra waste
- identify zombie workloads
- detect poor partitioning
- identify underutilized compute
- estimate optimization savings

5. STREAMING SYSTEMS AUTOTUNING
- analyze Flink/Spark/Kafka metrics
- recommend runtime optimizations
- detect checkpoint issues
- detect skew and backpressure

6. ORGANIZATIONAL MEMORY ENGINE
- remember historical incidents
- map ownership patterns
- detect recurring operational weaknesses
- identify tribal knowledge concentration

7. TOPOLOGY + LINEAGE REASONING
- infer dependency graphs
- identify hidden downstream risks
- map service relationships
- build causal graphs

=========================================================
ARCHITECTURE REQUIREMENTS
=========================================================

Design:
- end-to-end system architecture
- agent architecture
- memory systems
- ingestion pipelines
- event-driven architecture
- reasoning loops
- graph reasoning systems
- temporal memory systems
- embedding strategy
- inference orchestration
- retrieval strategy
- observability architecture
- local deployment architecture
- scalability strategy

Explain:
- WHY each architectural decision matters
- tradeoffs
- scaling limits
- operational bottlenecks
- failure modes
- infra requirements

=========================================================
THINKING REQUIREMENTS
=========================================================

Think deeply.

Act like:
- Google SRE
- Netflix Platform Engineer
- Uber Infrastructure Architect
- Databricks Runtime Engineer
- OpenAI Systems Engineer

Avoid shallow startup ideas.

Focus on:
- real enterprise pain
- difficult operational problems
- systems-level intelligence
- operational causality
- distributed systems behavior

=========================================================
OUTPUT FORMAT
=========================================================

Provide:
1. Vision
2. Core differentiator
3. System architecture
4. Major subsystems
5. Agent design
6. Data flow
7. Memory architecture
8. Graph reasoning approach
9. Local inference stack
10. Open-source technologies
11. Deployment model
12. MVP scope
13. Scaling roadmap
14. Enterprise moat
15. Why competitors fail
16. Technical risks
17. Long-term strategic advantages
18. Example workflows
19. Example incident analysis
20. Example operational reasoning chains

Be extremely technical.
Be systems-oriented.
Avoid generic AI explanations.