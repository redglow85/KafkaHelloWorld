import argparse
import json
import signal
import sys
import time

from kafka import KafkaConsumer, TopicPartition


def main() -> None:
    parser = argparse.ArgumentParser(description="Kafka Consumer 실습 스크립트")
    parser.add_argument("--bootstrap", default="localhost:9092")
    parser.add_argument("--topic", default="hello-topic")
    parser.add_argument("--group", default="hello-group")
    parser.add_argument(
        "--auto-commit",
        action="store_true",
        help="켜면 enable_auto_commit=True (기본은 수동 커밋)",
    )
    parser.add_argument(
        "--from-beginning",
        action="store_true",
        help="처음부터 읽고 싶을 때(기존 커밋 무시) 시작 오프셋을 earliest로",
    )
    parser.add_argument(
        "--commit-every",
        type=int,
        default=5,
        help="수동 커밋 모드에서 몇 개 메시지마다 커밋할지",
    )
    args = parser.parse_args()

    running = True

    def _stop(*_args: object) -> None:
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    consumer = KafkaConsumer(
        args.topic,
        bootstrap_servers=args.bootstrap,
        group_id=args.group,
        enable_auto_commit=args.auto_commit,
        auto_offset_reset="earliest" if args.from_beginning else "latest",
        value_deserializer=lambda b: json.loads(b.decode("utf-8")),
        key_deserializer=lambda b: b.decode("utf-8") if b is not None else None,
        consumer_timeout_ms=1000,
        max_poll_records=100,
    )

    processed = 0
    print(
        f"consumer started topic={args.topic} group={args.group} auto_commit={args.auto_commit} "
        f"auto_offset_reset={'earliest' if args.from_beginning else 'latest'}"
    )

    try:
        while running:
            any_msg = False
            for msg in consumer:
                any_msg = True
                processed += 1
                print(
                    "recv "
                    f"partition={msg.partition} offset={msg.offset} key={msg.key} "
                    f"value={msg.value}"
                )

                if not args.auto_commit and (processed % args.commit_every == 0):
                    consumer.commit()
                    print(f"manual commit processed={processed}")

                if not running:
                    break

            if not any_msg:
                time.sleep(0.2)

    finally:
        if not args.auto_commit:
            # 종료 시점 커밋(데모 목적: 중복처리/재처리 관찰하려면 이 줄을 주석 처리하고 실행해도 됨)
            try:
                consumer.commit()
                print("final manual commit")
            except Exception as e:
                print(f"final commit failed: {e}", file=sys.stderr)

        # 현재 위치(할당된 파티션의 포지션) 출력
        try:
            assigned = list(consumer.assignment())
            if assigned:
                positions = {str(tp): consumer.position(tp) for tp in assigned}
                print(f"assigned={assigned}")
                print(f"positions={positions}")
        except Exception:
            pass

        consumer.close(10)
        print("consumer closed")


if __name__ == "__main__":
    main()

