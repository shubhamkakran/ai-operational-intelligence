.PHONY: up down build logs seed demo health

up:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d --build

down:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml down

build:
	docker compose -f docker-compose.yml build

logs:
	docker compose logs -f api-gateway incident-intelligence graph-service

seed:
	python scripts/seed_topology.py http://localhost:8102

demo: seed
	curl -s -X POST http://localhost:8080/api/v1/incidents/incidents/analyze \
		-H "Content-Type: application/json" \
		-H "X-API-Key: dev-api-key" \
		-d '{"incident_id":"INC-001","title":"Payment failures","severity":"high","affected_services":["payment-service","order-service"],"tenant_id":"default"}'

health:
	curl -s http://localhost:8080/api/v1/health | python -m json.tool
