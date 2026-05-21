"""Qdrant collection management and search."""

from typing import Any
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams,
)

from oi_common.config import Settings

DEFAULT_COLLECTION = "operational_incidents"
VECTOR_SIZE = 384  # MiniLM-class; configurable in Phase 1


class VectorStore:
    def __init__(self, settings: Settings) -> None:
        self._client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
            api_key=settings.qdrant_api_key,
        )

    def ensure_collection(self, name: str = DEFAULT_COLLECTION) -> None:
        collections = [c.name for c in self._client.get_collections().collections]
        if name not in collections:
            self._client.create_collection(
                collection_name=name,
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
            )

    def upsert(
        self,
        vector: list[float],
        payload: dict[str, Any],
        point_id: str | None = None,
        collection: str = DEFAULT_COLLECTION,
    ) -> str:
        self.ensure_collection(collection)
        pid = point_id or str(uuid4())
        self._client.upsert(
            collection_name=collection,
            points=[PointStruct(id=pid, vector=vector, payload=payload)],
        )
        return pid

    def search(
        self,
        vector: list[float],
        limit: int = 5,
        tenant_id: str | None = None,
        collection: str = DEFAULT_COLLECTION,
    ) -> list[dict[str, Any]]:
        self.ensure_collection(collection)
        query_filter = None
        if tenant_id:
            query_filter = Filter(
                must=[FieldCondition(key="tenant_id", match=MatchValue(value=tenant_id))]
            )
        results = self._client.search(
            collection_name=collection,
            query_vector=vector,
            limit=limit,
            query_filter=query_filter,
        )
        return [
            {"id": str(r.id), "score": r.score, "payload": r.payload}
            for r in results
        ]
