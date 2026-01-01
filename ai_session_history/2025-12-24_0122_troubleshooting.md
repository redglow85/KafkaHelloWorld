# Troubleshooting — Kafka Local Basics (KafkaHelloWorld)

이번 프로젝트를 로컬에서 돌리면서 실제로 자주 막히는 지점을 모아둔 문서입니다.

---

## 1) `docker compose up`에서 이미지가 `not found`로 실패

증상 예:
- `failed to resolve reference "...:3.7.0": not found`
- `...:latest: not found`

원인:
- 이미지/태그가 실제로 존재하지 않거나, 레거시 저장소로 이동한 경우

해결:
- `docker-compose.yml`의 `image:`를 **존재하는 태그**로 바꿔야 합니다.
- 태그 목록(출처): `https://hub.docker.com/r/bitnamilegacy/kafka/tags`

확인 커맨드:
```bash
docker pull bitnamilegacy/kafka:3.7.0
```

---

## 2) Rancher Desktop에서 `docker`/`docker compose`가 안 되거나 소켓 권한 문제

증상 예:
- `permission denied while trying to connect to the docker API at .../.rd/docker.sock`

원인:
- Rancher Desktop의 런타임/컨텍스트/권한 문제(특히 containerd 모드)

해결:
- 가능하면 Rancher Desktop을 **dockerd(moby) 모드**로 사용합니다.
- containerd 모드라면 `docker` 대신 `nerdctl`을 사용합니다(치환표는 `documents/03_setup_local.md` 참고).

확인 커맨드:
```bash
docker version
docker compose version
docker context show
```

---

## 3) Python에서 `ModuleNotFoundError: No module named 'kafka'`

원인:
- 현재 선택된 Python(특히 pyenv-virtualenv)에 의존성이 설치되지 않음

해결:
- 프로젝트 로컬 virtualenv를 고정하고 설치합니다.

```bash
cd /Users/matrix/repositories_private/kafka/KafkaHelloWorld
pyenv local hello-kafka-3-12-8
python -m pip install -r requirements.txt
python -c "import kafka; print('kafka client OK')"
```

---

## 4) Python에서 `kafka.vendor.six.moves` 관련 오류

증상 예:
- `ModuleNotFoundError: No module named 'kafka.vendor.six.moves'`

원인:
- `kafka-python` 패키지가 환경(Python 3.12/최근 pip 등)에서 깨지는 케이스

해결:
- 이 프로젝트는 `kafka-python-ng`로 교체해서 해결했습니다.
  - `requirements.txt` 참고

---

## 5) `make produce`가 “랜덤처럼” 보이는 이유

원인:
- `make produce`는 `--key`를 주지 않아 `key=None`으로 전송됩니다.
- key가 없으면 프로듀서가 파티션을 분산(라운드로빈/스티키 등)시켜 “랜덤처럼” 보일 수 있습니다.

해결(키 테스트):
```bash
python scripts/producer.py --key user-1 --count 20
```

---

## 6) “consume vs consume2 중 어디로 가는지” 헷갈릴 때

정답:
- 메시지는 **key가 아니라 파티션** 기준으로 컨슈머에 전달됩니다.
- `make group-describe` 출력에서 파티션이 어느 `CONSUMER-ID`에 할당됐는지 확인 가능합니다.

```bash
make group-describe
```


