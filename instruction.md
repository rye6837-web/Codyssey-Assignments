# 파이썬 & Git 기초 미션: 나만의 퀴즈 게임 수행 가이드
본 문서는 Python 기본 문법, 객체지향 프로그래밍(OOP), 파일 입출력(JSON), Git/GitHub 협업 기초를 학습하고 과제를 성공적으로 완수하기 위한 단계별 수행 가이드입니다.

## 1. 과제 개요 및 최종 산출물
- **미션명**: 컴퓨터에게 명령 내리는 말(파이썬) 처음 배우기
- **학습 목표**: Python 문법(입출력, 조건문, 반복문, 함수, 클래스), JSON 파일 영속성, Git 형상 관리(커밋, 브랜치, 병합, 원격 연동) 실습
- **최종 결과물**:
  - 정상 동작하는 Python 콘솔 퀴즈 게임 프로그램 1개
  - 작업 이력이 관리된 GitHub 저장소 1개
- **최종 제출물**:
  - GitHub 저장소 URL
  - 개발 환경 설정 스크린샷 (VS Code, Python 3.10+ 버전, Git 설정 등)
  - 프로그램 실행 결과 스크린샷 (메뉴, 퀴즈 풀기, 추가, 목록, 점수 확인 등)
  - Git 커밋 그래프 스크린샷 (`git log --oneline --graph --all`)

## 2. 개발 환경 및 제약사항
- **Python 버전**: Python 3.10 이상 필수 사용
- **라이브러리 제약**: 외부 서드파티 라이브러리(pip install 패키지) 사용 금지 (Python 표준 라이브러리만 허용: `json`, `os`, `sys`, `random` 등)
- **데이터 파일**: 프로젝트 루트의 `state.json` (UTF-8 인코딩 필수)
- **코드 설계 원칙**:
  - 단일 함수 몰아넣기 금지, 책임과 기능별로 함수 및 메서드 분리
  - 최소 2개 이상의 클래스 정의 (예: `Quiz`, `QuizGame`)
- **Git 제약사항**:
  - 최소 10개 이상의 의미 있는 커밋 작성 (기능 단위 커밋, 명확한 커밋 메시지 규칙 준수)
  - Git 핵심 명령어 7종(`init`, `add`, `commit`, `push`, `pull`, `checkout`/`switch`, `clone`) 1회 이상 사용 필수
  - 브랜치 생성 및 병합(`checkout`/`switch`, `merge`) 실습 1회 이상 필수

## 3. 단계별 수행 로드맵 (Git 워크플로우 연계)
과제는 기능별로 브랜치와 커밋을 나누어 점진적으로 개발합니다.

### Phase 1: Git 초기 환경 설정 및 프로젝트 뼈대 구성
- GitHub에 신규 원격 저장소(Repository) 생성
- 로컬 작업 디렉터리에서 `git init` 수행 및 원격 저장소 연동 (`git remote add origin <URL>`)
- `.gitignore` 파일 작성 (파이썬 캐시 `__pycache__/`, 임시 파일 등 제외 설정)
- 기본 `README.md` 생성
- **Git 작업**:
  - `git add .gitignore README.md`
  - `git commit -m "Chore: 초기 프로젝트 설정 및 .gitignore 추가"`
  - `git push -u origin main`

### Phase 2: Quiz 클래스 설계 및 구현
- 개별 문제를 객체화하는 `Quiz` 클래스 구현
- **속성 (Attributes)**:
  - `question` (str): 문제 지문
  - `choices` (list[str]): 보기 목록 (4개 구성)
  - `answer` (int): 정답 번호 (1~4 범위 정수)
- **메서드 (Methods)**:
  - `__init__(self, question, choices, answer)`: 속성 초기화
  - `display(self, quiz_number)`: 문제와 1~4번 보기를 터미널에 포맷팅하여 출력
  - `is_correct(self, user_answer)`: 사용자가 입력한 번호와 정답 일치 여부 반환 (`bool`)
  - `to_dict(self)`: JSON 저장을 위한 딕셔너리 변환 메서드
  - `@classmethod from_dict(cls, data)`: 딕셔너리로부터 `Quiz` 인스턴스 생성 팩토리 메서드
- **Git 작업**:
  - `git commit -m "Feat: Quiz 클래스 정의 및 문제 출력/정답 확인 메서드 구현"`

### Phase 3: 기본 퀴즈 데이터셋 구축
- 본인이 선정한 특정 주제(예: 영화, 프로그래밍, 상식, 역사 등)의 퀴즈 5개 이상 작성
- `Quiz` 인스턴스 리스트로 기본 데이터셋 구성 (초기 실행 시 또는 `state.json` 부재 시 활용)
- **Git 작업**:
  - `git commit -m "Feat: 5개 이상의 기본 퀴즈 데이터셋 추가"`

### Phase 4: QuizGame 클래스 구조 및 메뉴 루프 구현
- 게임의 전체 흐름과 상태를 총괄하는 `QuizGame` 클래스 기본 골격 설계
- **속성 (Attributes)**:
  - `quizzes` (list[Quiz]): 등록된 퀴즈 객체 목록
  - `best_score` (int): 최고 정답 수(또는 최고 점수)
  - `data_file` (str): 데이터 저장 파일 경로 (`state.json`)
- **메서드 (Methods)**:
  - `display_menu()`: 메인 메뉴 출력 (1. 퀴즈 풀기 / 2. 퀴즈 추가 / 3. 퀴즈 목록 / 4. 점수 확인 / 5. 종료)
  - `run()`: 메인 루프 실행 및 메뉴 번호 입력 처리, 종료 조건 분기
- **Git 작업**:
  - `git commit -m "Feat: QuizGame 클래스 및 메인 메뉴 선택 흐름 구현"`

### Phase 5: 브랜치 작업 - 퀴즈 풀기 기능 구현 (Branch & Merge)
- 브랜치 분기 실습: `feature/play-quiz` 브랜치 생성 및 전환
  - `git checkout -b feature/play-quiz` (또는 `git switch -c feature/play-quiz`)
- `play_quizzes()` 메서드 구현:
  - 퀴즈 목록이 비어 있는 경우 예외 안내 메시지 출력
  - 저장된 퀴즈를 순차적으로 출제 (`quiz.display()`)
  - 사용자 정답 입력값 검증 (1~4 범위 정수, 공백 제거, 예외 처리)
  - 정답/오답 즉각 피드백 출력
  - 전체 풀이 종료 후 결과 표시 (정답 수 / 총 문제 수, 환산 점수)
  - 최고 점수 갱신 로직 및 신기록 안내 메시지 출력
- **Git 작업 및 병합**:
  - `git commit -m "Feat: 퀴즈 풀기 및 점수 계산, 최고 점수 갱신 기능 구현"`
  - `git checkout main` (또는 `git switch main`)
  - `git merge feature/play-quiz`
  - `git push origin main`

### Phase 6: 퀴즈 추가, 퀴즈 목록, 점수 확인 기능 구현
- `add_quiz()` 메서드 구현:
  - 문제 지문 입력받기
  - 선택지 4개 순차적 입력받기 (빈 값 입력 방지)
  - 정답 번호(1~4) 입력받기 및 유효성 검증
  - 새로운 `Quiz` 인스턴스 생성 후 목록에 추가하고 `save_data()` 호출
- `list_quizzes()` 메서드 구현:
  - 등록된 모든 퀴즈의 번호와 지문 출력 (등록된 퀴즈가 없을 경우 안내 메시지 출력)
- `show_score()` 메서드 구현:
  - 현재 최고 점수 출력 (아직 퀴즈를 풀지 않은 경우 안내 메시지 출력)
- **Git 작업**:
  - `git commit -m "Feat: 새 퀴즈 추가, 목록 조회, 최고 점수 확인 기능 구현"`

### Phase 7: 데이터 영속성 관리 (state.json 입출력)
- `save_data()` 메서드 구현:
  - 퀴즈 목록과 최고 점수를 딕셔너리로 구성
  - `state.json` 파일에 UTF-8 인코딩 및 들여쓰기(`indent=4`, `ensure_ascii=False`)로 저장
- `load_data()` 메서드 구현:
  - `state.json` 파일이 존재하지 않는 경우 기본 퀴즈 데이터 로드 후 신규 파일 생성
  - 파일 내용이 손상되었거나 JSON 파싱 오류 발생 시 `try/except (json.JSONDecodeError, KeyError, Exception)`로 포착
  - 오류 안내 메시지 출력 후 기본 데이터셋으로 복구/초기화
- **Git 작업**:
  - `git commit -m "Feat: state.json 파일 입출력 및 데이터 손상 시 복구 로직 구현"`

### Phase 8: 공통 입력 예외 처리 및 안전한 종료 처리 강화
- 입력 헬퍼 함수/메서드 구현 (`get_valid_integer_input(prompt, min_val, max_val)` 등):
  - 앞뒤 공백 제거 (`strip()`)
  - 빈 문자열(Enter만 누름) 입력 시 재입력 유도
  - 숫자가 아닌 값(예: 문자열 `abc`) 입력 시 안내 메시지 후 재입력 유도
  - 지정 범위(예: 1~5, 1~4)를 벗어난 숫자 입력 시 안내 메시지 후 재입력 유도
- 비정상 종료 방지:
  - `Ctrl+C` (`KeyboardInterrupt`) 및 입력 스트림 종료 (`EOFError`) 감지
  - 프로그램이 강제 크래시되지 않도록 안내 메시지 출력 후 데이터 안전 저장 및 정상 종료
- **Git 작업**:
  - `git commit -m "Fix: 입력 검증 강화 및 KeyboardInterrupt/EOFError 안전 종료 처리"`

### Phase 9: README.md 상세 작성 및 문서화
- `README.md`에 필수 항목 작성 (프로젝트 개요, 주제 선정 이유, 실행 방법, 기능 목록, 파일 구조, `state.json` 스키마 설명)
- 실행 화면 캡처 이미지 첨부 (필요 시 `docs/screenshots/` 경로에 저장)
- **Git 작업**:
  - `git commit -m "Docs: README.md 프로젝트 개요, 기능 설명, 실행 방법 상세 작성"`
  - `git push origin main`

### Phase 10: Git 저장소 복제 및 pull 실습
- 별도의 임시 작업 디렉터리로 이동하여 `git clone <저장소 URL>` 수행
- 복제된 디렉터리에서 `README.md` 등에 간단한 수정(예: 기여 안내 또는 한 줄 소개 추가)
- 복제본에서 커밋 및 푸시 (`git commit -m "Docs: README 보완"`, `git push origin main`)
- 기존 메인 작업 디렉터리로 복귀하여 `git pull` 명령어로 원격 변경사항 반영 확인
- **Git 커밋 로그 확인**:
  - `git log --oneline --graph --all` 명령어로 전체 커밋 10개 이상 및 브랜치 병합 이력 확인

## 4. 데이터 파일(state.json) 스키마 규격
`state.json` 파일은 프로젝트 루트 디렉터리에 위치해야 하며, 아래 JSON 구조를 엄격히 준수합니다.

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
      "answer": 4
    },
    {
      "question": "Git에서 원격 저장소의 변경사항을 로컬로 가져와 병합하는 명령어는?",
      "choices": [
        "git push",
        "git pull",
        "git fetch",
        "git status"
      ],
      "answer": 2
    }
  ],
  "best_score": 100
}
```

## 5. 입력 및 예외 처리 검증 체크리스트
프로그램 작성 시 아래의 모든 테스트 케이스를 통과할 수 있도록 방어 코드를 작성합니다.

- [ ] **공백 입력 처리**: `" 1 "` 입력 시 공백을 제거하고 정상적으로 1번으로 처리되는가?
- [ ] **문자열 입력 처리**: 숫자 입력 단계에서 `"abc"` 등 문자 입력 시 충돌 없이 안내 후 재입력을 받는가?
- [ ] **범위 외 숫자 처리**: 메뉴 선택(1~5)에서 `0`, `6`, `99` 입력 시 오류 메시지 출력 후 재입력을 받는가?
- [ ] **빈 값(Enter) 입력 처리**: 아무것도 입력하지 않고 Enter를 쳤을 때 재입력을 요구하는가?
- [ ] **강제 종료 처리**: `Ctrl+C` 입력 시 비정상 Traceback 출력 없이 안내 메시지와 함께 안전하게 종료되는가?
- [ ] **파일 부재 처리**: `state.json`이 삭제된 상태에서 실행해도 기본 데이터로 정상 기동되는가?
- [ ] **파일 손상 처리**: `state.json` 내용이 깨져 있을 때(잘못된 JSON 형식) 예외를 잡고 복구/초기화하는가?

## 6. README.md 작성 가이드
과제 제출 시 평가 기준이 되는 `README.md`는 아래 6가지 필수 섹션을 모두 포함해야 합니다.

- **1. 프로젝트 개요**: 프로그램 목적 및 핵심 기능 간략 소개
- **2. 퀴즈 주제 및 선정 이유**: 기본 퀴즈 5개 이상의 주제와 해당 주제를 선정한 배경 설명
- **3. 실행 방법**: Python 버전 요구사항 및 터미널 실행 명령어 안내 (`python main.py`)
- **4. 기능 목록**:
  - 퀴즈 풀기 (실시간 채점, 점수 계산, 최고 기록 갱신)
  - 퀴즈 추가 (문제, 보기 4개, 정답 등록 및 파일 저장)
  - 퀴즈 목록 (등록된 전체 문제 목록 조회)
  - 점수 확인 (역대 최고 기록 확인)
  - 예외 처리 (잘못된 입력 재입력 유도, 데이터 파일 복구)
- **5. 파일 및 디렉터리 구조**: 파일별 역할 명시 (`main.py`, `state.json`, `.gitignore`, `README.md` 등)
- **6. 데이터 파일 설명**: `state.json`의 저장 경로, 역할, 필드 스키마 상세 명시

## 7. 보너스 과제 가이드 (선택 사항)
기본 요구사항을 완료한 후 아래 기능을 추가하여 완성도를 높일 수 있습니다.

- **랜덤 출제 기능**: `random.shuffle()` 또는 `random.sample()`을 활용하여 문제 출제 순서를 무작위로 섞기
- **문제 수 선택 기능**: 퀴즈 풀기 시작 시 전체 문제 중 몇 문제를 풀지 사용자가 지정하기
- **힌트 기능**: `Quiz` 클래스에 `hint` 속성을 추가하고, 풀이 중 힌트 열람 시 획득 점수 감점 로직 적용
- **퀴즈 삭제 기능**: 등록된 퀴즈 목록 중 특정 번호의 퀴즈를 삭제하고 `state.json`에 반영하기
- **점수 히스토리 기록**: 최고 점수 외에 게임 플레이 일시, 푼 문제 수, 획득 점수를 리스트 형태로 누적 저장하기

## 8. 최종 제출 전 자가 점검표
- [ ] Python 콘솔 게임이 에러 없이 원활하게 실행되는가?
- [ ] 최소 2개 이상의 클래스(`Quiz`, `QuizGame`)가 명확한 책임을 가지고 분리되어 있는가?
- [ ] 프로그램 재시작 시 추가한 퀴즈와 최고 점수가 `state.json`을 통해 유지되는가?
- [ ] 커밋 이력이 최소 10개 이상이며, 작업 단위가 명확하게 구분되어 있는가?
- [ ] Git 필수 명령어 7종(`init`, `add`, `commit`, `push`, `pull`, `checkout`/`switch`, `clone`) 사용 이력이 존재하는가?
- [ ] 브랜치 생성 및 병합(Merge) 기록이 남아있는가?
- [ ] `README.md`에 모든 필수 항목이 충실하게 작성되었는가?
