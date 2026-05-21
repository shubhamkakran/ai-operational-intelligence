"""Incident and intelligence report schemas."""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class IncidentSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    MITIGATED = "mitigated"
    RESOLVED = "resolved"


class TimelineEntry(BaseModel):
    timestamp: datetime
    message: str
    actor: str | None = None


class Incident(BaseModel):
    incident_id: str
    title: str
    severity: IncidentSeverity = IncidentSeverity.MEDIUM
    status: IncidentStatus = IncidentStatus.OPEN
    affected_services: list[str] = Field(default_factory=list)
    description: str | None = None
    timeline: list[TimelineEntry] = Field(default_factory=list)
    tenant_id: str = "default"
    correlation_id: str | None = None


class BlastRadiusNode(BaseModel):
    id: str
    kind: str
    depth: int
    labels: dict[str, str] = Field(default_factory=dict)


class CorrelatedChange(BaseModel):
    change_id: str
    change_type: str
    service: str
    timestamp: datetime
    summary: str
    risk_score: float = 0.0


class SimilarIncident(BaseModel):
    incident_id: str
    title: str
    score: float
    resolved_at: datetime | None = None


class IntelligenceReport(BaseModel):
    incident_id: str
    summary: str
    root_cause_hypothesis: str | None = None
    contributing_systems: list[str] = Field(default_factory=list)
    blast_radius: list[BlastRadiusNode] = Field(default_factory=list)
    correlated_changes: list[CorrelatedChange] = Field(default_factory=list)
    similar_incidents: list[SimilarIncident] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0, default=0.5)
    evidence: dict[str, Any] = Field(default_factory=dict)
    generated_at: datetime | None = None
