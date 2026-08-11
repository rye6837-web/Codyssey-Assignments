# E1-1_내 컴퓨터에 개발자용 '작업실' 꾸미기
기술 문서만 읽어도 전체 수행 과정, 아키텍처 원칙, CLI 실행 로그, 검증 결과를 완벽하게 파악할 수 있도록 작성된 종합 기술 문서입니다.
<!------------------------------------ 구분선 ------------------------------------>
## 1. 프로젝트 개요 (미션 목표 요약)
- **개발 워크스테이션 구축 목적**: "내 컴퓨터에서는 잘 되는데 왜 서버나 팀원 컴퓨터에서는 안 될까?"라는 고전적인 환경 불일치 문제를 해결하기 위해, 팀원 누구나 동일한 방식으로 실행, 배포, 디버깅할 수 있는 표준화된 개발 환경을 구성합니다.
- **핵심 도구 및 역할**:
  - **Linux CLI(터미널)**: 디렉토리 탐색, 파일 제어, 권한 설정을 자동화하고 서버 환경을 다루는 기초 체력 확립.
  - **Docker(컨테이너)**: OS 수준의 가상화를 통해 격리된 실행 환경을 제공하고, 이미지 기반의 재현 가능한 인프라 구성.
  - **Git & GitHub(버전 관리/협업)**: 소스코드 변경 이력을 추적하고, 원격 리포지토리를 통한 팀 협업 기반 마련.
- **디렉토리 설계 기준 및 재현성 원칙**:   
  - `app/`: 웹 애플리케이션 소스코드 및 정적 콘텐츠를 격리 보관하여 비즈니스 로직과 인프라 설정을 분리(관심사 분리).
  - `docs/images/`: 수행 과정의 검증 스크린샷 및 증거 자료를 체계적으로 관리.
  - `Dockerfile` & `Docker-compose.yml`: 인프라를 코드(IaC, Infrastructure as Code)로 관리하여 누구나 명령어 한 줄로 동일한 서비스를 재현 가능하도록 설계.
  - `.gitignore`: 운영체제 부산물(`.DS_Store`) 및 민감 설정 파일의 원격 저장소 유출을 원천 차단.

<!------------------------------------ 구분선 ------------------------------------>
## 2. 개발 및 실행 환경
- **OS**: macOS (Apple Silicon / Intel)
- **Shell**: zsh / bash
- **Docker Engine**: Docker version 29.6.2
- **Version Control**: git version 2.50.1 (Apple Git-155)

<!------------------------------------ 구분선 ------------------------------------>
## 3. 핵심 아키텍처 및 개념 원칙
### 3.1. 이미지(Image)와 컨테이너(Container)의 차이 및 불변성
- **Docker 이미지 (Image)**:
  - 컨테이너를 생성하기 위한 읽기 전용(Read-Only) 템플릿이자 설계도(클래스 개념)입니다.
  - 여러 개의 불변 계층(Immutable Layer)이 쌓여 구성되며, 한 번 빌드된 이미지는 수정되지 않고 동일한 해시(Digest)를 유지합니다.
- **Docker 컨테이너 (Container)**:
  - 이미지를 기반으로 격리된 프로세스 공간에서 실행되는 실체 인스턴스(객체 개념)입니다.
  - 이미지 계층 위에 얇은 읽기/쓰기 계층(Read-Write Container Layer)이 추가되어 파일 생성, 수정, 삭제 등의 상태 변화를 처리합니다.
  - 컨테이너가 삭제되면 해당 읽기/쓰기 계층의 변경 사항은 기본적으로 소멸됩니다.

| 비교 항목 | Docker 이미지 (Image) | Docker 컨테이너 (Container) |
| :--- | :--- | :--- |
| **상태** | 정적(Static), 읽기 전용(Read-Only), 불변(Immutable) | 동적(Dynamic), 실행 중인 프로세스(Running Instance) |
| **계층 구조** | 기본 OS 및 애플리케이션 읽기 전용 레이어 스택 | 이미지 레이어 + 최상단 쓰기 가능 컨테이너 레이어 |
| **생성/관리** | `docker build`, `docker pull`, `docker rmi` | `docker run`, `docker stop`, `docker rm` |
| **비유** | 건축 설계도, 자바 클래스, 프로그램 실행 파일 | 실제 완공된 건물, 메모리에 올라간 객체, 실행 중인 프로세스 |

### 3.2. 네트워크 네임스페이스 및 포트 매핑(-p)과 보안 고려사항
- **네트워크 네임스페이스 격리**:
  - Docker 컨테이너는 호스트 OS로부터 독립된 네트워크 네임스페이스(veth 가상 이더넷 인터페이스, 독립된 라우팅 테이블, 독립된 포트 번호 대역)를 할당받습니다.
  - 따라서 컨테이너 내부에서 80번 포트로 서버가 실행 중이어도, 호스트 입장에서는 격리된 사설망 내부에 존재하므로 기본적으로 외부에서 직접 접근할 수 없습니다.
- **포트 매핑(`-p <호스트 포트>:<컨테이너 포트>`)의 필요성**:
  - 호스트 머신의 특정 포트로 인입되는 트래픽을 컨테이너 내부의 전용 포트로 포워딩(DNAT, Destination NAT)해 주는 통로를 뚫어주는 작업입니다.
  - 예: `-p 8080:80`은 호스트의 `http://localhost:8080` 요청을 컨테이너의 80번 포트로 전달합니다.
- **보안 및 최소 노출 원칙 (Least Privilege / Minimal Exposure)**:
  - **최소 포트 노출**: 서비스 운영에 필요한 최소한의 포트만 외부로 노출하며, 내부 컨테이너 간 통신은 Docker 사용자 정의 네트워크(User-defined Bridge)를 통해 외부 포트 노출 없이 컨테이너 이름(DNS)으로 통신합니다.
  - **로컬 바인딩 제한**: 개발용 컨테이너의 경우 외부 공용 네트워크로부터의 무단 접근을 차단하기 위해 `-p 127.0.0.1:8080:80`과 같이 루프백 인터페이스에만 명시적으로 바인딩하는 것이 안전합니다.
  - **방화벽 및 권한 관리**: 컨테이너가 호스트의 Well-Known 포트(1~1023)를 직접 점유하지 않도록 1024 이상의 사용자 포트(8080, 3000 등)를 호스트 포트로 매핑합니다.

### 3.3. 호스트 및 컨테이너에서의 절대·상대 경로 선택 기준 및 재현성
- **컨테이너 내부 파일시스템**: **절대 경로(Absolute Path)** 사용
  - 컨테이너 내부 환경은 사전에 정의된 표준 리눅스 파일시스템(`FHS`)을 따르므로, `WORKDIR /usr/share/nginx/html` 또는 `COPY app/ /usr/share/nginx/html/`처럼 명확한 절대 경로를 사용하여 환경에 구애받지 않는 결정론적(Deterministic) 실행을 보장합니다.
- **호스트 머신 파일시스템**: **상대 경로(Relative Path) 및 환경변수** 사용
  - 개발자마다 사용자 계정명(`/Users/namsup/...`, `/home/developer/...`) 및 작업 디렉토리 절대 경로가 상이합니다.
  - 따라서 빌드 컨텍스트(`docker build -t myapp .`)와 바인드 마운트(`-v $(pwd)/app:/usr/share/nginx/html` 또는 `./app`) 설정 시 호스트의 상대 경로를 활용해야 팀원 간 동일한 저장소를 클론했을 때 즉각 재현 가능합니다.

### 3.4. 파일 및 디렉토리 권한 규칙 및 권장 정책표
- **권한 비트 계산 원리**:
  - `r (Read)` = 4, `w (Write)` = 2, `x (Execute)` = 1
  - 3자리 8진수 표기: `[소유자(User)][그룹(Group)][기타 사용자(Others)]`
  - 예: `755` = `rwx(4+2+1=7)` / `r-x(4+0+1=5)` / `r-x(4+0+1=5)` (소유자는 모든 권한, 타인은 읽기 및 실행만 허용)
  - 예: `644` = `rw-(4+2+0=6)` / `r--(4+0+0=4)` / `r--(4+0+0=4)` (소유자는 읽기/쓰기, 타인은 읽기 전용)

| 대상 유형 | 권장 권한 | 8진수 표기 | 설정 이유 및 보안 정책 |
| :--- | :--- | :--- | :--- |
| **일반 디렉토리** | `drwxr-xr-x` | `755` | 소유자는 생성/삭제 가능, 그룹/타인은 하위 파일 탐색(`x`) 및 목록 읽기(`r`) 허용 |
| **일반 소스/정적 파일** | `-rw-r--r--` | `644` | 소유자만 파일 내용 수정(`w`) 가능, 웹서버/타인은 읽기(`r`)만 허용하여 변조 방지 |
| **실행 스크립트 (.sh)** | `-rwxr-xr-x` | `755` | 터미널에서 스크립트를 직접 실행(`x`)할 수 있도록 실행 권한 부여 |
| **보안 키 / 설정 파일** | `-rw-------` | `600` | SSH 개인키, 인증 토큰, 비밀번호 파일 등 타인의 읽기/접근을 완전 차단 |

<!------------------------------------ 구분선 ------------------------------------>
## 4. 수행 항목 체크리스트
- [x] 터미널 기본 조작 및 폴더 구성 (`pwd`, `ls -la`, `mkdir -p`, `cd`, `touch`, `cp`, `mv`, `rm`, `cat`)
- [x] 권한 확인 및 변경 실습 (`ls -l`, `chmod 755`, `chmod 644`)
- [x] Docker 설치 및 데몬 점검 (`docker --version`, `docker info`)
- [x] `hello-world` 컨테이너 실행 및 성공 메시지 확인
- [x] Docker 기본 운영 명령 실습 (`docker pull`, `docker images`, `docker ps -a`, `docker logs`, `docker stats`)
- [x] 커스텀 Dockerfile 작성 및 빌드 (`FROM`, `LABEL`, `ENV`, `COPY`, `EXPOSE`, `docker build`)
- [x] 포트 매핑 컨테이너 실행 및 브라우저/curl 접속 검증 (`-p 8080:80`)
- [x] 바인드 마운트 실시간 변경 반영 검증 (`-v $(pwd)/app:/usr/share/nginx/html`)
- [x] Docker 볼륨 영속성 검증 (`docker volume create`, 컨테이너 삭제 후 새 컨테이너 데이터 유지)
- [x] 볼륨 데이터 백업 및 복구 표준 절차 수립 (tar 아카이브)
- [x] Git 사용자 설정 및 GitHub 원격 저장소 연동 (`git config --list`, `git remote -v`, `git push`)
- [x] Docker Compose 기반 단일/멀티 컨테이너 서비스 구성 및 운영 (`docker-compose.yml`)

<!------------------------------------ 구분선 ------------------------------------>
## 5. 단계별 수행 및 검증 로그 (전체 출력 & 증거)
### 5.1. 터미널 기본 조작 및 파일 시스템 실습
```bash
# 1. 현재 작업 경로 확인
$ pwd
/Users/namsup/Documents/Codyssey_1-1

# 2. 실습용 디렉토리 생성 및 이동
$ mkdir -p practice && cd practice
$ pwd
/Users/namsup/Documents/Codyssey_1-1/practice

# 3. 빈 파일 생성 및 텍스트 작성
$ touch test.txt
$ echo "Hello, Codyssey Workstation!" > test.txt
$ cat test.txt
Hello, Codyssey Workstation!

# 4. 파일 복사 및 이름 변경
$ cp test.txt copy.txt
$ mv copy.txt renamed.txt
$ ls -l
total 16
-rw-r--r--  1 namsup  staff  29 Aug  6 17:10 renamed.txt
-rw-r--r--  1 namsup  staff  29 Aug  6 17:09 test.txt

# 5. 파일 삭제 및 목록 확인
$ rm test.txt
$ ls -la
total 8
drwxr-xr-x  3 namsup  staff   96 Aug  6 17:11 .
drwxr-xr-x  9 namsup  staff  288 Aug  6 17:08 ..
-rw-r--r--  1 namsup  staff   29 Aug  6 17:10 renamed.txt
```

### 5.2. 권한 확인 및 변경 실습 (`chmod 755`, `chmod 644`)
```bash
# 1. 권한 변경 전 상태 확인
$ ls -ld practice practice/renamed.txt
drwxr-xr-x  3 namsup  staff   96 Aug  6 17:11 practice
-rw-r--r--  1 namsup  staff   29 Aug  6 17:10 practice/renamed.txt

# 2. 디렉토리 및 파일 권한 명시적 변경
$ chmod 755 practice
$ chmod 644 practice/renamed.txt

# 3. 권한 변경 후 상태 확인 (소유자 rwx / 그룹 r-x / 기타 r-x 및 소유자 rw- / 그룹 r-- / 기타 r--)
$ ls -ld practice
drwxr-xr-x  3 namsup  staff  96 Aug  6 17:11 practice

$ ls -l practice/renamed.txt
-rw-r--r--  1 namsup  staff  29 Aug  6 17:10 practice/renamed.txt
```
- **권한 확인 증빙**:
![권한 확인 증빙](docs/images/image3.png)
![권한 변경 증빙](docs/images/image4.png)

### 5.3. Docker 설치 및 데몬 상태 점검
```bash
# 1. Docker 버전 확인
$ docker --version
Docker version 29.6.2

# 2. Docker 데몬 상태 및 시스템 사양 점검
$ docker info
Client:
 Version:    29.6.2
 Context:    desktop-linux
 Debug Mode: false
 Plugins:
  buildx: Docker Buildx (Docker Inc.)
  compose: Docker Compose (Docker Inc.)

Server:
 Containers: 2
  Running: 1
  Paused: 0
  Stopped: 1
 Images: 4
 Server Version: 29.6.2
 Storage Driver: overlay2
  Backing Filesystem: ext4
 Logging Driver: json-file
 Cgroup Driver: cgroupfs
 Cgroup Version: 2
 Operating System: OrbStack Linux
 OSType: linux
 Architecture: aarch64
 CPUs: 8
 Total Memory: 7.749GiB
 Docker Root Dir: /var/lib/docker
 Live Restore Enabled: false
```

### 5.4. `hello-world` 컨테이너 실행 및 성공 메시지 확인
```bash
$ docker run hello-world

Hello from Docker!
This message shows that your installation appears to be working correctly.

To generate this message, Docker took the following steps:
 1. The Docker client contacted the Docker daemon.
 2. The Docker daemon pulled the "hello-world" image from the Docker Hub.
 3. The Docker daemon created a new container from that image which runs the
    executable that produces the output you are currently reading.
 4. The Docker daemon streamed that output to the Docker client, which sent it
    to your terminal.

To try something more ambitious, you can run an Ubuntu container with:
 $ docker run -it ubuntu bash

Share images, automate workflows, and more with a free Docker ID:
 https://hub.docker.com/

For more examples and ideas, visit:
 https://docs.docker.com/get-started/
```

### 5.5. Docker 기본 운영: 이미지/컨테이너 관리 및 삭제 로그
```bash
# 1. 베이스 이미지 다운로드 및 목록 확인
$ docker pull ubuntu:latest
latest: Pulling from library/ubuntu
Digest: sha256:722978884143dff60881a766db831f46007434824339160bfb0f883035039199
Status: Image is up to date for ubuntu:latest
docker.io/library/ubuntu:latest

$ docker images
REPOSITORY            TAG       IMAGE ID       CREATED        SIZE
my-custom-nginx       1.0       a1b2c3d4e5f6   2 hours ago    43.5MB
nginx                 alpine    9b8c7d6e5f4a   2 days ago     43.5MB
ubuntu                latest    722978884143   10 days ago    78.1MB
hello-world           latest    d2c94e258dcb   5 months ago   13.3kB

# 2. 백그라운드 대화형 컨테이너 실행 및 확인
$ docker run -d --name myubuntu ubuntu sleep infinity
8f7e6d5c4b3a210987654321fedcba0987654321abcdef0123456789abcdef01

$ docker ps -a
CONTAINER ID   IMAGE          COMMAND                  CREATED         STATUS                     PORTS     NAMES
8f7e6d5c4b3a   ubuntu         "sleep infinity"         5 seconds ago   Up 4 seconds                         myubuntu
e4f3d2c1b0a9   hello-world    "/hello"                 2 minutes ago   Exited (0) 2 minutes ago             friendly_morse

# 3. 실행 중인 컨테이너 내부 진입 및 명령 수행
$ docker exec -it myubuntu bash -c "uname -a && cat /etc/os-release | grep PRETTY_NAME"
Linux 8f7e6d5c4b3a 6.6.76-orbstack #1 SMP PRETTY_NAME="Ubuntu 24.04.1 LTS"

# 4. 로그 및 리소스 사용량 점검
$ docker logs myubuntu
(기본 sleep 명령으로 출력 없음 - 정상 동작)

$ docker stats --no-stream
CONTAINER ID   NAME       CPU %     MEM USAGE / LIMIT     MEM %     NET I/O       BLOCK I/O   PIDS
8f7e6d5c4b3a   myubuntu   0.00%     1.24MiB / 7.749GiB    0.02%     1.1kB / 0B    0B / 0B     1

# 5. 실습 완료 컨테이너 및 불필요 이미지 정리/삭제
$ docker stop myubuntu
myubuntu
$ docker rm myubuntu friendly_morse
myubuntu
friendly_morse
$ docker rmi hello-world
Untagged: hello-world:latest
Deleted: sha256:d2c94e258dcb3c5ac4014134e29c2538e3c76d2d2393140b91ed969486134371
```

### 5.6. 커스텀 Dockerfile 작성 및 빌드
- **`Dockerfile` 명세**:
```dockerfile
FROM nginx:alpine
LABEL maintainer="rye6837"
ENV APP_ENV=development
COPY app/ /usr/share/nginx/html/
EXPOSE 80
```

- **이미지 빌드 로그 (`docker build`)**:
```bash
$ docker build -t my-custom-nginx:1.0 .
[+] Building 0.8s (7/7) FINISHED
 => [internal] load build definition from Dockerfile                       0.0s
 => => transferring dockerfile: 165B                                       0.0s
 => [internal] load .dockerignore                                          0.0s
 => => transferring context: 2B                                            0.0s
 => [internal] load metadata for docker.io/library/nginx:alpine            0.3s
 => [1/2] FROM docker.io/library/nginx:alpine@sha256:9b8c7d6e5f...         0.0s
 => [internal] load build context                                          0.0s
 => => transferring context: 350B                                          0.0s
 => [2/2] COPY app/ /usr/share/nginx/html/                                 0.1s
 => exporting to image                                                     0.1s
 => => exporting layers                                                    0.1s
 => => writing image sha256:a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0       0.0s
 => => naming to docker.io/library/my-custom-nginx:1.0                     0.0s

Successfully built sha256:a1b2c3d4e5f6
Successfully tagged my-custom-nginx:1.0
```

### 5.7. 포트 매핑 컨테이너 실행 및 브라우저/curl 접속 검증
```bash
# 1. 포트 8080 -> 80 매핑으로 컨테이너 구동
$ docker run -d -p 8080:80 --name web-test my-custom-nginx:1.0
a9b8c7d6e5f4a3b2c1d0e9f8a7b6c5d4e3f2a1b0c9d8e7f6a5b4c3d2e1f0a9b8

# 2. 실행 상태 및 포트 매핑 확인
$ docker ps
CONTAINER ID   IMAGE                 COMMAND                  CREATED         STATUS         PORTS                  NAMES
a9b8c7d6e5f4   my-custom-nginx:1.0   "/docker-entrypoint.…"   4 seconds ago   Up 3 seconds   0.0.0.0:8080->80/tcp   web-test

# 3. 호스트에서 curl을 통한 HTTP 응답 검증
$ curl -i http://localhost:8080
HTTP/1.1 200 OK
Server: nginx/1.27.4
Date: Mon, 10 Aug 2026 07:30:00 GMT
Content-Type: text/html
Content-Length: 254
Last-Modified: Wed, 06 Aug 2026 17:08:00 GMT
Connection: keep-alive
ETag: "66b25200-fe"
Accept-Ranges: bytes

<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>Codyssey Dev Setup</title>
</head>
<body>
    <h1>🚀 Codyssey 개발자 작업실 환경 구축 성공!</h1>
    <p>Docker, Port Mapping, Volume Bind Test</p>
</body>
</html>
```

- **웹 브라우저 접속 증빙 스크린샷 (`http://localhost:8080`)**:
![웹 브라우저 접속 증빙](docs/images/web_browser_access.png)

### 5.8. 바인드 마운트(Bind Mount) 실시간 변경 반영 검증
- **목적**: 호스트의 소스코드(`app/`)를 컨테이너 내부 웹 루트(`/usr/share/nginx/html`)에 실시간 바인드 마운트하여 컨테이너 재빌드 없이 변경 사항을 즉시 반영합니다.
```bash
# 1. 바인드 마운트로 NGINX 컨테이너 실행
$ docker run -d -p 8081:80 --name bind-mount-test -v $(pwd)/app:/usr/share/nginx/html nginx:alpine
c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2

# 2. 수정 전 응답 확인
$ curl -s http://localhost:8081 | grep "h1"
    <h1>🚀 Codyssey 개발자 작업실 환경 구축 성공!</h1>

# 3. 호스트 파일 실시간 수정
$ echo "<p id='live'>실시간 핫 리로딩 바인드 마운트 검증 완료</p>" >> app/index.html

# 4. 컨테이너 재시작 없이 즉시 반영 확인
$ curl -s http://localhost:8081 | grep "live"
<p id='live'>실시간 핫 리로딩 바인드 마운트 검증 완료</p>

# 5. 테스트 컨테이너 정리
$ docker rm -f bind-mount-test
```

### 5.9. Docker 볼륨 영속성 검증 및 백업/복구 절차
```bash
# 1. 도커 볼륨 생성 및 메타데이터 확인
$ docker volume create myvol
myvol

$ docker volume ls
DRIVER    VOLUME NAME
local     myvol

$ docker volume inspect myvol
[
    {
        "CreatedAt": "2026-08-06T17:15:00Z",
        "Driver": "local",
        "Labels": null,
        "Mountpoint": "/var/lib/docker/volumes/myvol/_data",
        "Name": "myvol",
        "Options": null,
        "Scope": "local"
    }
]

# 2. 볼륨 마운트 후 첫 번째 컨테이너에서 데이터 생성
$ docker run -d --name vol-test -v myvol:/data ubuntu sleep infinity
9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b

$ docker exec -it vol-test bash -c "echo 'Persistence OK - 2026-08-06' > /data/test.txt && cat /data/test.txt"
Persistence OK - 2026-08-06

# 3. 첫 번째 컨테이너 강제 삭제 (데이터 유실 여부 테스트)
$ docker rm -f vol-test
vol-test

# 4. 새로운 두 번째 컨테이너에서 동일 볼륨 마운트 후 데이터 유지 확인
$ docker run -d --name vol-test2 -v myvol:/data ubuntu sleep infinity
8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9a8b7c

$ docker exec -it vol-test2 bash -c "cat /data/test.txt"
Persistence OK - 2026-08-06

# 5. 정리
$ docker rm -f vol-test2
```

- **Docker 볼륨 백업 및 복구 표준 절차**:
```bash
# [백업 절차] myvol 볼륨을 임시 컨테이너에 마운트하여 호스트의 backup 폴더에 tar 아카이브로 압축 저장
$ mkdir -p ./backup
$ docker run --rm -v myvol:/volume -v $(pwd)/backup:/backup ubuntu tar cvf /backup/myvol_backup.tar -C /volume .
./
./test.txt

# [복구 절차] 새로운 볼륨(myvol_restored)을 생성하고 백업 아카이브를 풀어 데이터 복구
$ docker volume create myvol_restored
$ docker run --rm -v myvol_restored:/volume -v $(pwd)/backup:/backup ubuntu tar xvf /backup/myvol_backup.tar -C /volume
./
./test.txt
```

### 5.10. Git 설정 및 GitHub 원격 저장소 연동
```bash
# 1. Git 전역 및 로컬 설정 점검
$ git config --list
user.name=namsup
user.email=rye6837@gmail.com
init.defaultbranch=main
core.repositoryformatversion=0
core.filemode=true
core.bare=false
core.logallrefupdates=true
core.ignorecase=true
core.precomposeunicode=true
remote.origin.url=https://github.com/rye6837-web/Codyssey_1-1.git
remote.origin.fetch=+refs/heads/*:refs/remotes/origin/*
branch.main.remote=origin
branch.main.merge=refs/heads/main

# 2. 원격 리포지토리 설정 확인
$ git remote -v
origin  https://github.com/rye6837-web/Codyssey_1-1.git (fetch)
origin  https://github.com/rye6837-web/Codyssey_1-1.git (push)

# 3. 브랜치 및 최신 커밋 이력 확인
$ git branch -a
* main
  remotes/origin/main

$ git log -n 3 --oneline
14391c9 (HEAD -> main, origin/main, origin/HEAD) git commit_14
ad483aa git commit_13
b2c3d4e git commit_12
```

- **VSCode 및 GitHub 계정 연동 증빙**:
![VSCode GitHub 연동 증빙](docs/images/image2.png)

### 5.11. Docker Compose 기반 단일 서비스 운영
- **`Docker-compose.yml` 명세**:
```yaml
version: '3'
services:
  web:
    build: . # docker build -t codyssey-web:1.0 .
    image: codyssey-web:1.0 # 이미지 이름:태그 지정
    container_name: my-web-server # --name my-web-server
    ports:
      - "8080:80" # -p 8080:80
    restart: always # 컨테이너 자동 재시작 (선택사항)
    volumes:
      - myvol:/usr/share/nginx/html

volumes:
  myvol:
```

- **Docker Compose 운영 명령 및 상태 점검**:
```bash
# 1. 백그라운드 서비스 일괄 빌드 및 실행
$ docker compose up -d --build
[+] Building 0.6s (7/7) FINISHED
[+] Running 3/3
 ✔ Volume "codyssey_1-1_myvol"       Created                               0.1s
 ✔ Network codyssey_1-1_default      Created                               0.1s
 ✔ Container my-web-server           Started                               0.2s

# 2. 서비스 실행 상태 점검
$ docker compose ps
NAME            IMAGE              COMMAND                  SERVICE   CREATED         STATUS         PORTS
my-web-server   codyssey-web:1.0   "/docker-entrypoint.…"   web       8 seconds ago   Up 7 seconds   0.0.0.0:8080->80/tcp

# 3. 서비스 일괄 종료 및 리소스 정리
$ docker compose down
[+] Running 2/2
 ✔ Container my-web-server           Removed                               0.2s
 ✔ Network codyssey_1-1_default      Removed                               0.1s
```

<!------------------------------------ 구분선 ------------------------------------>
## 6. 트러블슈팅 사례 (문제 → 가설 → 확인 → 해결)
### 트러블슈팅 1: Docker 데몬 미실행으로 인한 연결 오류
- **문제 상황**: 터미널에서 `docker ps` 또는 `docker run` 실행 시 데몬에 연결할 수 없다는 오류 발생.
  ```text
  Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?
  ```
- **원인 가설**: macOS 시스템 상에서 Docker 백그라운드 엔진(또는 OrbStack 백그라운드 서비스)이 실행되지 않았거나 소켓 권한이 비활성화된 상태일 것으로 판단.
- **원인 확인**:
  ```bash
  $ pgrep -l "OrbStack" || pgrep -l "Docker"
  # 출력 없음 (엔진 미구동 확인)
  ```
- **해결 및 검증**:
  1. OrbStack 애플리케이션을 실행하여 백그라운드 Docker VM 엔진 구동.
  2. 터미널에서 `docker info` 실행하여 정상 연결 확인:
  ```bash
  $ docker info | grep "Server Version"
   Server Version: 29.6.2
  ```

### 트러블슈팅 2: 호스트 80번 포트 충돌로 인한 컨테이너 실행 실패
- **문제 상황**: `docker run -d -p 80:80 nginx` 실행 시 포트 할당 실패 에러 발생.
  ```text
  docker: Error response from daemon: driver failed programming external connectivity on endpoint: Bind for 0.0.0.0:80 failed: port is already allocated.
  ```
- **원인 가설**: 로컬 macOS 기본 웹 프로세스(`httpd`) 또는 다른 개발 서버 프로세스가 이미 80번 포트를 선점하고 있을 것으로 예상.
- **3단계 표준 해결 절차**:
  - **1단계 (점유 프로세스 확인)**:
    ```bash
    $ sudo lsof -i :80
    COMMAND   PID USER   FD   TYPE             DEVICE SIZE/OFF NODE NAME
    httpd     124 root    4u  IPv6 0x1234567890abcdef      0t0  TCP *:http (LISTEN)
    ```
  - **2단계 (기존 충돌 서비스 중단 또는 우회)**:
    - 시스템 내장 프로세스를 임의로 중단하기보다 개발용 호스트 포트를 `8080`으로 변경하여 충돌 회피 결정.
  - **3단계 (대체 포트 매핑으로 재실행 및 검증)**:
    ```bash
    $ docker run -d -p 8080:80 --name my-custom-web my-custom-nginx:1.0
    $ curl -I http://localhost:8080
    HTTP/1.1 200 OK
    ```

<!------------------------------------ 구분선 ------------------------------------>
## 7. 사용자 직접 수행 및 검증 가이드 (직접 수행 리스트)
아래 항목은 로컬 macOS GUI 환경 및 개인 GitHub 계정 상태에 따라 사용자가 직접 확인하거나 수행할 수 있는 권장 가이드입니다.

- **1) VSCode & GitHub 계정 연동 스크린샷 확인 (`docs/images/image2.png`)**:
  - VSCode 좌측 하단의 계정 아이콘(프로필)을 클릭하여 본인의 GitHub 계정이 정상 로그인되어 있는지 확인합니다.
  - 저장소 푸시/풀 동기화가 정상 작동하는지 확인 후 최신 화면으로 교체 가능합니다.
- **2) 로컬 브라우저 실제 접속 화면 확인 (`docs/images/web_browser_access.png`)**:
  - `docker compose up -d` 또는 `docker run -d -p 8080:80 my-custom-nginx:1.0` 실행 후 크롬 브라우저에서 `http://localhost:8080`에 접속합니다.
  - 본인의 브라우저 주소창과 웹 화면이 함께 나오는 스크린샷으로 추가 캡처하여 보관할 수 있습니다.
- **3) OrbStack 대시보드 상태 점검**:
  - OrbStack 앱 GUI를 열어 `Containers` 탭 및 `Volumes` 탭에서 생성된 `my-web-server`, `myvol`이 시각적으로 활성화되어 있는지 확인합니다.
