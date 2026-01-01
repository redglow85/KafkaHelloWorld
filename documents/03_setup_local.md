# 03. 로컬에서 Kafka 설치/실행하기 (가장 쉬운 방법)

이 프로젝트는 **Docker Compose**로 Kafka를 실행합니다. (Zookeeper 없이 KRaft 모드)

## 준비물

- Rancher Desktop
- 터미널

중요:
- 이 프로젝트의 명령어는 `docker compose`, `docker exec`를 사용합니다.
- 그래서 Rancher Desktop에서 **dockerd(moby) 모드**로 실행하는 것을 권장합니다.
  - (containerd 모드만 쓰는 경우에는 `docker` 대신 `nerdctl` 명령으로 바꿔야 합니다)

### (참고) containerd 모드(nerdctl)로 쓰고 있다면?

이 프로젝트는 기본적으로 `docker` 명령을 씁니다. containerd 모드에서는 아래처럼 “치환”이 필요합니다.

| 하고 싶은 일 | dockerd(moby) | containerd(nerdctl) 예시 |
|---|---|---|
| 컨테이너 올리기 | `docker compose up -d` | `nerdctl compose up -d` |
| 컨테이너 목록 | `docker compose ps` | `nerdctl compose ps` |
| 로그 보기 | `docker compose logs -f` | `nerdctl compose logs -f` |
| 컨테이너 안에서 명령 실행 | `docker exec -it hello-kafka ...` | `nerdctl exec -it hello-kafka ...` |

## 1) Kafka 실행

프로젝트 루트에서:

```bash
cd /Users/matrix/repositories_private/kafka/KafkaHelloWorld
make up
make ps
```

로그로 정상 기동을 확인:

```bash
make logs
```

참고:
- 이 프로젝트는 Kafka Docker 이미지를 `docker-compose.yml`에서 가져옵니다.
- 만약 이미지가 `not found`로 실패하면, 아래 태그 목록에서 **존재하는 태그**로 바꿔서 다시 실행하세요.
  - 태그 목록: `https://hub.docker.com/r/bitnamilegacy/kafka/tags`

## 2) 토픽 생성(파티션 3개)

```bash
make topic-create
make topic-describe
```

여기서 확인할 것:
- 파티션이 3개인지

## 3) (선택) Python 환경 준비(pyenv 사용자 포함)

이 프로젝트는 `kafka-python-ng`을 사용합니다.
환경에 따라 Python 3.11/3.12가 가장 무난합니다.

```bash
make env
```

원하면 pyenv로 프로젝트 버전을 고정:

```bash
pyenv install 3.12.8
pyenv virtualenv 3.12.8 hello-kafka-3-12-8
pyenv local hello-kafka-3-12-8
make env
```

가상환경 생성 및 설치(권장: pyenv-virtualenv):

```bash
pyenv install 3.12.8
pyenv virtualenv 3.12.8 hello-kafka-3-12-8
pyenv local hello-kafka-3-12-8

python -m pip install -r requirements.txt
python -c "import kafka; print('kafka client OK')"
```

(대안) pyenv-virtualenv를 쓰지 않는다면 `venv`로도 가능합니다:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c "import kafka; print('kafka client OK')"
```

---

## 트러블슈팅(자주 겪는 것)

### A) 9092 포트가 이미 사용 중이에요

증상:
- `bind: address already in use`

해결:
- 다른 앱이 9092를 쓰고 있으면 중지하거나,
- `docker-compose.yml`의 포트를 바꿉니다.
  - 예: `"19092:9092"`로 바꾸면 호스트는 19092로 접속

### B) Docker 이미지 pull 중 credential/keychain 에러가 나요(macOS)

증상 예:
- `error getting credentials ... (-50)`

해결 체크리스트:
- Rancher Desktop을 재시작하고 다시 시도
- `docker logout` 후 다시 시도
- Rancher Desktop 설정에서 로그인 상태 확인

### B-2) `docker compose`가 없거나 `docker` 명령이 안 잡혀요(Rancher Desktop)

해결:
- Rancher Desktop에서 **dockerd(moby)** 모드인지 확인합니다.
- 터미널에서 `docker version` / `docker compose version`이 동작하는지 확인합니다.

### C) Kafka가 떴는지 잘 모르겠어요

확인 방법:
- `make ps`에서 `hello-kafka` 컨테이너가 `Up` 상태인지 확인
- `make logs`에서 에러가 반복되지 않는지 확인

---

## 다음 단계

이제 Kafka가 떴다면:
- `documents/04_sample_code_explained.md`를 보고 샘플 코드를 실행해봅니다.

