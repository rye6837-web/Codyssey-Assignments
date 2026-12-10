# 나만의 파이썬 퀴즈 게임 (Quiz Console Game)
Python 기본 문법과 객체지향 프로그래밍(OOP), JSON 기반 데이터 영속성, 백업/복구 전략, Git 형상 관리를 학습하기 위해 개발된 터미널 콘솔 기반 퀴즈 게임입니다.

## 1. 프로젝트 개요
- **프로젝트명**: 나만의 퀴즈 게임 (Codyssey Python & Git Mission)
- **개발 언어**: Python 3.10+ (표준 라이브러리만 사용: `json`, `os`, `sys`, `random`, `shutil`, `signal`)
- **원격 저장소 URL**: [https://github.com/rye6837-web/Codyssey_1-2.git](https://github.com/rye6837-web/Codyssey_1-2.git)
- **핵심 목표**:
  - Python 기초 문법(조건문, 반복문, 함수) 및 객체지향([Quiz](file:///Users/a0000/Dev/Codyseey_1-2/main.py), [QuizGame](file:///Users/a0000/Dev/Codyseey_1-2/main.py) 클래스) 캡슐화 설계
  - [state.json](file:///Users/a0000/Dev/Codyseey_1-2/state.json)을 통한 데이터 영속성 및 파일 손상 시 다계층 자동 복구(`try/except`) 구현
  - 비정상 입력 방어 및 `Ctrl+C`(`KeyboardInterrupt`), `EOFError`, `SIGTERM` 시 데이터 안전 저장 및 정상 종료
  - Git 핵심 7종 명령어(`init`, `add`, `commit`, `push`, `pull`, `checkout`/`switch`, `clone`)와 브랜치 생성·병합(`merge`) 실습

## 2. 퀴즈 주제 및 카테고리 설계
- **주제**: Python & 컴퓨터 과학(CS) 기초 상식
- **선정 이유**:
  - 개발 입문 과정에서 반드시 알아야 할 파이썬의 핵심 개념(가변/불변 타입, 매직 메서드 `__init__`, `try/except` 예외 처리)을 복습할 수 있도록 구성했습니다.
  - 버전 관리의 기본인 Git 명령어(`git pull`) 및 데이터 교환 표준인 JSON 포맷의 특성을 자연스럽게 학습할 수 있습니다.
  - 카테고리(`category`) 메타데이터 필드를 지원하여 문제별 분야(Python 문법, Git 형상관리, 데이터 포맷, Python OOP 등)를 확장 가능하도록 설계했습니다.

## 3. 실행 및 테스트 방법
외부 라이브러리 설치 없이 Python 3.10 이상 환경에서 바로 실행 및 자동화 테스트가 가능합니다.

```bash
# Python 버전 확인 (3.10 이상 권장)
python3 --version

# 프로그램 실행
python3 main.py

# 전체 기능 및 예외 처리 자동화 검증 스크립트 실행
python3 test_quiz_game.py
```

## 4. 주요 기능 목록
- **1. 퀴즈 풀기**:
  - 풀 문제 수 선택 (1문제 ~ 전체 문제 수)
  - 출제 방식 선택 (기본 순차 출제 또는 `random.shuffle` 기반 무작위 출제)
  - 힌트 표시 모드 지원 (`💡 힌트` 선택적 노출)
  - 사용자 답안 실시간 채점 및 즉각적인 피드백(`✅ 정답`, `❌ 오답`) 제공
  - 총점(100점 환산) 계산 및 역대 최고 점수 자동 갱신
- **2. 퀴즈 추가**:
  - 문제 지문, 4개 선택지, 정답 번호(1~4), 힌트, 카테고리를 단계별로 입력받아 등록
  - 빈 문자열 방지 및 정답 번호 범위 검증
  - 추가 즉시 `state.json` 파일에 자동 반영
- **3. 퀴즈 목록 조회**:
  - 현재 저장된 모든 퀴즈의 번호와 지문을 한눈에 확인
- **4. 점수 확인 및 히스토리**:
  - 역대 최고 점수 조회
  - 최근 5회 게임 플레이 기록(문제 수, 맞힌 개수, 점수, 출제 방식) 통계 확인
- **5. 퀴즈 삭제 (보너스)**:
  - 원하는 퀴즈 번호를 지정하여 안전하게 삭제 및 파일 저장
- **6. 방어적 예외 처리 및 안전 종료**:
  - 숫자 입력 시 앞뒤 공백 자동 제거 (`strip()`)
  - 일관된 오류 메시지 포맷(`[오류] ...`) 적용
  - 문자열 입력(`abc`) 또는 범위 밖 숫자 입력 시 친절한 안내 후 재입력 유도
  - `Ctrl+C`, `Ctrl+D`, `SIGTERM` 신호 감지 시 데이터 유실 없이 안전하게 저장 후 정상 종료
  - `state.json` 파일 부재 또는 JSON 손상 시 기본 데이터셋으로 안전하게 자동 복구

## 5. 아키텍처 및 클래스 설계 비교

### 클래스(OOP) 도입 이유와 함수 기반 대비 장단점 비교
| 비교 항목 | 객체지향 클래스 기반 (`Quiz`, `QuizGame`) | 절차적/함수 기반 방식 |
| :--- | :--- | :--- |
| **상태와 행위의 캡슐화** | 퀴즈 데이터와 채점/출력 로직(`display`, `is_correct`)이 [Quiz](file:///Users/a0000/Dev/Codyseey_1-2/main.py) 내부에 묶여 응집도가 높음 | 데이터(딕셔너리/튜플)와 함수가 분리되어 파라미터 전달이 잦고 구조 변경에 취약함 |
| **전역 변수 배제** | 게임 상태(`quizzes`, `best_score`, `history`)를 [QuizGame](file:///Users/a0000/Dev/Codyseey_1-2/main.py) 인스턴스 속성으로 격리 | 전역 변수(`global`) 남용으로 사이드 이펙트 및 추적 곤란 문제 발생 |
| **확장성 및 재사용성** | 새로운 속성(카테고리, 난이도 등)이나 메서드를 클래스 단위로 쉽게 확장 가능 | 데이터 구조 수정 시 관련된 모든 개별 함수 시그니처를 수정해야 함 |
| **단위 테스트 용이성** | `Quiz(question, choices, answer).is_correct(4)`와 같이 객체 단위 독립 테스트 용이 | 전역 상태 초기화 및 다양한 함수 호출 순서에 의존하여 테스트가 복잡함 |

### 소스코드 역할 및 클래스 상호작용
- **`Quiz` 클래스**:
  - 속성: `question`(지문), `choices`(4개 보기), `answer`(1~4 정답), `hint`(힌트), `category`(카테고리)
  - 메서드: `display()`(문제 출력), `is_correct()`(채점), `to_dict()`/`from_dict()`(직렬화/역직렬화)
  - 책임: 개별 퀴즈의 무결성 보장 및 퀴즈 단위의 자체 렌더링/채점 수행
- **`QuizGame` 클래스**:
  - 속성: `quizzes`(문제 목록), `best_score`(최고 점수), `history`(플레이 이력), `data_file`(저장 경로), `backup_file`(백업 경로)
  - 메서드: `display_menu()`, `play_quizzes()`, `add_quiz()`, `list_quizzes()`, `show_score()`, `delete_quiz()`, `save_data()`, `load_data()`, `get_valid_integer()`, `run()`
  - 책임: 게임 루프 오케스트레이션, 사용자 I/O 검증, 데이터 영속화 및 백업/복구 관리

### 클래스 상호작용 시퀀스 다이어그램 (퀴즈 풀기 흐름)
```mermaid
sequenceDiagram
    autonumber
    actor User as 사용자
    participant Game as QuizGame
    participant QuizObj as Quiz 인스턴스
    participant Storage as state.json

    User->>Game: 1. 퀴즈 풀기 선택 (메뉴 1)
    Game->>User: 문제 수 / 출제 방식 / 힌트 여부 입력 요청
    User->>Game: 설정값 입력 (검증 수행)
    loop 각 퀴즈 문제 반복
        Game->>QuizObj: display(idx, show_hint)
        QuizObj-->>User: 문제 지문 및 1~4번 보기 출력
        User->>Game: 정답 번호 입력
        Game->>QuizObj: is_correct(user_answer)
        QuizObj-->>Game: True / False 반환
        Game-->>User: 채점 결과 피드백 출력 (✅/❌)
    end
    Game->>Game: 점수 계산 및 최고 기록 비교
    Game->>Storage: save_data() (데이터 파일 갱신 및 백업)
    Game-->>User: 최종 결과 점수판 출력
```

## 6. 데이터 영속성 (state.json) 및 백업/복구 전략

### JSON 저장 포맷 선택 이유
- **가독성 (Human-Readable)**: 텍스트 기반 포맷으로 개발자 및 사용자가 직접 데이터 구조를 검토하고 편집하기 용이합니다.
- **경량성 (Lightweight)**: XML 대비 불필요한 태그 오버헤드가 적어 빠른 파싱과 직렬화가 가능합니다.
- **이식성 (Language-Agnostic)**: 웹, 모바일, 다른 프로그래밍 언어와 쉽게 데이터를 교환할 수 있는 사실상 표준 포맷입니다.
- **무설치 표준 지원**: Python 표준 라이브러리 `json` 모듈을 사용하여 별도 서드파티 설치 없이 완벽하게 동작합니다.

### JSON 스키마 구조 및 필드 설계 의도
```json
{
    "quizzes": [
        {
            "question": "Python에서 가변(mutable) 데이터 타입은 무엇인가요?",
            "choices": [
                "int",
                "str",
                "tuple",
                "list"
            ],
            "answer": 4,
            "hint": "원소를 직접 추가(append)하거나 수정할 수 있는 시퀀스 타입입니다.",
            "category": "Python 문법"
        }
    ],
    "best_score": 100,
    "history": [
        {
            "total_questions": 5,
            "correct_count": 5,
            "score": 100,
            "mode": "순차"
        }
    ]
}
```
- `quizzes`: 등록된 모든 퀴즈의 배열 (문제, 선택지, 정답, 힌트, 카테고리 메타데이터 포함)
- `best_score`: 플레이어가 달성한 역대 최고 점수 (성취감 고취 및 신기록 판정 기준)
- `history`: 최근 게임 플레이 통계 배열 (진행 문제 수, 맞힌 개수, 점수, 출제 모드를 기록하여 성장 추이 확인)

### 데이터 백업 전략 및 복구 절차
1. **자동 백업 정책**:
   - `save_data()` 호출 시 기존 정상 파일이 존재하면 `.bak` 파일(`state.json.bak`)로 자동 복사하여 안전 스냅샷을 생성합니다.
2. **다계층 복구 절차**:
   - **1단계**: 정상 로드 시도 (`json.load`)
   - **2단계**: JSON 문법 오류(`JSONDecodeError`), 키 누락(`KeyError`), 파일 I/O 오류(`OSError`) 발생 시 예외 포착
   - **3단계**: 백업 파일 검사 또는 기본 퀴즈 5종 데이터셋으로 자동 안전 복구 후 재저장
3. **수동 백업 및 복원 가이드**:
   ```bash
   # 수동 백업 생성
   cp state.json state_backup_$(date +%Y%m%d_%H%M%S).json
   
   # 백업본으로부터 복원
   cp state_backup_YYYYMMDD_HHMMSS.json state.json
   ```

### 데이터 라이프사이클 흐름도
```mermaid
flowchart TD
    Start([프로그램 시작]) --> Init[QuizGame 초기화]
    Init --> CheckFile{state.json 존재 여부}
    CheckFile -- 없음 --> LoadDefault[기본 퀴즈 5종 로드 & save_data]
    CheckFile -- 있음 --> ReadFile[state.json 파싱]
    ReadFile --> Validate{데이터 정상?}
    Validate -- 정상 --> Ready[게임 메뉴 준비]
    Validate -- 손상/오류 --> Fallback[예외 포착: 기본 데이터셋 복구 & save_data]
    Fallback --> Ready
    Ready --> PlayLoop[메뉴 작업 수행: 퀴즈 풀기 / 추가 / 삭제]
    PlayLoop --> SaveCall[save_data 호출: 백업 갱신 & 파일 쓰기]
    SaveCall --> ExitCheck{종료 선택 또는 시그널?}
    ExitCheck -- 계속 --> PlayLoop
    ExitCheck -- 종료/Ctrl+C/SIGTERM --> SafeExit([안전 종료])
```

## 7. 대용량 확장(1,000개 이상) 시 성능 분석 및 스케일링 전략

### 1,000개~수만 개 확장 시 발생하는 한계 분석
1. **I/O 및 메모리 오버헤드**:
   - 단일 JSON 파일 전체를 한 번에 메모리로 읽고(`json.load`), 저장할 때마다 전체를 다시 쓰는(`json.dump`) 방식은 데이터가 커질수록 I/O 지연 및 메모리 낭비가 심화됩니다.
2. **검색 및 조회 성능 저하**:
   - 특정 퀴즈 검색이나 목록 조회가 선형 탐색 $O(N)$으로 동작하여 데이터가 많아질수록 응답 속도가 느려집니다.
3. **동시성 및 트랜잭션 한계**:
   - 단일 플랫 파일 구조에서는 다중 프로세스/스레드 접근 시 동시 쓰기 충돌 및 데이터 오염 위험이 있습니다.

### 단계별 스케일링 대책
- **1단계: 메모리 페이징(Pagination) 및 제너레이터(Lazy Loading)**
  - 목록 조회 시 한 번에 출력하지 않고 10~20개 단위로 페이지네이션을 적용하여 터미널 스크롤 과부하를 방지합니다.
  - 퀴즈 목록을 제너레이터(`yield`) 방식으로 스트리밍 처리하여 메모리 점유율을 최소화합니다.
- **2단계: 인덱싱 및 카테고리 해시 맵 도입**
  - 카테고리별, 난이도별 퀴즈를 딕셔너리 기반 해시 인덱스($O(1)$)로 캐싱하여 특정 분야의 퀴즈를 즉시 추출합니다.
- **3단계: 경량 데이터베이스(SQLite / TinyDB) 전환**
  - 파일 기반 RDBMS인 `sqlite3`(Python 내장)로 전환하여 인덱스 기반 빠른 검색, 부분 갱신(UPDATE), ACID 트랜잭션, 데이터 무결성을 확보합니다.

## 8. 요구사항 변경 시 유지보수 가이드
| 변경 요구사항 | 수정 대상 파일 및 클래스/메서드 | 세부 수정 안내 |
| :--- | :--- | :--- |
| **점수 계산 방식 변경** (예: 문제별 배점 차등) | [main.py](file:///Users/a0000/Dev/Codyseey_1-2/main.py) > `QuizGame.play_quizzes()` | `score = int((correct_count / num_questions) * 100)` 로직을 가중치 합산 공식으로 수정 |
| **퀴즈 메타데이터 확장** (예: 난이도, 출제자 추가) | [main.py](file:///Users/a0000/Dev/Codyseey_1-2/main.py) > `Quiz.__init__()`, `to_dict()`, `from_dict()` | 속성 추가 및 직렬화 딕셔너리 키 매핑 확장 |
| **데이터 저장 포맷 변경** (예: SQLite 연동) | [main.py](file:///Users/a0000/Dev/Codyseey_1-2/main.py) > `QuizGame.save_data()`, `QuizGame.load_data()` | `json.dump`/`load` 대신 `sqlite3` 커넥션 및 쿼리 실행문으로 교체 |
| **입력 검증 규칙 변경** (예: 주관식 단답형 도입) | [main.py](file:///Users/a0000/Dev/Codyseey_1-2/main.py) > `Quiz.is_correct()`, `QuizGame.get_valid_integer()` | 문자열 공백/대소문자 무시 비교 메서드 추가 |

## 9. Git 형상 관리 및 실습 증빙 (14개 커밋 & 브랜치 병합)

### 원격 저장소 정보
- **Remote Repository URL**: [https://github.com/rye6837-web/Codyssey_1-2.git](https://github.com/rye6837-web/Codyssey_1-2.git)
- **총 커밋 수**: 14개 이상의 기능 단위 커밋 완료

### 전체 Git 커밋 그래프 로그 증빙 (`git log --oneline --graph --all`)
```text
* b55da46 instruction.md 제거
* 0a75807 gitignore를 통한, instruction 가이드라인 제외
* 21d867f 디렉토리 위치 변경
* 8f09db3 Docs: 라이선스 및 기여 안내 추가 (clone 저장소 실습)
* 09528ce Test: 퀴즈 풀기, 예외 처리, 데이터 복구 자동화 테스트 추가
* ca71528 Docs: 프로젝트 개요, 기능 설명, 실행 방법, state.json 스키마 작성
* 5440f13 Feat: 퀴즈 삭제, 풀이 옵션(랜덤/문제수/힌트), 점수 히스토리 보너스 기능 구현
* c77ebc8 Fix: 공통 입력 예외 처리 및 KeyboardInterrupt 안전 종료 처리
* ed44949 Feat: 퀴즈 추가, 목록 조회, 점수 확인 및 state.json 데이터 영속성 구현
* 22c5b81 Feat: 퀴즈 풀기 및 점수 계산, 최고 점수 갱신 기능 구현
* 8eed737 Feat: QuizGame 클래스 기본 골격 및 메뉴 제어 흐름 구현
* 6d47b95 Feat: Python 기초 퀴즈 5종 기본 데이터셋 추가
* 9e11528 Feat: Quiz 클래스 정의 및 출력/채점 메서드 구현
* 7ee686c Chore: 초기 프로젝트 환경 및 .gitignore 설정
```

### 브랜치 생성 및 병합(Branch & Merge) 실습 증빙
- **목적**: `main` 브랜치의 안정성을 유지하면서 `feature/play-quiz` 브랜치에서 퀴즈 풀기 기능을 독립적으로 개발 후 통합
- **수행 명령어 및 워크플로우**:
  ```bash
  # 1. 기능 브랜치 생성 및 전환
  git checkout -b feature/play-quiz

  # 2. 퀴즈 풀기 기능 구현 후 커밋
  git commit -m "Feat: 퀴즈 풀기 및 점수 계산, 최고 점수 갱신 기능 구현"

  # 3. main 브랜치로 전환 및 병합
  git checkout main
  git merge feature/play-quiz

  # 4. 원격 저장소 푸시
  git push origin main
  ```

### Git 병합 충돌(Conflict) 해결 3단계 절차 가이드
1. **충돌 발생 인지**:
   - `git merge <브랜치명>` 실행 시 동일 파일의 동일 라인 수정으로 인해 `CONFLICT (content): Merge conflict in main.py` 메시지 출력
2. **충돌 코드 수동 해결**:
   - 충돌 파일 내의 충돌 마커(`<<<<<<< HEAD`, `=======`, `>>>>>>> feature-branch`)를 확인하고 올바른 최종 코드로 수정 후 마커 제거
3. **병합 완료 및 커밋**:
   - `git add <충돌해결파일>` 실행 후 `git commit -m "Fix: 병합 충돌 해결"` 및 `git push`로 원격 저장소 동기화 완료

### Git 핵심 7종 명령어 실습 내역
- `git init`: 로컬 저장소 초기화
- `git add`: 변경 파일 스테이징 (`git add main.py README.md`)
- `git commit`: 기능 단위 커밋 기록 (`Feat:`, `Fix:`, `Docs:`, `Chore:`, `Test:`)
- `git checkout` / `git switch`: 브랜치 생성 및 전환 (`git checkout -b feature/play-quiz`)
- `git merge`: 브랜치 병합 (`git merge feature/play-quiz`)
- `git clone`: 원격 저장소 복제 실습 (`git clone https://github.com/rye6837-web/Codyssey_1-2.git`)
- `git pull`: 원격 저장소 변경 사항 로컬 동기화 실습 (`git pull origin main`)
- `git push`: 원격 저장소 업로드 (`git push origin main`)