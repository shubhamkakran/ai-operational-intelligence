# oi-common

Shared Python library for the Operational Intelligence platform:

- `Settings` — environment-based configuration (`OI_*` prefix)
- `OperationalEvent`, `Incident`, `IntelligenceReport` — Pydantic schemas
- `KafkaProducerClient` — async Kafka producer
- `create_app` — FastAPI factory with metrics and health endpoints

Install locally:

```bash
pip install -e libs/oi-common
```
