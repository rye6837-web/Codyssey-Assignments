"""퀴즈 게임의 주요 기능이 정상 작동하는지 확인하는 테스트 스크립트."""

import json
import os
from main import Quiz, QuizGame, get_default_quizzes


def run_test(test_name, condition, error_message=""):
    """조건이 참인지 검사하고 결과를 보기 쉽게 출력하는 간단한 함수."""
    if condition:
        print(f"  ✅ [통과] {test_name}")
        return True
    else:
        print(f"  ❌ [실패] {test_name} - {error_message}")
        return False


def test_main():
    print("=" * 50)
    print("🚀 퀴즈 게임 기본 기능 테스트 시작")
    print("=" * 50)

    test_file = "test_state.json"
    backup_file = f"{test_file}.bak"

    # 이전 테스트용 임시 파일이 남아있다면 정리
    if os.path.exists(test_file):
        os.remove(test_file)
    if os.path.exists(backup_file):
        os.remove(backup_file)

    passed_count = 0
    total_tests = 0

    # ----------------------------------------------------
    # 테스트 1: 개별 퀴즈(Quiz) 객체 동작 검증
    # ----------------------------------------------------
    print("\n[1] 퀴즈 문제 객체 및 정답 확인 테스트")
    quiz = Quiz(
        question="Python의 기본 리스트 추가 메서드는?",
        choices=["push()", "add()", "append()", "insert()"],
        answer=3,
        hint="끝에 원소를 덧붙입니다.",
    )

    total_tests += 1
    if run_test("정답(3번) 입력 시 일치 확인", quiz.is_correct(3)):
        passed_count += 1

    total_tests += 1
    if run_test("오답(1번) 입력 시 불일치 확인", not quiz.is_correct(1)):
        passed_count += 1

    # ----------------------------------------------------
    # 테스트 2: 기본 퀴즈 데이터 및 게임 초기화 검증
    # ----------------------------------------------------
    print("\n[2] 게임 데이터 초기화 및 로드 테스트")
    game = QuizGame(data_file=test_file)

    total_tests += 1
    if run_test("기본 퀴즈 5개 자동 생성 확인", len(game.quizzes) == 5):
        passed_count += 1

    total_tests += 1
    if run_test("초기 최고 점수 0점 확인", game.best_score == 0):
        passed_count += 1

    total_tests += 1
    if run_test("데이터 파일(test_state.json) 생성 확인", os.path.exists(test_file)):
        passed_count += 1

    # ----------------------------------------------------
    # 테스트 3: 퀴즈 추가 및 삭제 기능 검증
    # ----------------------------------------------------
    print("\n[3] 퀴즈 추가 및 삭제 테스트")
    new_quiz = Quiz(
        question="파이썬의 창시자는 누구일까요?",
        choices=["리누스 토르발스", "귀도 반 로섬", "제임스 고슬링", "데니스 리치"],
        answer=2,
        hint="자비로운 종신독재자(BDFL)",
    )
    game.quizzes.append(new_quiz)
    game.save_data()

    total_tests += 1
    if run_test("퀴즈 추가 후 총 개수(6개) 확인", len(game.quizzes) == 6):
        passed_count += 1

    # 삭제 테스트
    removed = game.quizzes.pop()
    game.save_data()

    total_tests += 1
    if run_test("퀴즈 삭제 후 총 개수(5개) 복원 확인", len(game.quizzes) == 5 and removed.question == "파이썬의 창시자는 누구일까요?"):
        passed_count += 1

    # ----------------------------------------------------
    # 테스트 4: 점수 기록 및 최고 점수 갱신 검증
    # ----------------------------------------------------
    print("\n[4] 점수 저장 및 최고 점수 갱신 테스트")
    game.best_score = 80
    game.history.append({
        "total_questions": 5,
        "correct_count": 4,
        "score": 80,
        "mode": "순차",
    })
    game.save_data()

    # 새 게임 객체로 불러와서 유지되는지 확인
    loaded_game = QuizGame(data_file=test_file)

    total_tests += 1
    if run_test("저장된 최고 점수(80점) 정상 불러오기", loaded_game.best_score == 80):
        passed_count += 1

    total_tests += 1
    if run_test("플레이 히스토리 기록 정상 불러오기", len(loaded_game.history) == 1):
        passed_count += 1

    # ----------------------------------------------------
    # 테스트 5: 잘못된/손상된 JSON 파일 자동 복구 검증
    # ----------------------------------------------------
    print("\n[5] 손상된 데이터 파일 복구 테스트")
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("{ invalid json format ... ")

    recovered_game = QuizGame(data_file=test_file)

    total_tests += 1
    if run_test("손상 파일 감지 시 기본 5개 퀴즈로 자동 복구", len(recovered_game.quizzes) == 5):
        passed_count += 1

    # 테스트 후 임시 파일 정리
    if os.path.exists(test_file):
        os.remove(test_file)
    if os.path.exists(backup_file):
        os.remove(backup_file)

    # ----------------------------------------------------
    # 최종 결과 출력
    # ----------------------------------------------------
    print("\n" + "=" * 50)
    print(f"📊 테스트 결과: 총 {total_tests}개 중 {passed_count}개 성공!")
    if passed_count == total_tests:
        print("🎉 모든 테스트를 성공적으로 통과했습니다!")
    else:
        print("⚠️ 일부 테스트가 실패했습니다. 코드를 확인해주세요.")
    print("=" * 50)


if __name__ == "__main__":
    test_main()
