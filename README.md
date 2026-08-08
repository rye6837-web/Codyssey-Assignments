# 나만의 파이썬 퀴즈 게임 (Quiz Console Game)
Python 기본 문법과 객체지향 프로그래밍(OOP), JSON 기반 데이터 영속성, Git 형상 관리를 학습하기 위해 개발된 터미널 콘솔 기반 퀴즈 게임입니다.

## 1. 프로젝트 개요
- **프로젝트명**: 나만의 퀴즈 게임 (Codyseey Python Mission)
- **개발 언어**: Python 3.10+ (표준 라이브러리만 사용)
- **핵심 목표**:
  - Python 기초 문법(조건문, 반복문, 함수) 및 객체지향(`Quiz`, `QuizGame` 클래스) 구조화
  - `state.json`을 통한 데이터 영속성 및 데이터 손상 시 자동 복구(`try/except`) 구현
  - 비정상 입력 방어 및 `Ctrl+C`(`KeyboardInterrupt`), `EOFError` 시 데이터 안전 저장 및 정상 종료
  - Git 핵심 7종 명령어(`init`, `add`, `commit`, `push`, `pull`, `checkout`, `clone`)와 브랜치 병합(`merge`) 실습

## 2. 퀴즈 주제 및 선정 이유
- **주제**: Python & 컴퓨터 과학(CS) 기초 상식
- **선정 이유**:
  - 개발 입문 과정에서 반드시 알아야 할 파이썬의 핵심 개념(가변/불변 타입, 매직 메서드 `__init__`, `try/except` 예외 처리)을 복습할 수 있도록 구성했습니다.
  - 버전 관리의 기본인 Git 명령어(`git pull`) 및 데이터 교환 표준인 JSON 포맷의 특성을 자연스럽게 학습할 수 있습니다.
  - 직접 새로운 문제를 추가하고 삭제하면서 퀴즈 데이터베이스를 확장할 수 있습니다.

## 3. 실행 방법
외부 라이브러리 설치 없이 Python 3.10 이상 환경에서 바로 실행 가능합니다.

```bash
# Python 버전 확인 (3.10 이상 권장)
python3 --version

# 프로그램 실행
python3 main.py
```

## 4. 주요 기능 목록
- **1. 퀴즈 풀기**:
  - 풀 문제 수 선택 (1문제 ~ 전체 문제 수)
  - 출제 방식 선택 (순차 출제 또는 `random.shuffle` 기반 무작위 출제)
  - 힌트 표시 모드 지원 (`💡 힌트` 확인 가능)
  - 사용자 답안 실시간 채점 및 즉각적인 피드백(`✅ 정답`, `❌ 오답`) 제공
  - 총점(100점 환산) 계산 및 역대 최고 점수 자동 갱신
- **2. 퀴즈 추가**:
  - 문제 지문, 4개 선택지, 정답 번호(1~4), 힌트를 단계별로 입력받아 등록
  - 빈 문자열 방지 및 정답 번호 범위 검증
  - 추가 즉시 `state.json` 파일에 자동 반영
- **3. 퀴즈 목록 조회**:
  - 현재 저장된 모든 퀴즈의 번호와 지문을 한눈에 확인
- **4. 점수 확인 및 히스토리**:
  - 역대 최고 점수 조회
  - 최근 5회 게임 플레이 기록(문제 수, 맞힌 개수, 점수, 출제 방식) 통계 확인
- **5. 퀴즈 삭제 (보너스)**:
  - 원하는 퀴즈 번호를 지정하여 안전하게 삭제 및 파일 저장
- **6. 방어적 예외 처리**:
  - 숫자 입력 시 앞뒤 공백 자동 제거 (`strip()`)
  - 문자열 입력(`abc`) 또는 범위 밖 숫자 입력 시 친절한 안내 후 재입력 유도
  - `Ctrl+C` 또는 `Ctrl+D` 입력 시 데이터 유실 없이 안전하게 저장 후 정상 종료
  - `state.json` 파일 부재 또는 JSON 손상 시 기본 데이터셋으로 안전하게 자동 복구

## 5. 파일 및 디렉터리 구조
```text
Codyseey_1-2/
├── .gitignore          # 파이썬 캐시(__pycache__), 가상환경, OS 설정 제외
├── README.md           # 프로젝트 문서 및 사용 가이드
├── instruction.md      # 미션 수행 가이드라인
├── main.py             # 퀴즈 게임 메인 소스코드 (Quiz, QuizGame)
├── state.json          # 퀴즈 및 최고 점수, 히스토리 저장 데이터 (UTF-8)
└── test_quiz_game.py   # 전체 기능 및 예외 처리 자동화 테스트 스크립트
```

### 소스코드 역할 분리
- **`Quiz` 클래스**:
  - 속성: `question`(지문), `choices`(4개 보기), `answer`(1~4 정답), `hint`(힌트)
  - 메서드: `display()`(문제 출력), `is_correct()`(채점), `to_dict()`/`from_dict()`(직렬화/역직렬화)
- **`QuizGame` 클래스**:
  - 속성: `quizzes`(문제 목록), `best_score`(최고 점수), `history`(플레이 이력), `data_file`(저장 경로)
  - 메서드: `display_menu()`, `play_quizzes()`, `add_quiz()`, `list_quizzes()`, `show_score()`, `delete_quiz()`, `save_data()`, `load_data()`, `get_valid_integer()`, `run()`

## 6. 데이터 파일 설명 (state.json)
- **파일 경로**: 프로젝트 루트 디렉터리 `./state.json`
- **인코딩**: UTF-8 (`ensure_ascii=False`, `indent=4`)
- **역할**: 프로그램을 종료하고 다시 시작해도 등록한 퀴즈, 최고 점수, 플레이 히스토리가 유지되도록 지원하는 영속성 저장소입니다.

### JSON 스키마 구조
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
            "hint": "원소를 직접 추가(append)하거나 수정할 수 있는 시퀀스 타입입니다."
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

## 7. Git 형상 관리 및 워크플로우 실습
- **커밋 규칙**: 기능 단위(`Feat:`, `Fix:`, `Docs:`, `Chore:`)로 세분화하여 의미 있는 이력을 관리
- **브랜치 활용**: `feature/play-quiz` 브랜치를 생성하여 퀴즈 풀기 기능을 독립적으로 개발 후 `main` 브랜치에 `merge`
- **Git 핵심 7종 명령어 사용 기록**:
  - `git init`: 로컬 저장소 초기화
  - `git add`: 변경 파일 스테이징
  - `git commit`: 기능 단위 커밋 기록
  - `git checkout` / `git switch`: 기능 브랜치 생성 및 전환
  - `git merge`: 브랜치 병합
  - `git clone`: 저장소 복제 실습
  - `git pull`: 원격 변경사항 로컬 동기화 실습

## 8. 라이선스 및 기여
- 본 프로젝트는 MIT License를 따르며, 누구나 자유롭게 학습 및 기여가 가능합니다.
