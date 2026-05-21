"""Central configuration via environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="OI_",
        env_file=".env",
        extra="ignore",
    )

    # Service identity
    service_name: str = "oi-service"
    environment: str = "local"
    log_level: str = "INFO"

    # Kafka
    kafka_bootstrap: str = "kafka:9092"
    kafka_client_id: str = "oi-client"

    # Neo4j
    neo4j_uri: str = "bolt://neo4j:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "changeme"

    # Qdrant
    qdrant_host: str = "qdrant"
    qdrant_port: int = 6333
    qdrant_api_key: str | None = None

    # Inference
    inference_base_url: str = "http://inference:8000"

    # Internal service URLs
    graph_service_url: str = "http://graph-service:8000"
    vector_service_url: str = "http://vector-service:8000"
    incident_service_url: str = "http://incident-intelligence:8000"
    intelligence_engine_url: str = "http://intelligence-engine:8000"
    ingestion_service_url: str = "http://ingestion:8000"

    # API Gateway
    api_key: str | None = None

    # Topics
    topic_signals: str = "operational.signals"
    topic_incidents: str = "operational.incidents"
    topic_changes: str = "operational.changes"
    topic_topology: str = "operational.topology"
    topic_reports: str = "operational.intelligence.reports"
    topic_dlq: str = "operational.dlq"


@lru_cache
def get_settings() -> Settings:
    return Settings()
