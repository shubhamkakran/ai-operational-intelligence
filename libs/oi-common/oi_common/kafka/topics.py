"""Kafka topic definitions for platform bootstrap."""

KAFKA_TOPICS: list[dict] = [
    {
        "name": "operational.signals",
        "partitions": 6,
        "replication_factor": 1,
        "config": {"retention.ms": str(7 * 24 * 60 * 60 * 1000)},
    },
    {
        "name": "operational.incidents",
        "partitions": 6,
        "replication_factor": 1,
        "config": {"retention.ms": str(30 * 24 * 60 * 60 * 1000)},
    },
    {
        "name": "operational.changes",
        "partitions": 6,
        "replication_factor": 1,
        "config": {"retention.ms": str(30 * 24 * 60 * 60 * 1000)},
    },
    {
        "name": "operational.topology",
        "partitions": 3,
        "replication_factor": 1,
        "config": {
            "cleanup.policy": "compact",
            "retention.ms": str(90 * 24 * 60 * 60 * 1000),
        },
    },
    {
        "name": "operational.intelligence.reports",
        "partitions": 6,
        "replication_factor": 1,
        "config": {"retention.ms": str(90 * 24 * 60 * 60 * 1000)},
    },
    {
        "name": "operational.dlq",
        "partitions": 3,
        "replication_factor": 1,
        "config": {"retention.ms": str(30 * 24 * 60 * 60 * 1000)},
    },
]
