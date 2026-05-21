"""Intelligence Engine — multi-agent orchestration and reasoning loops."""

from fastapi import APIRouter, HTTPException

from oi_common.config import get_settings
from oi_common.fastapi_app import create_app

from app.agents.registry import AgentContext, AgentResult, get_registry

router = APIRouter(prefix="/api/v1")


@router.get("/agents")
async def list_agents() -> dict:
    registry = get_registry()
    return {"agents": registry.list_agents()}


@router.post("/agents/{agent_id}/run", response_model=AgentResult)
async def run_agent(agent_id: str, ctx: AgentContext) -> AgentResult:
    registry = get_registry()
    try:
        return await registry.execute(agent_id, ctx)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/reason")
async def reason(ctx: AgentContext) -> dict:
    """MVP reasoning endpoint — runs registered agents in sequence."""
    registry = get_registry()
    results = []
    for meta in registry.list_agents():
        result = await registry.execute(meta["id"], ctx)
        results.append(result.model_dump())
    return {"correlation_id": ctx.correlation_id, "results": results}


settings = get_settings()
settings.service_name = "intelligence-engine"
app = create_app(settings, routers=[router])
