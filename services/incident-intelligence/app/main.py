"""Incident Intelligence — correlate, reason, and produce intelligence reports."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import APIRouter, Depends

from oi_common.config import Settings, get_settings
from oi_common.fastapi_app import create_app
from oi_common.kafka.producer import KafkaProducerClient
from oi_common.schemas.events import EventType, OperationalEvent
from oi_common.schemas.incident import Incident, IntelligenceReport

from app.analyzer import IncidentAnalyzer

router = APIRouter(prefix="/api/v1")
_producer: KafkaProducerClient | None = None


@router.post("/incidents/analyze", response_model=IntelligenceReport)
async def analyze_incident(
    incident: Incident,
    settings: Settings = Depends(get_settings),
) -> IntelligenceReport:
    analyzer = IncidentAnalyzer(settings)
    report = await analyzer.analyze(incident)

    if _producer:
        event = OperationalEvent(
            event_type=EventType.REPORT,
            source="incident-intelligence",
            tenant_id=incident.tenant_id,
            correlation_id=incident.correlation_id,
            payload=report.model_dump(mode="json"),
        )
        await _producer.publish(
            settings.topic_reports,
            event.model_dump(mode="json"),
            key=incident.incident_id,
        )
    return report


@router.post("/incidents", response_model=dict)
async def register_incident(
    incident: Incident,
    settings: Settings = Depends(get_settings),
) -> dict:
    if _producer:
        event = OperationalEvent(
            event_type=EventType.INCIDENT,
            source="incident-intelligence",
            tenant_id=incident.tenant_id,
            correlation_id=incident.correlation_id,
            payload=incident.model_dump(mode="json"),
        )
        await _producer.publish(
            settings.topic_incidents,
            event.model_dump(mode="json"),
            key=incident.incident_id,
        )
    return {"incident_id": incident.incident_id, "status": "registered"}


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
settings.service_name = "incident-intelligence"
app = create_app(settings, lifespan_hooks=lifespan, routers=[router])
