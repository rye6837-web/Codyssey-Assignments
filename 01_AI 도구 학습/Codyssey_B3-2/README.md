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

### 모듈별 입력·출력 책임 및 분리 이유

| 모듈 | 입력 | 출력 | 핵심 책임 |
| --- | --- | --- | --- |
| `git_collector.py` | 로컬 Git 저장소 | `(status, diff, changed_files, branch)` | 변경 수집 및 변경 없음 시 정상 종료(`exit 0`) |
| `prompts.py` | `status`, `diff` | 커밋/PR 프롬프트 문자열 | AI에게 전달할 컨텍스트와 출력 규칙 구성 |
| `formatter.py` | 원본 `diff` / AI 응답 텍스트 | 마스킹·제한된 `diff` / 검증된 제목·본문 | 민감정보 마스킹 및 길이·섹션 후처리 검증 |
| `ai_client.py` | 프롬프트 + API 파라미터 | AI 생성 텍스트 또는 `None` | API Key 사전 검증, Gemini 호출 및 오류 유형별 처리 |
| `main.py` | CLI 인자(`commit`/`pr`·옵션) | 터미널 최종 초안 출력 | 전체 실행 흐름 조율 및 종료 코드 관리 |

- **프롬프트(`prompts.py`)와 후처리(`formatter.py`) 분리 이유**: 프롬프트는 AI 출력 방향을 유도하는 확률적 계층이고, `formatter.py`는 72자/80자·필수 섹션 규칙을 코드로 강제하는 결정적 검증 계층이므로 분리해야 유지보수와 안정성이 높습니다.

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

# 2. 필수 패키지 설치 (requirements.txt 또는 직접 설치)
pip install -r requirements.txt
# 또는: pip install google-genai python-dotenv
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
[INFO] Git status 수집 완료: 2개 파일 변경 감지
[INFO] Git diff 수집 완료: 19줄
[INFO] Gemini API 요청 중... (호출 1회 | model=gemini-3.5-flash-lite, temperature=0.7, max_output_tokens=500)
[DONE] 커밋 메시지 생성 완료
--- Commit Message ---
chore: 메인 스크립트 주석 추가 및 gitignore 설정 수정

- `main.py`: 테스트용 주석 추가
- `.gitignore`: .vscode 디렉토리 제외 설정 추가
----------------------
```

### 4-2. PR 초안 생성 (`pr`)
![PR 초안 생성 실행 결과](docs/02_pr.png)

```text
[INFO] 현재 브랜치: main
[INFO] Git status 수집 완료: 2개 파일 변경 감지
[INFO] Git diff 수집 완료: 19줄
[INFO] Gemini API 요청 중... (호출 1회 | model=gemini-3.5-flash-lite, temperature=0.7, max_output_tokens=1000)
[DONE] PR 초안 생성 완료
--- PR Title ---
docs: 주석 추가 및 .gitignore 파일 설정 업데이트
--- PR Body ---
## Why
- 코드 내 테스트용 주석을 추가하여 동작을 확인하고자 합니다.
- 개발 환경(VS Code)에서 생성되는 불필요한 설정 파일이 Git 추적에 포함되지 않도록 설정이 필요합니다.

## What
- `main.py` 파일 하단에 테스트용 주석 추가
- `Codyssey_B7-1/.gitignore` 파일에 `.vscode/` 패턴 추가

## How to Test
- `main.py` 파일을 열어 하단에 주석이 정상적으로 추가되었는지 확인합니다.
- `Codyssey_B7-1/.gitignore` 파일에 `.vscode/`가 포함되어 있는지 확인합니다.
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

### Safe-Mode OFF vs ON 비교 (대규모 변경 5개 파일 · 377줄 기준 실험 결과)

| 항목 | Safe-Mode OFF (기본) | Safe-Mode ON (`--safe-mode --max-files 2 --max-lines 80`) |
| --- | --- | --- |
| 민감정보 마스킹 | 미적용 (원본 전송) | `마스킹 3건` 적용 후 전송 |
| 전송 파일 수 | 전체 5개 파일 | `2/5개`로 제한 |
| 전송 diff 줄 수 | 전체 377줄 | `80/377줄`로 제한 (+ 절삭 안내 태그 추가) |
| 장점 | 전체 변경 맥락 반영 | 민감정보 유출 방지 및 대용량 diff 토큰 비용 절감 |

---

## 7. 설계 의사결정 및 운영 주의사항

### 7-1. 오류 처리 전략 (`ai_client.py` · `git_collector.py`)
- **API Key 누락**: Git 수집 전에 `validate_api_key()`로 사전 검사해 `[ERROR] GEMINI_API_KEY 환경변수가 설정되지 않았습니다.`와 설정 예시를 출력하고 오류 코드(`1`)로 종료합니다. 키를 재설정한 뒤(`export GEMINI_API_KEY="YOUR_KEY"`) 동일한 명령을 재실행하면 즉시 복구됩니다.
- **네트워크 오류 처리**: `ConnectionError`, `TimeoutError` 및 네트워크/DNS/타임아웃 예외 발생 시 파이썬 트레이스백 대신 `[ERROR] 네트워크 연결/시간 초과 오류` 원인과 연결 확인 안내를 출력하고 `sys.exit(1)`로 안전하게 종료합니다.
- **서버 혼잡·인증·할당량 오류**: `503 UNAVAILABLE`(서버 혼잡), `401/403`(인증 실패), `429`(호출 한도 초과)를 유형별로 구분해 원인 메시지와 대응 방법(`--model` 전환, 키 재확인 등)을 안내합니다.
- **Git 변경 사항 없음**: 오류가 아닌 정상 상태이므로 `[INFO] 변경 사항이 없습니다. 커밋/PR 초안을 생성하지 않고 종료합니다.` 출력 후 `sys.exit(0)`으로 종료합니다.

### 7-2. AI 파라미터(`temperature`, `max_output_tokens`) 영향 및 설정 기준
- **`temperature` (무작위성 · 다양성 · 문맥 연결성)**
  - 다음 토큰 선택의 **무작위성(랜덤성)**을 제어합니다.
  - **낮은 값 (`0.1~0.3`)**: 확률이 높은 토큰 위주로 선택해 표현이 일관되고 정형화되며, diff 사실과의 **문맥 결합도·연결성**이 높아 커밋 규칙 준수에 유리합니다.
  - **높은 값 (`0.7~1.0`)**: 다양한 어휘와 풍부한 설명이 생성되지만, 랜덤성이 커져 불필요한 수식어가 늘거나 지정된 형식·문맥 연결성이 느슨해질 수 있습니다.
- **`max_output_tokens` (출력 길이 · 맥락 손실 방지)**
  - AI가 1회 응답에서 생성할 수 있는 최대 토큰 수를 제한해 비용과 응답 시간을 통제합니다.
  - 값이 지나치게 작으면 응답이 문장 중간에 절단되어 `## How to Test` 같은 필수 섹션과 핵심 **컨텍스트(맥락)가 손실**됩니다 (실제 `pr --max-output-tokens 120` 실험에서 문장 절단 및 `[WARN]` 발생 확인).
  - 따라서 짧은 요약이 목적인 `commit`은 **`500`**, 3개 섹션과 테스트 절차가 모두 필요한 `pr`은 맥락 손실을 방지하기 위해 **`1000`**을 기본값으로 설정했습니다.

### 7-3. 길이·형식 규칙 해결 방식: 후처리 vs 재생성
- 본 도구는 **후처리(`formatter.py`)** 방식을 선택했습니다.
  - **호출 횟수·비용 효율**: 1회 실행당 AI API를 **단 1회**만 호출해 비용과 대기 시간을 최소화합니다(과제 권장 1~2회 준수).
  - **정확도·결정성 비교**: 재생성 방식은 추가 비용이 들 뿐 아니라 재요청해도 모델이 72자/80자 제한을 다시 어길 가능성이 남습니다. 반면 후처리는 코드 기반으로 커밋 72자·PR 80자 규칙을 **100% 결정적으로 보장**합니다.
  - **트레이드오프 대응**: 문자열 절삭 시 문장 끝 의미가 다소 잘릴 수 있으므로, 후처리 발생 시 반드시 `[WARN]` 경고를 출력해 사용자가 최종 문구를 자연스럽게 다듬도록 유도합니다.

### 7-4. 보안 및 AI 초안 검토 원칙
- **오류(환각) 및 편향(Bias) 가능성**: AI가 생성한 커밋 메시지와 PR 본문은 최종 정답이 아닌 **초안(Draft)**입니다. 모델은 `git diff`의 코드 표면만 보고 추론하므로 실제 기획 의도(Why)를 오해하거나, 실행하지 않은 테스트를 지어내는 **환각(오류)** 및 특정 표현·추정으로 치우치는 **편향(Bias)**이 발생할 수 있습니다.
- **수동 검토 후 적용**: 본 도구는 `git push`나 GitHub PR 자동 생성을 수행하지 않으며, 개발자가 `git diff`와 대조해 사실·의도·보안을 직접 검토한 뒤 적용해야 합니다.
- **민감정보 유출 가능 상황과 방지 방안**:
  - **발생 상황**: 디버깅 중 코드에 API Key를 임시 하드코딩한 경우, `.gitignore` 누락으로 `.env`·인증서·DB 접속 설정이 추적된 경우, 테스트 더미 데이터에 실제 이메일·전화번호 등 개인정보가 포함된 경우 `git diff`를 통해 외부 AI 서버로 전송될 수 있습니다.
  - **방지 방안**: ① `.gitignore`에 `.env`·민감 설정 파일 등록, ② `--safe-mode`로 API Key·토큰·비밀번호·이메일 정규식 마스킹(`mask_sensitive_info`) 및 전송량 제한(`--max-files`, `--max-lines`) 적용, ③ 팀 환경에서는 `pre-commit` 비밀 탐지 훅(gitleaks 등) 병행을 권장합니다.

### 7-5. 팀 프로젝트 적용 시 개선 우선순위 및 근거
1. **1순위 — 대용량 lock·빌드 산출물 자동 제외 필터**: `package-lock.json`, `poetry.lock`, `dist/` 등 자동 생성 파일이 diff 상단을 차지하면 핵심 비즈니스 코드 맥락이 잘리고 토큰 비용이 급증하므로 가장 먼저 제외 필터를 적용해야 합니다.
2. **2순위 — 팀 컨벤션 템플릿(`.github/pull_request_template.md`) 연동**: 팀마다 다른 커밋 prefix·이슈 키(Jira 등)·PR 체크리스트 양식을 설정 파일로 읽어 프롬프트에 자동 반영하면 협업 도입 효과가 가장 큽니다.
3. **3순위 — `--safe-mode` 기본 활성화(Opt-out 전환)**: 개인 학습 환경과 달리 팀 실무에서는 한 명의 실수로 민감정보가 외부 API로 전송될 수 있으므로, 기본값을 안전 모드 ON으로 두는 것이 운영상 안전합니다.
