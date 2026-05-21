"""Incident analysis orchestration — graph + vector + evidence bundle."""

from datetime import datetime, timezone
import hashlib

import httpx
import structlog

from oi_common.config import Settings
from oi_common.schemas.incident import (
    BlastRadiusNode,
    IntelligenceReport,
    Incident,
    SimilarIncident,
)
from oi_common.schemas.topology import BlastRadiusRequest

logger = structlog.get_logger()


def _placeholder_embedding(text: str, size: int = 384) -> list[float]:
    """Deterministic pseudo-embedding for MVP without inference service."""
    digest = hashlib.sha256(text.encode()).digest()
    vec = []
    for i in range(size):
        vec.append((digest[i % len(digest)] / 255.0) * 2 - 1)
    return vec


class IncidentAnalyzer:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def analyze(self, incident: Incident) -> IntelligenceReport:
        async with httpx.AsyncClient(timeout=30.0) as client:
            blast_nodes = await self._fetch_blast_radius(client, incident)
            similar = await self._fetch_similar_incidents(client, incident)

        contributing = list(
            {n.get("id") or n.get("name") for n in blast_nodes if n}
        )
        summary = (
            f"Incident '{incident.title}' ({incident.severity.value}) "
            f"affects {len(incident.affected_services)} primary services; "
            f"blast radius expanded to {len(blast_nodes)} nodes."
        )

        return IntelligenceReport(
            incident_id=incident.incident_id,
            summary=summary,
            root_cause_hypothesis=(
                "Correlate recent changes and downstream dependency failures "
                "— full causal inference requires Phase 1 LLM synthesis."
            ),
            contributing_systems=contributing[:20],
            blast_radius=[
                BlastRadiusNode(
                    id=str(n.get("id", "")),
                    kind=str(n.get("kind", "unknown")),
                    depth=0,
                    labels=n.get("labels") or {},
                )
                for n in blast_nodes
            ],
            similar_incidents=similar,
            confidence=0.6 if blast_nodes else 0.3,
            evidence={
                "affected_services": incident.affected_services,
                "blast_radius_count": len(blast_nodes),
            },
            generated_at=datetime.now(timezone.utc),
        )

    async def _fetch_blast_radius(
        self, client: httpx.AsyncClient, incident: Incident
    ) -> list[dict]:
        if not incident.affected_services:
            return []
        req = BlastRadiusRequest(
            node_ids=incident.affected_services,
            max_depth=3,
            tenant_id=incident.tenant_id,
        )
        try:
            r = await client.post(
                f"{self._settings.graph_service_url}/api/v1/topology/blast-radius",
                json=req.model_dump(),
            )
            r.raise_for_status()
            return r.json().get("affected_nodes", [])
        except httpx.HTTPError as e:
            logger.warning("blast_radius_failed", error=str(e))
            return []

    async def _fetch_similar_incidents(
        self, client: httpx.AsyncClient, incident: Incident
    ) -> list[SimilarIncident]:
        text = f"{incident.title} {incident.description or ''}"
        vector = _placeholder_embedding(text)
        try:
            r = await client.post(
                f"{self._settings.vector_service_url}/api/v1/vectors/search",
                json={
                    "vector": vector,
                    "limit": 5,
                    "tenant_id": incident.tenant_id,
                },
            )
            r.raise_for_status()
            results = r.json().get("results", [])
            return [
                SimilarIncident(
                    incident_id=str(item["payload"].get("incident_id", item["id"])),
                    title=str(item["payload"].get("title", "unknown")),
                    score=float(item["score"]),
                )
                for item in results
            ]
        except httpx.HTTPError as e:
            logger.warning("similar_incidents_failed", error=str(e))
            return []
