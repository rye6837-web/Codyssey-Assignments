import argparse
import sys
from git_collector import collect_changes
from prompts import build_commit_prompt, build_pr_prompt
from formatter import (
    apply_safe_mode,
    mask_sensitive_info,
    validate_commit_message,
    validate_pr_draft,
)
from ai_client import call_ai, validate_api_key, DEFAULT_MODEL


def parse_args():
    parser = argparse.ArgumentParser(
        description="Git 변경사항 기반 커밋 메시지 / PR 초안 자동 생성 CLI 도구"
    )
    parser.add_argument(
        "command",
        choices=["commit", "pr"],
        help="실행할 명령 (commit / pr)",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"사용할 Gemini 모델명 (기본값: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="생성 다양성 조절 값 0.0~1.0 (기본값: 0.7)",
    )
    parser.add_argument(
        "--max-output-tokens",
        "--max-tokens",
        dest="max_output_tokens",
        type=int,
        default=None,
        help="최대 출력 토큰 수 (미지정 시 commit=500, pr=1000)",
    )
    parser.add_argument(
        "--safe-mode",
        action="store_true",
        help="민감정보 마스킹 및 diff 전송량 제한 활성화",
    )
    parser.add_argument(
        "--max-files",
        type=int,
        default=10,
        help="--safe-mode 시 전송할 최대 파일 수 (기본값: 10)",
    )
    parser.add_argument(
        "--max-lines",
        type=int,
        default=200,
        help="--safe-mode 시 전송할 최대 diff 줄 수 (기본값: 200)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if not validate_api_key():
        sys.exit(1)

    status, diff, changed_files, branch = collect_changes()

    print(f"[INFO] 현재 브랜치: {branch}")
    print(f"[INFO] Git status 수집 완료: {changed_files}개 파일 변경 감지")
    print(f"[INFO] Git diff 수집 완료: {len(diff.splitlines())}줄")

    if args.safe_mode:
        status, status_masked = mask_sensitive_info(status)
        diff, summary = apply_safe_mode(
            diff, max_files=args.max_files, max_lines=args.max_lines
        )
        total_masked = status_masked + summary["masked_count"]
        print(
            f"[INFO] Safe-Mode 적용 완료: "
            f"마스킹 {total_masked}건, "
            f"파일 {summary['kept_files']}/{summary['original_files']}개, "
            f"줄 {summary['kept_lines']}/{summary['original_lines']}줄"
        )

    if args.command == "commit":
        max_tokens = args.max_output_tokens or 500
        prompt = build_commit_prompt(status, diff)
        result = call_ai(
            prompt,
            model=args.model,
            temperature=args.temperature,
            max_output_tokens=max_tokens,
        )
        if not result:
            sys.exit(1)

        validated = validate_commit_message(result)
        print("[DONE] 커밋 메시지 생성 완료")
        print("--- Commit Message ---")
        print(validated)
        print("----------------------")

    elif args.command == "pr":
        max_tokens = args.max_output_tokens or 1000
        prompt = build_pr_prompt(status, diff)
        result = call_ai(
            prompt,
            model=args.model,
            temperature=args.temperature,
            max_output_tokens=max_tokens,
        )
        if not result:
            sys.exit(1)

        lines = [line for line in result.strip().splitlines() if line.strip() or True]
        pr_title = lines[0].strip() if lines else ""
        pr_body = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""
        pr_title, pr_body = validate_pr_draft(pr_title, pr_body)

        print("[DONE] PR 초안 생성 완료")
        print("--- PR Title ---")
        print(pr_title)
        print("--- PR Body ---")
        print(pr_body)
        print("----------------")


if __name__ == "__main__":
    main()

