"""Prometheus metrics helpers."""

from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

REQUEST_COUNT = Counter(
    "oi_http_requests_total",
    "Total HTTP requests",
    ["service", "method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "oi_http_request_duration_seconds",
    "HTTP request latency",
    ["service", "method", "endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)

KAFKA_MESSAGES_PRODUCED = Counter(
    "oi_kafka_messages_produced_total",
    "Kafka messages produced",
    ["service", "topic"],
)

KAFKA_MESSAGES_CONSUMED = Counter(
    "oi_kafka_messages_consumed_total",
    "Kafka messages consumed",
    ["service", "topic", "status"],
)


def metrics_response() -> tuple[bytes, str]:
    return generate_latest(), CONTENT_TYPE_LATEST
