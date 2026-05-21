"""API Gateway — unified entry point for Operational Intelligence."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import JSONResponse

from oi_common.config import Settings, get_settings
from oi_common.fastapi_app import create_app

router = APIRouter(prefix="/api/v1")


async def verify_api_key(
    x_api_key: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> None:
    if settings.api_key and x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


@router.get("/health")
async def aggregate_health(settings: Settings = Depends(get_settings)) -> dict:
    services = {
        "ingestion": settings.ingestion_service_url,
        "graph": settings.graph_service_url,
        "vector": settings.vector_service_url,
        "incident": settings.incident_service_url,
        "intelligence": settings.intelligence_engine_url,
    }
    results: dict[str, dict] = {}
    async with httpx.AsyncClient(timeout=5.0) as client:
        for name, base in services.items():
            try:
                r = await client.get(f"{base}/health")
                results[name] = r.json()
            except httpx.HTTPError as e:
                results[name] = {"status": "unreachable", "error": str(e)}
    overall = all(
        v.get("status") == "healthy" for v in results.values()
    )
    return {"status": "healthy" if overall else "degraded", "services": results}


@router.api_route(
    "/{service}/{path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    dependencies=[Depends(verify_api_key)],
)
async def proxy(
    service: str,
    path: str,
    request: Request,
    settings: Settings = Depends(get_settings),
) -> JSONResponse:
    routes = {
        "ingestion": settings.ingestion_service_url,
        "graph": settings.graph_service_url,
        "vector": settings.vector_service_url,
        "incidents": settings.incident_service_url,
        "intelligence": settings.intelligence_engine_url,
    }
    if service not in routes:
        raise HTTPException(status_code=404, detail=f"Unknown service: {service}")
    base = routes[service]
    url = f"{base}/api/v1/{path}"
    body = await request.body()
    headers = {
        k: v
        for k, v in request.headers.items()
        if k.lower() not in ("host", "content-length")
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.request(
            request.method,
            url,
            content=body,
            headers=headers,
            params=dict(request.query_params),
        )
    return JSONResponse(content=resp.json() if resp.content else {}, status_code=resp.status_code)


@asynccontextmanager
async def lifespan(_: Settings) -> AsyncIterator[None]:
    yield


settings = get_settings()
settings.service_name = "api-gateway"
app = create_app(settings, lifespan_hooks=lifespan, routers=[router])
