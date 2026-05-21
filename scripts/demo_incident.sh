#!/usr/bin/env bash
# Demo: register topology, analyze incident via API gateway
set -euo pipefail

API="${API:-http://localhost:8080}"
KEY="${API_KEY:-dev-api-key}"

echo "=== Seeding topology ==="
python scripts/seed_topology.py "${GRAPH_URL:-http://localhost:8102}"

echo "=== Analyzing sample incident ==="
curl -s -X POST "${API}/api/v1/incidents/incidents/analyze" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${KEY}" \
  -d '{
    "incident_id": "INC-2024-001",
    "title": "Elevated payment failures",
    "severity": "high",
    "status": "investigating",
    "affected_services": ["payment-service", "order-service"],
    "description": "Spike in 5xx from payment-service after deployment",
    "tenant_id": "default"
  }' | python -m json.tool

echo ""
echo "Done. Check Grafana at http://localhost:3000 (admin / admin)"
