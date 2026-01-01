# 04. 샘플 코드로 “기본 원리” 확인하기

이 문서는 **코드를 많이 몰라도** 실행 결과를 보며 Kafka 원리를 이해하도록 돕습니다.

## 이 프로젝트 샘플 코드 구성

- `scripts/producer.py`: 메시지를 Kafka로 보냅니다.
- `scripts/consumer.py`: 메시지를 Kafka에서 읽습니다(컨슈머 그룹 사용).

이 코드로 확인할 수 있는 것:
- 메시지가 **어느 파티션**에 저장됐는지
- 메시지가 들어갈 때 **오프셋이 증가**하는지
- 컨슈머를 늘리면 파티션이 **나눠서 할당(리밸런싱)** 되는지
- 수동 커밋일 때 “어디까지 읽었는지”가 어떻게 기록되는지

## 실행 전 준비(요약)

Kafka 실행:

```bash
make up
make topic-create
```

Python 준비:

```bash
# (권장) pyenv-virtualenv 사용 시
pyenv install 3.12.8
pyenv virtualenv 3.12.8 hello-kafka-3-12-8
pyenv local hello-kafka-3-12-8

python -m pip install -r requirements.txt
```

---

## 실습 1) Producer → Consumer 메시지 흐름 보기

### 1) 컨슈머 실행(터미널 A)

```bash
make consume
```

컨슈머 출력에서 볼 것:
- `partition=... offset=...`

### 2) 프로듀서 실행(터미널 B)

```bash
make produce
```

프로듀서 출력에서 볼 것:
- `partition=... offset=...`

해석(아주 쉽게):
- **partition**: 메시지가 들어간 “줄(레일) 번호”
- **offset**: 그 줄에서 “몇 번째 메시지인지”

---

## 실습 2) 컨슈머 그룹 + 리밸런싱(컨슈머 2개)

토픽 파티션이 3개일 때, 컨슈머를 2개로 늘리면 “일을 나눠서” 하게 됩니다.

### 1) 컨슈머 1개가 이미 실행 중인 상태(터미널 A)

### 2) 같은 그룹으로 컨슈머 1개 더 실행(터미널 C)

```bash
make consume2
```

관찰 포인트:
- 한 컨슈머가 받던 파티션 일부를 다른 컨슈머가 받기 시작합니다.
- 컨슈머 하나를 종료하면(CTRL+C), 남은 컨슈머가 다시 파티션을 가져갑니다.

---

## 실습 3) 컨슈머 그룹 상태(오프셋/레그) 보기

```bash
make group-describe
```

여기서 최소로 볼 것:
- `CURRENT-OFFSET`: 이 그룹이 “여기까지 읽었다고 기록한” 위치
- `LOG-END-OFFSET`: 최신 메시지 위치(끝)
- `LAG`: 아직 읽지 못한 양(대기열)

---

## 실습 4) 같은 key면 파티션이 고정되는지 보기

Kafka는 보통 key를 기준으로 파티션을 정합니다(“같은 사람/같은 주문”이 같은 파티션에 가게 하려는 목적).

```bash
python scripts/producer.py --key user-1 --count 10
python scripts/producer.py --key user-1 --count 10
```

관찰 포인트:
- 두 번 실행했을 때 `partition=` 값이 동일하게 나오는지 확인

---

## 코드를 아주 짧게만 보고 싶다면(핵심 출력 라인)

- `producer.py`: `partition`, `offset`을 출력
- `consumer.py`: `partition`, `offset`을 출력 + 주기적으로 `commit()` 수행

다음 문서에서 “내가 제대로 확인했는지” 체크리스트로 마무리합니다.

