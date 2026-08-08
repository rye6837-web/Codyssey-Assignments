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
        """퀴즈 게임 객체를 초기화하고 기존 데이터를 불러온다."""
        self.data_file = data_file
        self.quizzes: list[Quiz] = []
        self.best_score: int = 0
        self.load_data()

    def save_data(self) -> None:
        """현재 퀴즈 목록과 최고 점수를 state.json 파일에 UTF-8로 저장한다."""
        data = {
            "quizzes": [quiz.to_dict() for quiz in self.quizzes],
            "best_score": self.best_score,
        }
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except OSError as e:
            print(f"\n⚠️ 데이터 저장 중 파일 오류가 발생했습니다: {e}")

    def load_data(self) -> None:
        """state.json 파일에서 데이터를 불러오거나, 없거나 손상된 경우 기본값으로 복구한다."""
        if not os.path.exists(self.data_file):
            self.quizzes = get_default_quizzes()
            self.best_score = 0
            self.save_data()
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.quizzes = [Quiz.from_dict(item) for item in data.get("quizzes", [])]
            self.best_score = int(data.get("best_score", 0))
            if not self.quizzes:
                self.quizzes = get_default_quizzes()
        except (json.JSONDecodeError, KeyError, TypeError, ValueError, OSError) as e:
            print(f"\n⚠️ 데이터 파일({self.data_file})이 손상되어 기본 데이터로 복구합니다. ({e})")
            self.quizzes = get_default_quizzes()
            self.best_score = 0
            self.save_data()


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

    def get_valid_integer(self, prompt: str, min_val: int, max_val: int) -> int:
        """지정된 범위 내의 유효한 정수를 입력받는다.

        Args:
            prompt (str): 사용자에게 보여줄 입력 안내 문구
            min_val (int): 허용 최소 정수
            max_val (int): 허용 최대 정수

        Returns:
            int: 검증된 유효한 정수
        """
        while True:
            raw_input = input(prompt).strip()
            if not raw_input:
                print(f"⚠️ 빈 입력입니다. {min_val}-{max_val} 사이의 숫자를 입력하세요.")
                continue

            try:
                val = int(raw_input)
            except ValueError:
                print(f"⚠️ 잘못된 입력입니다. {min_val}-{max_val} 사이의 숫자를 입력하세요.")
                continue

            if min_val <= val <= max_val:
                return val
            print(f"⚠️ 범위를 벗어났습니다. {min_val}-{max_val} 사이의 숫자를 입력하세요.")

    def play_quizzes(self) -> None:
        """퀴즈를 순차적으로 출제하고 채점 및 최고 점수를 갱신한다."""
        if not self.quizzes:
            print("\n⚠️ 등록된 퀴즈가 없습니다. 먼저 퀴즈를 추가해주세요!\n")
            return

        total_questions = len(self.quizzes)
        correct_count = 0

        print(f"\n📝 퀴즈를 시작합니다! (총 {total_questions}문제)")
        print("-" * 40)

        for idx, quiz in enumerate(self.quizzes, start=1):
            quiz.display(idx)
            user_choice = self.get_valid_integer(" 정답 입력: ", 1, 4)

            if quiz.is_correct(user_choice):
                print(" ✅ 정답입니다!")
                correct_count += 1
            else:
                print(f" ❌ 오답입니다! (정답: {quiz.answer}번 {quiz.choices[quiz.answer - 1]})")
            print("-" * 40)

        score = int((correct_count / total_questions) * 100)
        print("\n" + "=" * 40)
        print(f" 🏆 결과: {total_questions}문제 중 {correct_count}문제 정답! ({score}점)")

        if score > self.best_score:
            self.best_score = score
            print(" 🎉 새로운 최고 점수입니다!")
        print("=" * 40 + "\n")

    def add_quiz(self) -> None:
        """사용자로부터 새 퀴즈의 문제, 4개 선택지, 정답 번호를 입력받아 추가한다."""
        print("\n📌 새로운 퀴즈를 추가합니다.")
        print("-" * 40)

        # 문제 입력
        while True:
            question = input("문제를 입력하세요: ").strip()
            if question:
                break
            print("⚠️ 문제 지문은 비워둘 수 없습니다.")

        # 4개의 선택지 입력
        choices: list[str] = []
        for i in range(1, 5):
            while True:
                choice_text = input(f"선택지 {i}: ").strip()
                if choice_text:
                    choices.append(choice_text)
                    break
                print(f"⚠️ 선택지 {i}의 내용은 비워둘 수 없습니다.")

        # 정답 번호 입력
        answer = self.get_valid_integer("정답 번호 (1-4): ", 1, 4)

        # 퀴즈 등록 및 저장
        new_quiz = Quiz(question=question, choices=choices, answer=answer)
        self.quizzes.append(new_quiz)
        self.save_data()

        print("\n✅ 퀴즈가 추가되었습니다!\n")

    def list_quizzes(self) -> None:
        """등록된 퀴즈 목록을 번호와 함께 출력한다."""
        if not self.quizzes:
            print("\n⚠️ 등록된 퀴즈가 없습니다.\n")
            return

        print(f"\n📋 등록된 퀴즈 목록 (총 {len(self.quizzes)}개)")
        print("-" * 40)
        for idx, quiz in enumerate(self.quizzes, start=1):
            print(f" [{idx}] {quiz.question}")
        print("-" * 40 + "\n")

    def show_score(self) -> None:
        """현재까지의 최고 점수를 출력한다."""
        print("\n" + "=" * 40)
        if self.best_score == 0:
            print(" 🏆 최고 점수: 아직 등록된 최고 점수가 없습니다. (0점)")
        else:
            print(f" 🏆 최고 점수: {self.best_score}점")
        print("=" * 40 + "\n")

    def run(self) -> None:
        """게임의 메인 루프를 실행한다."""
        try:
            while True:
                self.display_menu()
                choice = input(" 선택: ").strip()

                if choice == "1":
                    self.play_quizzes()
                elif choice == "2":
                    self.add_quiz()
                elif choice == "3":
                    self.list_quizzes()
                elif choice == "4":
                    self.show_score()
                elif choice == "5":
                    print("\n👋 퀴즈 게임을 종료합니다. 이용해주셔서 감사합니다!")
                    self.save_data()
                    break
                else:
                    print("\n⚠️ 잘못된 입력입니다. 1-5 사이의 숫자를 입력하세요.\n")
        except (KeyboardInterrupt, EOFError):
            print("\n\n⚠️ 프로그램이 강제 중단 신호를 감지했습니다.")
            print("💾 현재 데이터를 안전하게 저장하고 프로그램을 종료합니다.")
            self.save_data()
            print("👋 이용해주셔서 감사합니다!\n")


def main() -> None:
    """프로그램 진입점."""
    game = QuizGame()
    game.run()


if __name__ == "__main__":
    main()
