"""Operational event envelope schemas."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class EventType(str, Enum):
    SIGNAL = "signal"
    INCIDENT = "incident"
    CHANGE = "change"
    TOPOLOGY = "topology"
    REPORT = "intelligence_report"


class OperationalEvent(BaseModel):
    """Canonical event envelope for Kafka."""

    event_id: str = Field(default_factory=lambda: str(uuid4()))
    event_type: EventType
    tenant_id: str = "default"
    source: str
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    correlation_id: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)

    def partition_key(self) -> str:
        if self.event_type == EventType.INCIDENT:
            return self.payload.get("incident_id", self.event_id)
        return f"{self.tenant_id}:{self.source}"
