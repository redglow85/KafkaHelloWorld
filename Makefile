.PHONY: env up down logs ps topic-create topic-describe group-describe produce consume consume2

KAFKA_CONTAINER=hello-kafka
BOOTSTRAP=localhost:9092
TOPIC=hello-topic
GROUP=hello-group

env:
	@echo "== Python / pyenv 환경 확인 =="
	@command -v pyenv >/dev/null 2>&1 && pyenv --version || echo "pyenv: not found"
	@command -v pyenv >/dev/null 2>&1 && pyenv version || true
	@echo "python: $$(command -v python || echo not-found)"
	@echo "python3: $$(command -v python3 || echo not-found)"
	@python -V 2>/dev/null || true
	@python3 -V 2>/dev/null || true

up:
	docker compose up -d

down:
	docker compose down -v

logs:
	docker compose logs -f --tail=200

ps:
	docker compose ps

topic-create:
	docker exec -it $(KAFKA_CONTAINER) /opt/bitnami/kafka/bin/kafka-topics.sh \
		--bootstrap-server $(BOOTSTRAP) \
		--create --if-not-exists \
		--topic $(TOPIC) \
		--partitions 3 \
		--replication-factor 1

topic-describe:
	docker exec -it $(KAFKA_CONTAINER) /opt/bitnami/kafka/bin/kafka-topics.sh \
		--bootstrap-server $(BOOTSTRAP) \
		--describe --topic $(TOPIC)

group-describe:
	docker exec -it $(KAFKA_CONTAINER) /opt/bitnami/kafka/bin/kafka-consumer-groups.sh \
		--bootstrap-server $(BOOTSTRAP) \
		--describe --group $(GROUP)

produce:
	python scripts/producer.py --bootstrap $(BOOTSTRAP) --topic $(TOPIC) --count 20 --interval-ms 200

consume:
	python scripts/consumer.py --bootstrap $(BOOTSTRAP) --topic $(TOPIC) --group $(GROUP)

consume2:
	python scripts/consumer.py --bootstrap $(BOOTSTRAP) --topic $(TOPIC) --group $(GROUP)

