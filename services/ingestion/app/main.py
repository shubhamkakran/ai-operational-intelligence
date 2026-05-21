"""Ingestion Service — normalize and publish operational events to Kafka."""

from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from oi_common.config import Settings, get_settings
from oi_common.fastapi_app import create_app
from oi_common.kafka.producer import KafkaProducerClient
from oi_common.schemas.events import EventType, OperationalEvent

router = APIRouter(prefix="/api/v1")


class IngestRequest(BaseModel):
    event_type: EventType
    source: str
    tenant_id: str = "default"
    payload: dict[str, Any] = Field(default_factory=dict)
    correlation_id: str | None = None


class IngestResponse(BaseModel):
    event_id: str
    topic: str
    accepted: bool = True


_producer: KafkaProducerClient | None = None


def topic_for_event_type(event_type: EventType, settings: Settings) -> str:
    mapping = {
        EventType.SIGNAL: settings.topic_signals,
        EventType.INCIDENT: settings.topic_incidents,
        EventType.CHANGE: settings.topic_changes,
        EventType.TOPOLOGY: settings.topic_topology,
        EventType.REPORT: settings.topic_reports,
    }
    return mapping[event_type]


@router.post("/events", response_model=IngestResponse)
async def ingest_event(
    body: IngestRequest,
    settings: Settings = Depends(get_settings),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> IngestResponse:
    if _producer is None:
        raise HTTPException(status_code=503, detail="Kafka producer not ready")

    event = OperationalEvent(
        event_type=body.event_type,
        tenant_id=body.tenant_id,
        source=body.source,
        correlation_id=body.correlation_id or idempotency_key,
        payload=body.payload,
    )
    topic = topic_for_event_type(body.event_type, settings)
    headers = []
    if event.correlation_id:
        headers.append(("correlation_id", event.correlation_id.encode()))
    await _producer.publish(
        topic,
        event.model_dump(mode="json"),
        key=event.partition_key(),
        headers=headers,
    )
    return IngestResponse(event_id=event.event_id, topic=topic)


@router.post("/webhooks/alerts")
async def alertmanager_webhook(
    payload: dict[str, Any],
    settings: Settings = Depends(get_settings),
) -> IngestResponse:
    """Alertmanager-compatible webhook (simplified)."""
    alerts = payload.get("alerts", [])
    event = OperationalEvent(
        event_type=EventType.SIGNAL,
        source="alertmanager",
        payload={"alerts": alerts, "status": payload.get("status")},
    )
    if _producer:
        await _producer.publish(
            settings.topic_signals,
            event.model_dump(mode="json"),
            key=event.partition_key(),
        )
    return IngestResponse(event_id=event.event_id, topic=settings.topic_signals)


@asynccontextmanager
async def lifespan(settings: Settings) -> AsyncIterator[None]:
    global _producer
    _producer = KafkaProducerClient(settings)
    await _producer.start()
    try:
        yield
    finally:
        await _producer.stop()
        _producer = None


settings = get_settings()
settings.service_name = "ingestion"
app = create_app(settings, lifespan_hooks=lifespan, routers=[router])
