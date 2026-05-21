"""Neo4j driver and Cypher queries."""

from typing import Any

from neo4j import AsyncGraphDatabase, AsyncDriver

from oi_common.config import Settings
from oi_common.schemas.topology import BlastRadiusRequest, TopologyEdge, TopologyNode


class Neo4jClient:
    def __init__(self, settings: Settings) -> None:
        self._driver: AsyncDriver | None = None
        self._settings = settings

    async def connect(self) -> None:
        self._driver = AsyncGraphDatabase.driver(
            self._settings.neo4j_uri,
            auth=(self._settings.neo4j_user, self._settings.neo4j_password),
        )

    async def close(self) -> None:
        if self._driver:
            await self._driver.close()
            self._driver = None

    async def verify(self) -> bool:
        if not self._driver:
            return False
        try:
            async with self._driver.session() as session:
                result = await session.run("RETURN 1 AS n")
                await result.single()
            return True
        except Exception:
            return False

    async def upsert_node(self, node: TopologyNode) -> None:
        query = """
        MERGE (n:OperationalNode {id: $id, tenant_id: $tenant_id})
        SET n.kind = $kind, n.name = $name, n.labels = $labels, n.metadata = $metadata
        """
        async with self._driver.session() as session:
            await session.run(
                query,
                id=node.id,
                tenant_id=node.tenant_id,
                kind=node.kind.value,
                name=node.name,
                labels=node.labels,
                metadata=node.metadata,
            )

    async def upsert_edge(self, edge: TopologyEdge) -> None:
        query = """
        MATCH (a:OperationalNode {id: $source_id, tenant_id: $tenant_id})
        MATCH (b:OperationalNode {id: $target_id, tenant_id: $tenant_id})
        MERGE (a)-[r:OPERATIONAL_REL {kind: $kind}]->(b)
        SET r.metadata = $metadata
        """
        async with self._driver.session() as session:
            await session.run(
                query,
                source_id=edge.source_id,
                target_id=edge.target_id,
                tenant_id=edge.tenant_id,
                kind=edge.kind.value,
                metadata=edge.metadata,
            )

    async def blast_radius(self, req: BlastRadiusRequest) -> list[dict[str, Any]]:
        depth = min(req.max_depth, 5)
        query = f"""
        UNWIND $node_ids AS start_id
        MATCH (start:OperationalNode {{id: start_id, tenant_id: $tenant_id}})
        OPTIONAL MATCH (start)-[:OPERATIONAL_REL*1..{depth}]->(downstream:OperationalNode)
        WITH collect(DISTINCT start) + collect(DISTINCT downstream) AS nodes
        UNWIND nodes AS node
        RETURN DISTINCT node.id AS id, node.kind AS kind, node.name AS name,
               node.labels AS labels
        """
        async with self._driver.session() as session:
            result = await session.run(
                query,
                node_ids=req.node_ids,
                tenant_id=req.tenant_id,
            )
            records = []
            async for record in result:
                records.append(dict(record))
            return records
