# Hello Kafka (Local)

로컬에서 **Kafka 기본 구동 원리(토픽/파티션/프로듀서/컨슈머그룹/오프셋/리밸런싱)** 를 빠르게 실습하는 최소 프로젝트입니다.

## 준비물

- Rancher Desktop (`docker compose` 사용)
- Python 3.10+ 권장

참고:
- 이 프로젝트의 명령어는 `docker compose`, `docker exec`를 사용합니다.
- Rancher Desktop에서는 **dockerd(moby) 모드**가 가장 단순합니다.

## 빠른 시작

### 1) Kafka 기동

```bash
make up
make ps
make logs
```

### 2) (중요) Python/pyenv 환경 확인

특히 **pyenv**를 쓰는 경우, 현재 프로젝트에서 어떤 Python이 잡히는지 먼저 확인하는 게 안전합니다.

```bash
make env
```

권장:
- `kafka-python-ng` 호환성 때문에 **Python 3.11 또는 3.12 권장**(3.13은 환경에 따라 설치/실행 이슈가 날 수 있음)
- pyenv를 쓴다면 프로젝트 디렉토리에 로컬 버전을 고정하는 방식 추천

예시(원하는 버전으로 조정):

```bash
pyenv install 3.12.8
pyenv virtualenv 3.12.8 hello-kafka-3-12-8
pyenv local hello-kafka-3-12-8
make env
```

### 3) Python 의존성 설치

```bash
# (권장) pyenv-virtualenv 사용 시: 프로젝트 전용 가상환경을 만들고 로컬로 고정
pyenv install 3.12.8
pyenv virtualenv 3.12.8 hello-kafka-3-12-8
pyenv local hello-kafka-3-12-8

# 설치/확인
python -m pip install -r requirements.txt
python -c "import kafka; print('kafka client OK')"
```

### 4) 토픽 생성/확인 (파티션=3)

```bash
make topic-create
make topic-describe
```

관찰 포인트:
- 파티션이 3개면, **컨슈머그룹 내 컨슈머가 늘어날 때 파티션이 재할당(리밸런싱)** 됩니다.

## 실습 시나리오

### A. 기본 메시지 흐름 확인 (Producer → Broker → Consumer)

1) 컨슈머 1개 실행 (수동 커밋 기본)

```bash
make consume
```

2) 다른 터미널에서 프로듀서 실행

```bash
make produce
```

관찰 포인트:
- `producer.py` 출력에 **partition/offset** 이 찍힙니다.
- `consumer.py` 출력에 **partition/offset** 이 찍힙니다.

### B. 컨슈머그룹/리밸런싱 확인 (컨슈머 2개로 확장)

1) 이미 `make consume`(컨슈머1)이 실행 중인 상태에서,
2) 다른 터미널에서 컨슈머2를 같은 group으로 추가 실행:

```bash
make consume2
```

관찰 포인트:
- 같은 group이면, **파티션이 컨슈머들에 분배** 됩니다(리밸런싱).
- 컨슈머를 하나 종료하면(CTRL+C), 남은 컨슈머가 파티션을 다시 가져갑니다.

### C. 컨슈머그룹 상태/오프셋/레그(lag) 확인

```bash
make group-describe
```

관찰 포인트:
- `CURRENT-OFFSET`, `LOG-END-OFFSET`, `LAG`
- 어떤 파티션이 어떤 컨슈머(멤버)에게 할당됐는지

### D. 키(key)로 파티션 결정 확인

프로듀서에서 같은 key를 주면 같은 파티션으로 가는지 확인:

```bash
python scripts/producer.py --key user-1 --count 20
python scripts/producer.py --key user-1 --count 20
```

관찰 포인트:
- `partition=` 값이 일정하게 유지되는지 확인

## 정리/종료

```bash
make down
```

## 파일 구성

- `docker-compose.yml`: KRaft 모드 Kafka 1노드
- `scripts/producer.py`: JSON 메시지 생산(파티션/오프셋 출력)
- `scripts/consumer.py`: 컨슈머그룹 소비(수동 커밋 기본)
- `Makefile`: 자주 쓰는 명령 단축

