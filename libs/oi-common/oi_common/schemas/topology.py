"""Topology graph schemas."""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class NodeKind(str, Enum):
    SERVICE = "service"
    JOB = "job"
    TOPIC = "topic"
    CLUSTER = "cluster"
    DATABASE = "database"
    PIPELINE = "pipeline"


class EdgeKind(str, Enum):
    DEPENDS_ON = "depends_on"
    PRODUCES_TO = "produces_to"
    CONSUMES_FROM = "consumes_from"
    OWNED_BY = "owned_by"
    DEPLOYED_ON = "deployed_on"


class TopologyNode(BaseModel):
    id: str
    kind: NodeKind
    name: str
    labels: dict[str, str] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
    tenant_id: str = "default"


class TopologyEdge(BaseModel):
    source_id: str
    target_id: str
    kind: EdgeKind = EdgeKind.DEPENDS_ON
    metadata: dict[str, Any] = Field(default_factory=dict)
    tenant_id: str = "default"


class BlastRadiusRequest(BaseModel):
    node_ids: list[str]
    max_depth: int = Field(default=3, ge=1, le=10)
    tenant_id: str = "default"
