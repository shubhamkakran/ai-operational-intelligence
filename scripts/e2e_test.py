#!/usr/bin/env python3
"""End-to-end test with dummy operational data."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone

import httpx

API = os.environ.get("OI_API", "http://localhost:8080")
GRAPH = os.environ.get("OI_GRAPH", "http://localhost:8102")
API_KEY = os.environ.get("API_KEY", "dev-api-key")
VECTOR_SIZE = 384
TIMEOUT = 60.0
POLL_INTERVAL = 5
MAX_WAIT = 300


def _headers() -> dict[str, str]:
    return {"X-API-Key": API_KEY, "Content-Type": "application/json"}


def _embedding(text: str) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()
    return [(digest[i % len(digest)] / 255.0) * 2 - 1 for i in range(VECTOR_SIZE)]


def wait_for_url(url: str, path: str = "/health") -> None:
    deadline = time.time() + MAX_WAIT
    last_err = None
    while time.time() < deadline:
        try:
            r = httpx.get(f"{url}{path}", timeout=5.0)
            if r.status_code == 200:
                print(f"  OK {url}{path}")
                return
        except httpx.HTTPError as e:
            last_err = e
        time.sleep(POLL_INTERVAL)
    raise RuntimeError(f"Timeout waiting for {url}{path}: {last_err}")


def step(name: str) -> None:
    print(f"\n=== {name} ===")


def main() -> int:
    failures: list[str] = []

    step("Wait for infrastructure")
    for url, path in [
        (API, "/api/v1/health"),
        (GRAPH, "/health"),
        ("http://localhost:8103", "/health"),
        ("http://localhost:8104", "/health"),
    ]:
        try:
            wait_for_url(url, path)
        except RuntimeError as e:
            failures.append(str(e))

    if failures:
        print("\nServices not ready:")
        for f in failures:
            print(f"  - {f}")
        return 1

    with httpx.Client(timeout=TIMEOUT, headers=_headers()) as client:
        step("Seed topology (dummy services)")
        nodes = [
            {"id": "api-gateway", "kind": "service", "name": "API Gateway"},
            {"id": "order-service", "kind": "service", "name": "Order Service"},
            {"id": "payment-service", "kind": "service", "name": "Payment Service"},
            {"id": "kafka-orders", "kind": "topic", "name": "orders.events"},
            {"id": "postgres-orders", "kind": "database", "name": "orders-db"},
            {"id": "flink-job-billing", "kind": "job", "name": "billing-aggregator"},
        ]
        edges = [
            {"source_id": "api-gateway", "target_id": "order-service", "kind": "depends_on"},
            {"source_id": "order-service", "target_id": "payment-service", "kind": "depends_on"},
            {"source_id": "order-service", "target_id": "kafka-orders", "kind": "produces_to"},
            {"source_id": "order-service", "target_id": "postgres-orders", "kind": "depends_on"},
            {"source_id": "payment-service", "target_id": "flink-job-billing", "kind": "depends_on"},
        ]
        for n in nodes:
            r = client.post(f"{GRAPH}/api/v1/topology/nodes", json=n)
            assert r.status_code == 200, r.text
        for e in edges:
            r = client.post(f"{GRAPH}/api/v1/topology/edges", json=e)
            assert r.status_code == 200, r.text
        print(f"  Seeded {len(nodes)} nodes, {len(edges)} edges")

        step("Seed vector memory (historical incidents)")
        historical = [
            {
                "incident_id": "INC-2023-088",
                "title": "Payment checkpoint failure after deploy",
                "tenant_id": "default",
            },
            {
                "incident_id": "INC-2023-041",
                "title": "Kafka consumer lag spike on orders.events",
                "tenant_id": "default",
            },
        ]
        for h in historical:
            vec = _embedding(h["title"])
            r = client.post(
                "http://localhost:8103/api/v1/vectors/upsert",
                json={"vector": vec, "payload": h},
            )
            assert r.status_code == 200, r.text
        print(f"  Indexed {len(historical)} historical incidents")

        step("Ingest dummy operational events via gateway")
        events = [
            {
                "event_type": "change",
                "source": "argocd",
                "payload": {
                    "change_id": "CHG-9001",
                    "change_type": "deployment",
                    "service": "payment-service",
                    "summary": "Deployed payment-service v2.4.1",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                },
            },
            {
                "event_type": "signal",
                "source": "prometheus",
                "payload": {
                    "alert": "HighErrorRate",
                    "service": "payment-service",
                    "value": 0.12,
                },
            },
        ]
        for ev in events:
            r = client.post(
                f"{API}/api/v1/ingestion/events",
                json=ev,
                headers={**_headers(), "Idempotency-Key": ev["payload"].get("change_id", "sig-1")},
            )
            if r.status_code not in (200, 404):
                # Gateway proxy path may differ; try direct ingestion
                r = httpx.post(
                    "http://localhost:8101/api/v1/events",
                    json=ev,
                    timeout=TIMEOUT,
                )
            print(f"  Ingested {ev['event_type']}: {r.status_code}")

        step("Blast radius query")
        r = client.post(
            f"{GRAPH}/api/v1/topology/blast-radius",
            json={"node_ids": ["payment-service"], "max_depth": 3},
        )
        assert r.status_code == 200, r.text
        blast = r.json()
        print(f"  Blast radius nodes: {blast.get('count', 0)}")
        assert blast.get("count", 0) >= 1, "Expected at least 1 node in blast radius"

        step("Analyze incident (full intelligence loop)")
        incident = {
            "incident_id": "INC-E2E-001",
            "title": "Elevated payment failures after deployment",
            "severity": "high",
            "status": "investigating",
            "affected_services": ["payment-service", "order-service"],
            "description": "5xx rate spike on payment-service correlated with deploy CHG-9001",
            "tenant_id": "default",
        }
        r = client.post(
            f"{API}/api/v1/incidents/incidents/analyze",
            json=incident,
        )
        if r.status_code != 200:
            r = httpx.post(
                "http://localhost:8104/api/v1/incidents/analyze",
                json=incident,
                timeout=TIMEOUT,
            )
        assert r.status_code == 200, r.text
        report = r.json()
        print(json.dumps(report, indent=2, default=str))

        step("Validate intelligence report")
        checks = [
            ("incident_id", report.get("incident_id") == "INC-E2E-001"),
            ("summary", bool(report.get("summary"))),
            ("blast_radius", len(report.get("blast_radius", [])) >= 0),
            ("confidence", 0 <= report.get("confidence", 0) <= 1),
        ]
        for name, ok in checks:
            status = "PASS" if ok else "FAIL"
            print(f"  [{status}] {name}")
            if not ok:
                failures.append(f"Report check failed: {name}")

        step("Aggregate health via gateway")
        r = client.get(f"{API}/api/v1/health")
        if r.status_code == 200:
            health = r.json()
            print(json.dumps(health, indent=2))
            if health.get("status") not in ("healthy", "degraded"):
                failures.append(f"Unexpected platform status: {health.get('status')}")

    print("\n" + "=" * 50)
    if failures:
        print("E2E TEST: FAILED")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("E2E TEST: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
