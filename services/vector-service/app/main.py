"""Vector Service — episodic and semantic memory via Qdrant."""

from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from oi_common.config import Settings, get_settings
from oi_common.fastapi_app import create_app

from app.qdrant_client import VectorStore, DEFAULT_COLLECTION, VECTOR_SIZE

router = APIRouter(prefix="/api/v1")
_store: VectorStore | None = None


class UpsertRequest(BaseModel):
    vector: list[float] = Field(..., min_length=VECTOR_SIZE, max_length=VECTOR_SIZE)
    payload: dict[str, Any] = Field(default_factory=dict)
    point_id: str | None = None
    collection: str = DEFAULT_COLLECTION


class SearchRequest(BaseModel):
    vector: list[float] = Field(..., min_length=VECTOR_SIZE, max_length=VECTOR_SIZE)
    limit: int = Field(default=5, ge=1, le=50)
    tenant_id: str | None = None
    collection: str = DEFAULT_COLLECTION


def get_store() -> VectorStore:
    if _store is None:
        raise HTTPException(status_code=503, detail="Vector store not initialized")
    return _store


@router.post("/vectors/upsert")
async def upsert(
    body: UpsertRequest,
    store: VectorStore = Depends(get_store),
) -> dict:
    pid = store.upsert(body.vector, body.payload, body.point_id, body.collection)
    return {"point_id": pid, "collection": body.collection}


@router.post("/vectors/search")
async def search(
    body: SearchRequest,
    store: VectorStore = Depends(get_store),
) -> dict:
    results = store.search(
        body.vector, body.limit, body.tenant_id, body.collection
    )
    return {"results": results, "count": len(results)}


@asynccontextmanager
async def lifespan(settings: Settings) -> AsyncIterator[None]:
    global _store
    _store = VectorStore(settings)
    _store.ensure_collection()
    try:
        yield
    finally:
        _store = None


settings = get_settings()
settings.service_name = "vector-service"
app = create_app(settings, lifespan_hooks=lifespan, routers=[router])
