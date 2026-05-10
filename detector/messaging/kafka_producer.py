from confluent_kafka import Producer

from ..model.result import DetectionResult


class KafkaProducerService:
    """Сервис для отправки DetectionResult в Kafka."""

    def __init__(self, bootstrap_servers: str, client_id: str):
        self._producer = Producer({
            'bootstrap.servers': bootstrap_servers,
            'client.id': client_id,
            'acks': '1',
            'retries': 3,
            'linger.ms': 10,
            'compression.type': 'zstd',
            'compression.level': 3,
            'queue.buffering.max.kbytes': 1048576,
            'queue.buffering.max.messages': 1000000,
            'message.send.max.retries': 3,
            'batch.size': 131072,
            'socket.send.buffer.bytes': 1048576,  # 1 МБ
        })

    def send(self, topic: str, result: DetectionResult):
        """Отправляет DetectionResult в указанный топик."""
        payload = result.to_json().encode('utf-8')

        self._producer.produce(
            topic=topic,
            key=result.id.encode('utf-8'),  # UUID как ключ
            value=payload,
            callback=self._delivery_report
        )
        self._producer.poll(0)

    def flush(self):
        """Сбрасывает буфер, ждёт подтверждения всех сообщений."""
        self._producer.flush()
        print("[Kafka] Буфер продюсера очищен.")

    @staticmethod
    def _delivery_report(err, msg):
        if err is not None:
            print(f"[Kafka ERROR] {err}")
        # else:
        #     print(f"[Kafka OK] Топик: {msg.topic()}, "
        #           f"партиция: {msg.partition()}, offset: {msg.offset()}")