"""Factory for consistent FastAPI service bootstrap."""

import time
from contextlib import asynccontextmanager
from typing import AsyncIterator, Callable

from fastapi import FastAPI, Request, Response
from fastapi.responses import PlainTextResponse
from prometheus_client import REGISTRY

from oi_common.config import Settings, get_settings
from oi_common.logging import configure_logging
from oi_common.metrics import REQUEST_COUNT, REQUEST_LATENCY, metrics_response


def create_app(
    settings: Settings | None = None,
    *,
    lifespan_hooks: Callable[[Settings], AsyncIterator[None]] | None = None,
    routers: list | None = None,
) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if lifespan_hooks:
            async with lifespan_hooks(settings):
                yield
        else:
            yield

    app = FastAPI(
        title=f"OI — {settings.service_name}",
        version="0.1.0",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def metrics_middleware(request: Request, call_next) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        duration = time.perf_counter() - start
        endpoint = request.url.path
        if endpoint != "/metrics":
            REQUEST_COUNT.labels(
                service=settings.service_name,
                method=request.method,
                endpoint=endpoint,
                status=response.status_code,
            ).inc()
            REQUEST_LATENCY.labels(
                service=settings.service_name,
                method=request.method,
                endpoint=endpoint,
            ).observe(duration)
        return response

    @app.get("/health")
    async def health() -> dict:
        return {
            "status": "healthy",
            "service": settings.service_name,
            "environment": settings.environment,
        }

    @app.get("/ready")
    async def ready() -> dict:
        return {"status": "ready", "service": settings.service_name}

    @app.get("/metrics")
    async def metrics() -> PlainTextResponse:
        body, content_type = metrics_response()
        return PlainTextResponse(content=body, media_type=content_type)

    if routers:
        for router in routers:
            app.include_router(router)

    return app
