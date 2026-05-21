#!/usr/bin/env python3
"""Seed sample topology for MVP demos. Run after stack is healthy."""

import os
import sys

import httpx

BASE = os.environ.get("OI_GRAPH_URL", "http://localhost:8102")
if len(sys.argv) > 1:
    BASE = sys.argv[1]

NODES = [
    {"id": "api-gateway", "kind": "service", "name": "API Gateway", "tenant_id": "default"},
    {"id": "order-service", "kind": "service", "name": "Order Service", "tenant_id": "default"},
    {"id": "payment-service", "kind": "service", "name": "Payment Service", "tenant_id": "default"},
    {"id": "kafka-orders", "kind": "topic", "name": "orders.events", "tenant_id": "default"},
    {"id": "postgres-orders", "kind": "database", "name": "orders-db", "tenant_id": "default"},
]

EDGES = [
    {"source_id": "api-gateway", "target_id": "order-service", "kind": "depends_on", "tenant_id": "default"},
    {"source_id": "order-service", "target_id": "payment-service", "kind": "depends_on", "tenant_id": "default"},
    {"source_id": "order-service", "target_id": "kafka-orders", "kind": "produces_to", "tenant_id": "default"},
    {"source_id": "order-service", "target_id": "postgres-orders", "kind": "depends_on", "tenant_id": "default"},
]


def main() -> None:
    with httpx.Client(timeout=30.0) as client:
        for node in NODES:
            r = client.post(f"{BASE}/api/v1/topology/nodes", json=node)
            r.raise_for_status()
            print(f"node: {node['id']} -> {r.status_code}")
        for edge in EDGES:
            r = client.post(f"{BASE}/api/v1/topology/edges", json=edge)
            r.raise_for_status()
            print(f"edge: {edge['source_id']} -> {edge['target_id']}")
    print("Topology seed complete.")


if __name__ == "__main__":
    main()
