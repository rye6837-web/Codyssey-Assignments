# AI 기반 Git 커밋 메시지 / PR 초안 자동 생성기 (Codyssey B3-2)

현재 Git 저장소의 변경 사항(`git status`, `git diff`, `git diff --staged`)을 자동으로 수집해 Gemini API에 전달하고, 실무 규칙에 맞는 **커밋 메시지**와 **Pull Request(PR) 제목·본문 초안**을 터미널에 출력하는 Python CLI 도구입니다.

---

## 1. 프로젝트 구조

역할(관심사)별로 5개 모듈을 분리해 테스트·교체·유지보수가 쉽도록 설계했습니다.

```text
Codyssey_B3-2/
├── main.py           # CLI 진입점 (argparse 옵션 해석 및 전체 파이프라인 제어)
├── git_collector.py  # git status, git diff (+ --staged), 현재 브랜치 수집
├── prompts.py        # 커밋 / PR 용도별 프롬프트 템플릿 구성
├── formatter.py      # Safe-Mode 마스킹·전송량 제한 및 출력 길이/형식 후처리 검증
├── ai_client.py      # Google GenAI SDK(google-genai) 연동 및 예외 처리
├── docs/             # 실제 실행 결과 터미널 스크린샷
├── requirements.txt  # Python 의존성 목록
└── README.md
```

---

## 2. 설치 및 환경변수 설정

### 요구 환경
- Python 3.10 이상
- Git이 초기화된 프로젝트 디렉터리
- Google Gemini API Key ([Google AI Studio](https://aistudio.google.com/))

### 설치 방법
```bash
# 1. 가상환경 생성 및 활성화
python3 -m venv .venv
source .venv/bin/activate

# 2. 필수 패키지 설치
pip install google-genai python-dotenv
```

### 환경변수(API Key) 설정
API Key는 코드에 직접 작성하지 않고 환경변수 또는 `.env` 파일로만 관리합니다.

**방법 A: 프로젝트 루트에 `.env` 파일 생성 (권장)**
```env
GEMINI_API_KEY=AIzaYOUR_ACTUAL_KEY
```

**방법 B: 터미널 환경변수로 직접 지정**
```bash
export GEMINI_API_KEY="AIzaYOUR_ACTUAL_KEY"
```

> `.env` 파일은 `.gitignore`에 등록되어 있어 GitHub에 업로드되지 않습니다.

---

## 3. 실행 방법 및 CLI 옵션

Git 변경 사항이 있는 프로젝트 루트에서 실행합니다.

```bash
# 커밋 메시지 초안 생성
.venv/bin/python main.py commit

# PR 제목 + 본문(Why / What / How to Test) 초안 생성
.venv/bin/python main.py pr

# 파라미터·모델 지정 실행
.venv/bin/python main.py commit --temperature 0.3 --max-output-tokens 300
.venv/bin/python main.py commit --model gemini-4-hydrogen

# Safe-Mode 실행 (민감정보 마스킹 + 파일/줄 수 전송 제한)
.venv/bin/python main.py commit --safe-mode --max-files 5 --max-lines 150

# 도움말 확인
.venv/bin/python main.py --help
```

### 지원 옵션 목록

| 옵션 | 기본값 | 설명 |
| --- | --- | --- |
| `command` | (필수) | `commit` 또는 `pr` |
| `--model` | `gemini-3.5-flash-lite` | 사용할 Gemini 모델명 (`gemini-3.8-flash`, `gemini-4-hydrogen` 등으로 변경 가능) |
| `--temperature` | `0.7` | 생성 다양성 조절 (`0.0`~`1.0`, 낮을수록 일관·간결) |
| `--max-output-tokens` (`--max-tokens`) | `commit`: `500`, `pr`: `1000` | AI 최대 출력 토큰 수 |
| `--safe-mode` | `False` | 민감정보 마스킹 및 diff 전송량 제한 활성화 |
| `--max-files` | `10` | `--safe-mode` 시 전송할 최대 파일 수 |
| `--max-lines` | `200` | `--safe-mode` 시 전송할 최대 diff 줄 수 |

---

## 4. 실행 결과 및 출력 예시

### 4-1. 커밋 메시지 생성 (`commit`)
![커밋 메시지 생성 실행 결과](docs/01_commit.png)

```text
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 6개 파일 변경 감지
[INFO] Git diff 수집 완료: 377줄
[INFO] Gemini API 요청 중... (호출 1회 | model=gemini-3.5-flash-lite, temperature=0.7, max_output_tokens=500)
[DONE] 커밋 메시지 생성 완료
--- Commit Message ---
feat: AI 기반 Git 커밋 및 PR 초안 자동 생성 CLI 도구 구현

- main.py, ai_client.py: 커밋 메시지 및 PR 초안 생성을 위한 CLI 명령어 인터페이스 및 AI 호출 로직 구현
- git_collector.py, formatter.py: Git 상태/변경사항 수집 및 민감정보 마스킹, Safe-Mode 파서 기능 추가
- prompts.py: AI 모델 전달용 커밋 및 PR 프롬프트 템플릿 정의
----------------------
```

### 4-2. PR 초안 생성 (`pr`)
![PR 초안 생성 실행 결과](docs/02_pr.png)

```text
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 6개 파일 변경 감지
[INFO] Git diff 수집 완료: 377줄
[INFO] Gemini API 요청 중... (호출 1회 | model=gemini-3.5-flash-lite, temperature=0.7, max_output_tokens=1000)
[DONE] PR 초안 생성 완료
--- PR Title ---
feat: AI 기반 커밋 메시지 및 PR 초안 자동 생성 CLI 도구 구현
--- PR Body ---
## Why
- Git 변경 사항을 수동으로 분석하여 커밋 메시지와 Pull Request 본문을 작성하는 반복 작업을 자동화하기 위함입니다.
- API 키 및 민감 정보 노출을 방지하기 위한 안전장치(Safe-Mode)와 출력 검증 로직이 필요했습니다.

## What
- `ai_client.py`: Gemini API 호출 함수 및 기본 모델 설정 추가
- `git_collector.py`: Git 상태, 브랜치 정보, Diff 수집 로직 구현
- `formatter.py`: 민감 정보 마스킹, diff 크기 제한, 커밋/PR 형식 검증 기능 추가
- `main.py`: CLI 인자 파싱 및 전체 파이프라인(`commit`/`pr`) 제어 메인 로직 구현
- `prompts.py`: 커밋 메시지 및 PR 생성용 프롬프트 템플릿 추가

## How to Test
- 환경 변수 설정 후 CLI 실행:
  - `export GEMINI_API_KEY='YOUR_API_KEY'`
- 커밋 메시지 생성 테스트:
  - `python main.py commit`
- PR 초안 생성 테스트 (Safe-Mode 적용):
  - `python main.py pr --safe-mode`
----------------
```

---

## 5. 파라미터 실험 및 예외·검증 동작

![예외 처리 및 토큰 제한 검증](docs/04_validation_and_errors.png)

- **API Key 누락**: `GEMINI_API_KEY="" .venv/bin/python main.py commit` 실행 시 `[ERROR] GEMINI_API_KEY 환경변수가 설정되지 않았습니다.` 출력 후 오류 코드(`1`)로 종료
- **Git 변경 사항 없음**: 깨끗한 저장소에서 실행 시 `[INFO] 변경 사항이 없습니다. 커밋/PR 초안을 생성하지 않고 종료합니다.` 출력 후 정상 코드(`0`)로 종료
- **파라미터 차이 재현**:
  - `pr --max-output-tokens 1000`: `## Why`, `## What`, `## How to Test` 3개 섹션 모두 완전 생성
  - `pr --temperature 0.1 --max-output-tokens 120`: 출력이 중간에 잘리며 `formatter.py`가 `[WARN] PR 본문에 '## How to Test' 섹션이 누락되었습니다.` 경고를 즉시 출력
- **형식 규칙 후처리 (`formatter.py`)**: 커밋 제목 72자 초과 / PR 제목 80자 초과 시 추가 API 호출 없이 자동 절삭 및 `[WARN]` 출력

---

## 6. 보너스 — Safe-Mode 고도화 정책 및 ON/OFF 비교

![Safe-Mode 실행 결과](docs/03_safe_mode.png)

### 적용 정책 (기본 수치 기준)
1. **민감정보 정규식 마스킹 (`mask_sensitive_info`)**
   - Gemini API Key (`AIza...`) → `[MASKED_API_KEY]`
   - OpenAI 등 Secret Key (`sk-...`) → `[MASKED_API_KEY]`
   - `API_KEY`, `SECRET_KEY`, `ACCESS_TOKEN`, `TOKEN`, `PASSWORD` 할당문 → `KEY=[MASKED]`
   - 이메일 주소 (`user@domain.com`) → `[MASKED_EMAIL]`
2. **diff 전송량 제한 (`truncate_diff`)**
   - 최대 파일 수: 기본 **10개** (`--max-files`로 조정 가능)
   - 최대 diff 줄 수: 기본 **200줄** (`--max-lines`로 조정 가능)

### Safe-Mode OFF vs ON 비교 (동일 변경사항 377줄 기준)

| 항목 | Safe-Mode OFF (기본) | Safe-Mode ON (`--safe-mode --max-files 2 --max-lines 80`) |
| --- | --- | --- |
| 민감정보 마스킹 | 미적용 (원본 전송) | `마스킹 3건` 적용 후 전송 |
| 전송 파일 수 | 전체 5개 파일 | `2/5개`로 제한 |
| 전송 diff 줄 수 | 전체 377줄 | `80/377줄`로 제한 (+ 절삭 안내 태그 추가) |
| 장점 | 전체 변경 맥락 반영 | 민감정보 유출 방지 및 대용량 diff 토큰 비용 절감 |

---

## 7. 주의사항 및 운영 가이드

- **민감정보 보호**: `.env` 파일이나 키가 포함된 설정 파일은 `.gitignore`에 반드시 등록하고, 민감정보가 섞였을 가능성이 있으면 `--safe-mode`를 활성화해 실행하세요.
- **비용 및 호출 제한**: `commit` / `pr` 명령은 1회 실행당 AI API를 **단 1회**만 호출하며 로그에 호출 횟수를 표시합니다. 길이·형식 규칙은 재생성 대신 후처리(`formatter.py`)로 처리해 불필요한 추가 호출을 방지합니다.
- **사용자 검토 필수**: AI가 생성한 커밋 메시지와 PR 본문은 **초안(Draft)**입니다. 이 도구는 `git push`나 GitHub PR 자동 생성을 수행하지 않으므로, 출력 내용을 직접 검토·수정한 뒤 적용하세요.
- **일시적 혼잡(`503 UNAVAILABLE`) 대응**: 기본 모델은 응답 속도와 안정성이 높은 `gemini-3.5-flash-lite`로 설정되어 있으며, 필요 시 `--model` 옵션으로 다른 Gemini 모델로 즉시 전환할 수 있습니다.
