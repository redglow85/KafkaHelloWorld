# AI Session Summary — Kafka Local Basics (KafkaHelloWorld)

- 날짜: 2025-12-24 (로컬 작업)
- 목표: 로컬에서 Kafka “기본 원리(토픽/파티션/컨슈머그룹/오프셋/리밸런싱)”를 직접 확인할 수 있는 미니 프로젝트 구성

---

## 최종 결과(무엇이 되는 상태인가)

- Docker/Rancher Desktop에서 Kafka 1노드를 띄우고
- 토픽(파티션 3개)을 만들고
- Producer/Consumer(컨슈머그룹)로 메시지를 보내고/읽으며
  - 파티션 분배(리밸런싱)
  - 파티션별 오프셋/레그(lag)
  - key → 파티션 → (파티션을 맡은 컨슈머) 흐름
  를 관찰할 수 있는 상태

---

## 핵심 결정 사항(중요 변경점)

### 1) 컨테이너 런타임: Rancher Desktop 기준으로 문서 정리

- 설치/실행 문서는 Rancher Desktop을 기본 전제로 정리함.
- dockerd(moby) 모드가 가장 단순하며, containerd(nerdctl) 사용 시 치환표 제공.

관련 문서:
- `documents/03_setup_local.md`

### 2) Python 환경: pyenv-virtualenv 기준으로 문서 정리

- venv(`python -m venv`)가 아니라 pyenv-virtualenv를 “권장” 흐름으로 변경.
- 예시 virtualenv 이름은 `hello-kafka-3-12-8` 형태로 통일.

관련 문서:
- `README.md`
- `documents/03_setup_local.md`
- `documents/04_sample_code_explained.md`

### 3) Python Kafka 클라이언트: `kafka-python` → `kafka-python-ng`

증상:
- `kafka-python==2.0.2`에서 `ModuleNotFoundError: No module named 'kafka.vendor.six.moves'` 발생

해결:
- `kafka-python-ng==2.2.3`로 교체 (코드의 `import kafka`는 그대로 사용)

관련 파일:
- `requirements.txt`
- `README.md`
- `documents/03_setup_local.md`

### 4) Docker 이미지 태그 문제(“not found”)

증상:
- `bitnami/kafka:*` 태그가 환경에서 `not found`로 실패

대응:
- `docker-compose.yml`에서 `bitnamilegacy/kafka:3.7.0` 사용으로 변경하고,
  태그가 또 `not found`일 경우 태그 목록 링크에서 유효한 태그로 교체하도록 주석/가이드 추가.

출처(태그 목록):
- `https://hub.docker.com/r/bitnamilegacy/kafka/tags`

관련 파일:
- `docker-compose.yml`
- `documents/03_setup_local.md`

---

## 생성/수정된 주요 파일 목록

### 실행/코드
- `docker-compose.yml`: Kafka 1노드(KRaft) 구성
- `Makefile`: up/down/logs + topic/group 명령 + producer/consumer 실행
- `scripts/producer.py`: 메시지 생산(키/파티션/오프셋 출력)
- `scripts/consumer.py`: 컨슈머그룹 소비(기본 수동 커밋) + 파티션/오프셋 출력
- `requirements.txt`: `kafka-python-ng==2.2.3`

### 문서
- `README.md`: 빠른 시작( Rancher Desktop + pyenv-virtualenv 기준 )
- `documents/00_requirements.md`: 요구사항/완료기준 정리
- `documents/01_what_is_kafka.md`: Kafka 개념(아주 쉬운 설명)
- `documents/02_how_kafka_works.md`: 기본 동작 원리(토픽/파티션/그룹/오프셋)
- `documents/03_setup_local.md`: 설치/실행( Rancher Desktop + nerdctl 치환표 포함 )
- `documents/04_sample_code_explained.md`: 샘플 코드 실행/관찰 포인트
- `documents/05_demo_checklist.md`: 체크리스트(내가 확인한 것)

---

## 권장 실행 순서(최소)

### 1) Kafka 기동 및 토픽 생성

```bash
cd /Users/matrix/repositories_private/kafka/KafkaHelloWorld
make up
make ps
make logs

make topic-create
make topic-describe
```

### 2) Python(pyenv-virtualenv) 준비 + 설치

```bash
cd /Users/matrix/repositories_private/kafka/KafkaHelloWorld

pyenv install 3.12.8
pyenv virtualenv 3.12.8 hello-kafka-3-12-8
pyenv local hello-kafka-3-12-8

python -m pip install -U pip
python -m pip install -r requirements.txt
python -c "import kafka; print('kafka client OK')"
```

### 3) Consumer/Producer 실행(리밸런싱 포함)

터미널 A:
```bash
make consume
```

터미널 B:
```bash
make produce
```

터미널 C(같은 그룹 컨슈머 추가 → 리밸런싱 관찰):
```bash
make consume2
```

그룹 상태/오프셋/레그 확인:
```bash
make group-describe
```

---

## 트러블슈팅

실행 중 막히면 아래 문서를 참고하세요:
- `ai_session_history/2025-12-24_0122_troubleshooting.md`

## 학습 포인트(이번 세션에서 정리된 핵심)

### key는 “컨슈머를 정하는 것”이 아니라 “파티션을 정하는 것”

- producer의 key는 보통 `hash(key) % partition_count` 방식으로 파티션을 고름
- consumer는 “파티션을 할당받아” 읽음
- 그래서 관찰되는 흐름은:
  - key → partition → (그 partition을 맡은 consumer)

### `make produce`에서 key가 None인 이유

- `Makefile`의 `produce` 타깃은 `--key`를 주지 않음
- 따라서 메시지는 `key=None`으로 보내지고,
  파티션은 라이브러리의 기본 분배 정책(라운드로빈/스티키 등)으로 분산되어 “랜덤처럼” 보일 수 있음

---

## 종료(정리)

```bash
make down
```


