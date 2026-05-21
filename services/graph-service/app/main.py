"""Graph Service — topology and blast-radius reasoning via Neo4j."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import APIRouter, Depends, HTTPException, Request

from oi_common.config import Settings, get_settings
from oi_common.fastapi_app import create_app
from oi_common.schemas.topology import (
    BlastRadiusRequest,
    TopologyEdge,
    TopologyNode,
)

from app.neo4j_client import Neo4jClient

router = APIRouter(prefix="/api/v1")
_neo4j: Neo4jClient | None = None


def get_neo4j() -> Neo4jClient:
    if _neo4j is None:
        raise HTTPException(status_code=503, detail="Neo4j not initialized")
    return _neo4j


@router.post("/topology/nodes")
async def create_node(
    node: TopologyNode,
    neo4j: Neo4jClient = Depends(get_neo4j),
) -> dict:
    await neo4j.upsert_node(node)
    return {"id": node.id, "status": "upserted"}


@router.post("/topology/edges")
async def create_edge(
    edge: TopologyEdge,
    neo4j: Neo4jClient = Depends(get_neo4j),
) -> dict:
    await neo4j.upsert_edge(edge)
    return {"source": edge.source_id, "target": edge.target_id, "status": "upserted"}


@router.post("/topology/blast-radius")
async def blast_radius(
    req: BlastRadiusRequest,
    neo4j: Neo4jClient = Depends(get_neo4j),
) -> dict:
    nodes = await neo4j.blast_radius(req)
    return {
        "origin": req.node_ids,
        "max_depth": req.max_depth,
        "affected_nodes": nodes,
        "count": len(nodes),
    }


@asynccontextmanager
async def lifespan(_: Settings) -> AsyncIterator[None]:
    global _neo4j
    settings = get_settings()
    _neo4j = Neo4jClient(settings)
    await _neo4j.connect()
    try:
        yield
    finally:
        await _neo4j.close()
        _neo4j = None


settings = get_settings()
settings.service_name = "graph-service"
app = create_app(settings, lifespan_hooks=lifespan, routers=[router])
