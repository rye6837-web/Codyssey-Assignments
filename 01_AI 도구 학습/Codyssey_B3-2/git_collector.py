import subprocess
import sys


def get_git_status():
    result = subprocess.run(
        ["git", "status", "--short"],
        capture_output=True,
        text=True,
    )
    return result.stdout


def get_current_branch():
    result = subprocess.run(
        ["git", "branch", "--show-current"],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() or "(detached)"


def get_git_diff():
    # unstaged(작업 트리)와 staged(git add 이후) 변경 사항을 모두 수집
    unstaged = subprocess.run(
        ["git", "diff"],
        capture_output=True,
        text=True,
    ).stdout
    staged = subprocess.run(
        ["git", "diff", "--staged"],
        capture_output=True,
        text=True,
    ).stdout

    parts = [part.strip("\n") for part in (staged, unstaged) if part.strip()]
    return "\n".join(parts)


def collect_changes():
    diff = get_git_diff()
    if not diff.strip():
        print("[INFO] 변경 사항이 없습니다. 커밋/PR 초안을 생성하지 않고 종료합니다.")
        sys.exit(0)

    status = get_git_status()
    changed_files = len([line for line in status.splitlines() if line.strip()])
    branch = get_current_branch()
    return status, diff, changed_files, branch
