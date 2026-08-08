"""나만의 퀴즈 게임 프로그램."""

from __future__ import annotations
import json
import os
import sys


class Quiz:
    """개별 퀴즈 문제와 선택지, 정답을 관리하는 클래스."""

    def __init__(self, question: str, choices: list[str], answer: int) -> None:
        """퀴즈 객체를 초기화한다.

        Args:
            question (str): 문제 지문
            choices (list[str]): 4개의 선택지 목록
            answer (int): 1~4 사이의 정답 번호
        """
        self.question = question
        self.choices = choices
        self.answer = answer

    def display(self, quiz_number: int) -> None:
        """문제를 번호 및 보기와 함께 터미널에 출력한다.

        Args:
            quiz_number (int): 문제 번호 (1부터 시작)
        """
        print(f"\n[문제 {quiz_number}]")
        print(self.question)
        print()
        for idx, choice in enumerate(self.choices, start=1):
            print(f" {idx}. {choice}")
        print()

    def is_correct(self, user_answer: int) -> bool:
        """사용자가 입력한 번호가 정답과 일치하는지 확인한다.

        Args:
            user_answer (int): 사용자가 입력한 번호

        Returns:
            bool: 정답 여부
        """
        return self.answer == user_answer

    def to_dict(self) -> dict:
        """퀴즈 데이터를 딕셔너리 형태로 변환한다."""
        return {
            "question": self.question,
            "choices": self.choices,
            "answer": self.answer,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Quiz:
        """딕셔너리 데이터로부터 Quiz 객체를 생성한다.

        Args:
            data (dict): 퀴즈 데이터 딕셔너리

        Returns:
            Quiz: 생성된 Quiz 인스턴스
        """
        return cls(
            question=data["question"],
            choices=data["choices"],
            answer=data["answer"],
        )


def get_default_quizzes() -> list[Quiz]:
    """초기 실행 시 사용할 기본 퀴즈 5종 데이터셋을 반환한다."""
    return [
        Quiz(
            question="Python에서 가변(mutable) 데이터 타입은 무엇인가요?",
            choices=["int", "str", "tuple", "list"],
            answer=4,
        ),
        Quiz(
            question="Git에서 원격 저장소의 변경사항을 로컬로 가져와 병합하는 명령어는?",
            choices=["git push", "git pull", "git fetch", "git status"],
            answer=2,
        ),
        Quiz(
            question="JSON 형식에서 표준 데이터 타입으로 올바르지 않은 것은?",
            choices=["string", "number", "function", "boolean"],
            answer=3,
        ),
        Quiz(
            question="Python에서 클래스 인스턴스 생성 시 호출되는 생성자 메서드는?",
            choices=["__init__", "__str__", "__del__", "__main__"],
            answer=1,
        ),
        Quiz(
            question="Python에서 예외 처리를 위해 사용하는 키워드 쌍은?",
            choices=["try - catch", "try - except", "do - while", "if - else"],
            answer=2,
        ),
    ]


class QuizGame:
    """퀴즈 게임의 전체 흐름과 데이터를 관리하는 클래스."""

    def __init__(self, data_file: str = "state.json") -> None:
        """퀴즈 게임 객체를 초기화한다."""
        self.data_file = data_file
        self.quizzes: list[Quiz] = get_default_quizzes()
        self.best_score: int = 0

    def display_menu(self) -> None:
        """메인 메뉴 화면을 출력한다."""
        print("=" * 40)
        print("     🎯 나만의 퀴즈 게임 🎯")
        print("=" * 40)
        print(" 1. 퀴즈 풀기")
        print(" 2. 퀴즈 추가")
        print(" 3. 퀴즈 목록")
        print(" 4. 점수 확인")
        print(" 5. 종료")
        print("=" * 40)

    def run(self) -> None:
        """게임의 메인 루프를 실행한다."""
        while True:
            self.display_menu()
            choice = input(" 선택: ").strip()

            if choice == "1":
                print("\n[안내] 퀴즈 풀기 기능이 곧 구현될 예정입니다.")
            elif choice == "2":
                print("\n[안내] 퀴즈 추가 기능이 곧 구현될 예정입니다.")
            elif choice == "3":
                print("\n[안내] 퀴즈 목록 기능이 곧 구현될 예정입니다.")
            elif choice == "4":
                print("\n[안내] 점수 확인 기능이 곧 구현될 예정입니다.")
            elif choice == "5":
                print("\n👋 퀴즈 게임을 종료합니다. 이용해주셔서 감사합니다!")
                break
            else:
                print("\n⚠️ 잘못된 입력입니다. 1-5 사이의 숫자를 입력하세요.\n")


def main() -> None:
    """프로그램 진입점."""
    game = QuizGame()
    game.run()


if __name__ == "__main__":
    main()


