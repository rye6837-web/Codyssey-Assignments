import subprocess
import sys

# subprocess.run()은 텍스트를 화면에 출력하는 대신, result 객체 안에 저장함.
# result.stdout은 "터미널에서 출력할 텍스트를 변수로 꺼낸 것."
# git status 실행
#     ↓
# 결과 텍스트가 result 객체에 저장
#     ↓
# result.stdout으로 꺼냄
#     ↓
# print()로 터미널에 출력



def get_git_status():
    result = subprocess.run(["git", "status"], capture_output=True, text=True)
    return result.stdout

def get_git_diff():
    result = subprocess.run(["git", "diff"], capture_output=True, text=True)
    return result.stdout

def collect_changes():
    diff = get_git_diff()
    if not diff.strip():
        print("[INFO] 변경 사항이 없습니다. 종료합니다.")
        sys.exit(0)
    return get_git_status(), diff

print(get_git_status())
