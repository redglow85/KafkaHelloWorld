import argparse
import json
import time
from datetime import datetime, timezone

from kafka import KafkaProducer


def build_producer(bootstrap_servers: str) -> KafkaProducer:
    return KafkaProducer(
        bootstrap_servers=bootstrap_servers,
        key_serializer=lambda v: v.encode("utf-8") if v is not None else None,
        value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
        acks="all",
        linger_ms=5,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Kafka Producer 실습 스크립트")
    parser.add_argument("--bootstrap", default="localhost:9092")
    parser.add_argument("--topic", default="hello-topic")
    parser.add_argument("--key", default=None, help="같은 key면 같은 파티션으로 가는지 확인용")
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--interval-ms", type=int, default=200)
    args = parser.parse_args()

    producer = build_producer(args.bootstrap)
    try:
        for i in range(args.count):
            payload = {
                "seq": i,
                "ts": datetime.now(timezone.utc).isoformat(),
                "msg": f"hello kafka #{i}",
            }
            fut = producer.send(args.topic, key=args.key, value=payload)
            md = fut.get(timeout=10)
            print(
                f"sent seq={i} topic={md.topic} partition={md.partition} offset={md.offset} key={args.key}"
            )
            time.sleep(args.interval_ms / 1000)
    finally:
        producer.flush(10)
        producer.close(10)


if __name__ == "__main__":
    main()

