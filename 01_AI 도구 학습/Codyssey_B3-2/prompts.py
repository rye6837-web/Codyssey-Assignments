def build_commit_prompt(status, diff):
    return f"""아래 git status와 git diff를 보고 커밋 메시지를 작성해줘.

규칙:
- 첫 줄은 커밋 제목 1줄 (50자 이내 권장, 최대 72자)
- feat/fix/docs/refactor/chore 등 Conventional Commits prefix 사용
- 본문은 빈 줄 1개 뒤에 작성하며, 변경된 파일(또는 모듈) 1~3개와 핵심 변경 사항을 불릿(-)으로 요약
- 불필요한 인사말, 설명, 마크다운 코드블록(```) 없이 커밋 메시지만 출력

git status:
{status}

git diff:
{diff}
"""


def build_pr_prompt(status, diff):
    return f"""아래 git status와 git diff를 보고 Pull Request 초안을 작성해줘.

규칙:
- 첫 줄은 PR 제목 1줄 (최대 80자, feat/fix/docs/refactor 등 prefix 사용)
- 둘째 줄부터 PR 본문 작성
- 본문에는 반드시 아래 3개 섹션 헤더를 순서대로 포함:
  ## Why
  ## What
  ## How to Test
- 각 섹션에는 최소 1개 이상의 불릿(-) 항목 포함
- 불필요한 인사말, 설명, 마크다운 코드블록(```) 없이 결과만 출력

git status:
{status}

git diff:
{diff}
"""
