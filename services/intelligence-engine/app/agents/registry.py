"""Agent registry for modular intelligence modules."""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class AgentContext(BaseModel):
    tenant_id: str = "default"
    correlation_id: str | None = None
    payload: dict[str, Any] = {}


class AgentResult(BaseModel):
    agent_id: str
    status: str
    output: dict[str, Any] = {}
    confidence: float = 0.0


class BaseAgent(ABC):
    agent_id: str
    description: str

    @abstractmethod
    async def run(self, ctx: AgentContext) -> AgentResult:
        ...


class IncidentAgent(BaseAgent):
    agent_id = "incident"
    description = "Incident correlation and blast-radius analysis"

    async def run(self, ctx: AgentContext) -> AgentResult:
        return AgentResult(
            agent_id=self.agent_id,
            status="delegated",
            output={"message": "Use incident-intelligence service for full analysis"},
            confidence=0.0,
        )


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[str, BaseAgent] = {}

    def register(self, agent: BaseAgent) -> None:
        self._agents[agent.agent_id] = agent

    def list_agents(self) -> list[dict[str, str]]:
        return [
            {"id": a.agent_id, "description": a.description}
            for a in self._agents.values()
        ]

    async def execute(self, agent_id: str, ctx: AgentContext) -> AgentResult:
        agent = self._agents.get(agent_id)
        if not agent:
            raise KeyError(f"Unknown agent: {agent_id}")
        return await agent.run(ctx)


_registry: AgentRegistry | None = None


def get_registry() -> AgentRegistry:
    global _registry
    if _registry is None:
        _registry = AgentRegistry()
        _registry.register(IncidentAgent())
    return _registry
