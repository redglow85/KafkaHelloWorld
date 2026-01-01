# 05. “내가 확인한 것” 데모 체크리스트

이 문서는 실습을 끝낸 뒤, **무엇을 확인했는지** 빠르게 정리하는 체크리스트입니다.
체크한 항목이 많을수록 “Kafka 기본 원리”를 실제로 본 것입니다.

## 1) Kafka가 실행 중이다

- [ ] `make ps`에서 `hello-kafka`가 `Up` 상태다
- [ ] `make logs`에서 에러가 반복되지 않는다

## 2) 토픽/파티션을 내가 만들고 확인했다

- [ ] `make topic-create`를 실행했다
- [ ] `make topic-describe`에서 파티션이 **3개**임을 확인했다

## 3) Producer가 메시지를 보냈고, 파티션/오프셋을 봤다

- [ ] `make produce`를 실행했다
- [ ] 출력에서 `partition=...` 을 봤다
- [ ] 출력에서 `offset=...` 이 증가하는 걸 봤다

## 4) Consumer가 메시지를 읽고, 파티션/오프셋을 봤다

- [ ] `make consume`를 실행했다
- [ ] 출력에서 `partition=... offset=...` 을 봤다

## 5) 컨슈머 그룹/리밸런싱을 실제로 봤다

- [ ] `make consume2`로 같은 그룹 컨슈머를 하나 더 띄웠다
- [ ] 파티션이 두 컨슈머에 나눠서 할당되는 것처럼 보였다(리밸런싱)
- [ ] 컨슈머 하나를 종료(CTRL+C)했을 때, 남은 컨슈머가 파티션을 다시 가져갔다

## 6) 오프셋/레그(lag)를 CLI로 확인했다

- [ ] `make group-describe`를 실행했다
- [ ] `CURRENT-OFFSET`, `LOG-END-OFFSET`, `LAG` 값을 확인했다

## 7) (선택) 같은 key가 같은 파티션으로 가는지 확인했다

- [ ] `python scripts/producer.py --key user-1 --count 10` 을 2번 실행했다
- [ ] 두 번 모두 `partition=` 값이 동일하게 나왔다

---

## “완료” 기준(추천)

아래 4개가 체크되면 “Kafka 기본 원리(입문)”는 충분히 본 겁니다.
- 2) 토픽/파티션 확인
- 3) 프로듀서 partition/offset 확인
- 5) 컨슈머 2개로 리밸런싱 확인
- 6) group describe로 lag/offset 확인

