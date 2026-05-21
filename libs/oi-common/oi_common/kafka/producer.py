"""Async Kafka producer wrapper."""

import json
from typing import Any

from aiokafka import AIOKafkaProducer
import structlog

from oi_common.config import Settings
from oi_common.metrics import KAFKA_MESSAGES_PRODUCED

logger = structlog.get_logger()


class KafkaProducerClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        self._producer = AIOKafkaProducer(
            bootstrap_servers=self._settings.kafka_bootstrap,
            client_id=self._settings.kafka_client_id,
            value_serializer=lambda v: json.dumps(v, default=str).encode("utf-8"),
        )
        await self._producer.start()
        logger.info("kafka_producer_started", bootstrap=self._settings.kafka_bootstrap)

    async def stop(self) -> None:
        if self._producer:
            await self._producer.stop()
            self._producer = None

    async def publish(
        self,
        topic: str,
        payload: dict[str, Any],
        key: str | None = None,
        headers: list[tuple[str, bytes]] | None = None,
    ) -> None:
        if not self._producer:
            raise RuntimeError("Kafka producer not started")
        key_bytes = key.encode("utf-8") if key else None
        await self._producer.send_and_wait(
            topic, value=payload, key=key_bytes, headers=headers or []
        )
        KAFKA_MESSAGES_PRODUCED.labels(
            service=self._settings.service_name, topic=topic
        ).inc()
