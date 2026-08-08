"""퀴즈 게임의 기능, 예외 처리 및 영속성을 검증하는 자동화 테스트 스크립트."""

import json
import os
import subprocess
import sys


def test_main():
    print("🚀 퀴즈 게임 자동화 테스트 시작...")
    test_json = "test_state.json"
    if os.path.exists(test_json):
        os.remove(test_json)

    # 1. 퀴즈 풀기 및 점수 갱신 테스트
    # 메뉴: 1(풀기) -> 5(문제 수) -> 1(기본 순서) -> 1(힌트 없음) -> 문제1: 4, 문제2: 2, 문제3: 3, 문제4: 1, 문제5: 2 -> 메뉴: 4(점수 확인) -> 메뉴: 6(종료)
    inputs = [
        "1",  # 퀴즈 풀기
        "5",  # 5문제 풀기
        "1",  # 순차 출제
        "1",  # 힌트 없음
        "4",  # 1번 정답 (list)
        "2",  # 2번 정답 (git pull)
        "3",  # 3번 정답 (function)
        "1",  # 4번 정답 (__init__)
        "2",  # 5번 정답 (try - except)
        "4",  # 점수 확인
        "6",  # 종료
    ]
    input_text = "\n".join(inputs) + "\n"

    proc = subprocess.run(
        [sys.executable, "main.py"],
        input=input_text,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "결과: 5문제 중 5문제 정답! (100점)" in proc.stdout, "100점 채점 실패"
    assert "최고 점수: 100점" in proc.stdout, "최고 점수 출력 실패"
    assert os.path.exists("state.json"), "state.json 파일 생성 실패"

    # 2. state.json 내용 검증
    with open("state.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["best_score"] == 100
    assert len(data["quizzes"]) == 5

    # 3. 퀴즈 추가 및 목록 확인 테스트
    # 메뉴: 2(추가) -> 문제 -> 선택지 4개 -> 정답 2 -> 힌트 -> 메뉴: 3(목록) -> 메뉴: 6(종료)
    add_inputs = [
        "2",
        "Python의 창시자는?",
        "리누스 토르발스",
        "귀도 반 로섬",
        "제임스 고슬링",
        "데니스 리치",
        "2",
        "파이썬의 자비로운 종신독재자(BDFL)",
        "3",  # 목록 조회
        "6",  # 종료
    ]
    proc = subprocess.run(
        [sys.executable, "main.py"],
        input="\n".join(add_inputs) + "\n",
        capture_output=True,
        text=True,
        check=True,
    )
    assert "퀴즈가 추가되었습니다!" in proc.stdout
    assert "[6] Python의 창시자는?" in proc.stdout

    with open("state.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data["quizzes"]) == 6

    # 4. 공백 및 잘못된 입력 방어 테스트
    # 잘못된 메뉴 (" 99 ", "abc", ""), 올바른 메뉴 (" 6 ")
    invalid_inputs = [
        " 99 ",
        "abc",
        "",
        " 6 ",
    ]
    proc = subprocess.run(
        [sys.executable, "main.py"],
        input="\n".join(invalid_inputs) + "\n",
        capture_output=True,
        text=True,
        check=True,
    )
    assert "잘못된 입력입니다." in proc.stdout
    assert "퀴즈 게임을 종료합니다." in proc.stdout

    # 5. state.json 손상 복구 테스트
    with open("state.json", "w", encoding="utf-8") as f:
        f.write("{ invalid json data ... ")

    proc = subprocess.run(
        [sys.executable, "main.py"],
        input="3\n6\n",
        capture_output=True,
        text=True,
        check=True,
    )
    assert "손상되어 기본 데이터로 복구합니다" in proc.stdout
    assert "등록된 퀴즈 목록 (총 5개)" in proc.stdout

    print("🎉 모든 자동화 테스트 통과 완료!")


if __name__ == "__main__":
    test_main()
