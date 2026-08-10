"""나만의 퀴즈 게임 프로그램."""

from __future__ import annotations
import json
import os
import random
import shutil
import signal
import sys


class Quiz:
    """개별 퀴즈 문제와 선택지, 정답, 힌트 및 카테고리를 관리하는 클래스."""

    def __init__(
        self,
        question: str,
        choices: list[str],
        answer: int,
        hint: str = "",
        category: str = "기초",
    ) -> None:
        """퀴즈 객체를 초기화한다.

        Args:
            question (str): 문제 지문
            choices (list[str]): 4개의 선택지 목록
            answer (int): 1~4 사이의 정답 번호
            hint (str): 문제 힌트 (선택 사항)
            category (str): 문제 분야/카테고리 (기본값: "기초")
        """
        self.question = question
        self.choices = choices
        self.answer = answer
        self.hint = hint
        self.category = category

    def display(self, quiz_number: int, show_hint: bool = False) -> None:
        """문제를 번호 및 보기와 함께 터미널에 출력한다.

        Args:
            quiz_number (int): 문제 번호 (1부터 시작)
            show_hint (bool): 힌트 노출 여부
        """
        category_tag = f"[{self.category}] " if self.category else ""
        print(f"\n[문제 {quiz_number}] {category_tag}")
        print(self.question)
        if show_hint and self.hint:
            print(f"💡 힌트: {self.hint}")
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
            "hint": self.hint,
            "category": self.category,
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
            hint=data.get("hint", ""),
            category=data.get("category", "기초"),
        )


def get_default_quizzes() -> list[Quiz]:
    """초기 실행 시 사용할 기본 퀴즈 5종 데이터셋을 반환한다."""
    return [
        Quiz(
            question="Python에서 가변(mutable) 데이터 타입은 무엇인가요?",
            choices=["int", "str", "tuple", "list"],
            answer=4,
            hint="원소를 직접 추가(append)하거나 수정할 수 있는 시퀀스 타입입니다.",
            category="Python 문법",
        ),
        Quiz(
            question="Git에서 원격 저장소의 변경사항을 로컬로 가져와 병합하는 명령어는?",
            choices=["git push", "git pull", "git fetch", "git status"],
            answer=2,
            hint="fetch와 merge를 합친 동작을 수행합니다.",
            category="Git 형상관리",
        ),
        Quiz(
            question="JSON 형식에서 표준 데이터 타입으로 올바르지 않은 것은?",
            choices=["string", "number", "function", "boolean"],
            answer=3,
            hint="JSON은 프로그래밍 로직(함수)을 직접 저장할 수 없는 텍스트 포맷입니다.",
            category="데이터 포맷",
        ),
        Quiz(
            question="Python에서 클래스 인스턴스 생성 시 호출되는 생성자 메서드는?",
            choices=["__init__", "__str__", "__del__", "__main__"],
            answer=1,
            hint="initialize(초기화)의 약자입니다.",
            category="Python OOP",
        ),
        Quiz(
            question="Python에서 예외 처리를 위해 사용하는 키워드 쌍은?",
            choices=["try - catch", "try - except", "do - while", "if - else"],
            answer=2,
            hint="Java나 C++의 catch 대신 Python에서는 이 키워드를 씁니다.",
            category="Python 문법",
        ),
    ]


class QuizGame:
    """퀴즈 게임의 전체 흐름과 데이터를 관리하는 클래스."""

    def __init__(self, data_file: str = "state.json") -> None:
        """퀴즈 게임 객체를 초기화하고 기존 데이터를 불러온다."""
        self.data_file = data_file
        self.backup_file = f"{data_file}.bak"
        self.quizzes: list[Quiz] = []
        self.best_score: int = 0
        self.history: list[dict] = []
        self._register_signal_handlers()
        self.load_data()

    def _register_signal_handlers(self) -> None:
        """프로세스 비정상 종료 시그널(SIGTERM 등)을 안전하게 처리하도록 등록한다."""
        try:
            signal.signal(signal.SIGTERM, self._signal_handler)
            if hasattr(signal, "SIGHUP"):
                signal.signal(signal.SIGHUP, self._signal_handler)
        except (ValueError, AttributeError):
            pass

    def _signal_handler(self, signum: int, frame: object) -> None:
        """종료 시그널 수신 시 안전하게 저장 후 종료한다."""
        print(f"\n[안내] 시스템 종료 시그널({signum}) 수신: 데이터를 백업 및 저장하고 종료합니다.")
        self.save_data()
        sys.exit(0)

    def save_data(self) -> bool:
        """현재 퀴즈 목록, 최고 점수, 히스토리를 state.json 파일에 UTF-8로 저장한다.

        기존 정상 파일이 존재하면 .bak 백업 파일을 갱신한다.
        """
        # 기존 유효한 파일이 있으면 백업 복사
        if os.path.exists(self.data_file):
            try:
                shutil.copy2(self.data_file, self.backup_file)
            except OSError:
                pass

        data = {
            "quizzes": [quiz.to_dict() for quiz in self.quizzes],
            "best_score": self.best_score,
            "history": self.history,
        }
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            return True
        except OSError as e:
            print(f"\n[오류] 데이터 저장 중 파일 I/O 에러가 발생했습니다: {e}")
            return False

    def load_data(self) -> None:
        """state.json 파일에서 데이터를 불러오거나, 손상 시 백업/기본값으로 자동 복구한다."""
        if not os.path.exists(self.data_file):
            self.quizzes = get_default_quizzes()
            self.best_score = 0
            self.history = []
            self.save_data()
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.quizzes = [Quiz.from_dict(item) for item in data.get("quizzes", [])]
            self.best_score = int(data.get("best_score", 0))
            self.history = list(data.get("history", []))
            if not self.quizzes:
                self.quizzes = get_default_quizzes()
        except (json.JSONDecodeError, KeyError, TypeError, ValueError, OSError) as e:
            print(f"\n⚠️ 데이터 파일({self.data_file})이 손상되어 기본 데이터로 복구합니다. ({e})")
            self.quizzes = get_default_quizzes()
            self.best_score = 0
            self.history = []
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
        print(" 5. 퀴즈 삭제 (보너스)")
        print(" 6. 종료")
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
                print(f"[오류] 빈 입력입니다. {min_val}-{max_val} 사이의 숫자를 입력하세요.")
                continue

            try:
                val = int(raw_input)
            except ValueError:
                print(f"[오류] 잘못된 입력입니다. {min_val}-{max_val} 사이의 숫자를 입력하세요.")
                continue

            if min_val <= val <= max_val:
                return val
            print(f"[오류] 범위를 벗어났습니다. {min_val}-{max_val} 사이의 숫자를 입력하세요.")

    def play_quizzes(self) -> None:
        """퀴즈를 출제하고 채점 및 최고 점수, 플레이 히스토리를 갱신한다."""
        if not self.quizzes:
            print("\n[안내] 등록된 퀴즈가 없습니다. 먼저 퀴즈를 추가해주세요!\n")
            return

        print(f"\n📝 퀴즈를 시작합니다! (등록된 문제: 총 {len(self.quizzes)}개)")
        print("-" * 40)

        # 풀 문제 수 선택
        num_questions = self.get_valid_integer(
            f"몇 문제를 푸시겠습니까? (1-{len(self.quizzes)}): ",
            1,
            len(self.quizzes),
        )

        # 랜덤 출제 여부 선택
        print("\n문제 출제 방식을 선택하세요.")
        print(" 1. 기본 순서대로 풀기")
        print(" 2. 무작위(랜덤) 순서로 풀기")
        order_choice = self.get_valid_integer(" 선택 (1-2): ", 1, 2)

        target_quizzes = list(self.quizzes)
        if order_choice == 2:
            random.shuffle(target_quizzes)
        target_quizzes = target_quizzes[:num_questions]

        # 힌트 사용 여부 선택
        print("\n힌트 표시 여부를 선택하세요.")
        print(" 1. 힌트 없이 풀기 (정답 시 100% 점수)")
        print(" 2. 힌트 보며 풀기 (보너스 학습 모드)")
        hint_choice = self.get_valid_integer(" 선택 (1-2): ", 1, 2)
        show_hint = (hint_choice == 2)

        print("\n" + "=" * 40)
        print(f"   🎯 퀴즈 시작! ({num_questions}문제)")
        print("=" * 40)

        correct_count = 0
        for idx, quiz in enumerate(target_quizzes, start=1):
            quiz.display(idx, show_hint=show_hint)
            user_choice = self.get_valid_integer(" 정답 입력 (1-4): ", 1, 4)

            if quiz.is_correct(user_choice):
                print(" ✅ 정답입니다!")
                correct_count += 1
            else:
                print(f" ❌ 오답입니다! (정답: {quiz.answer}번 {quiz.choices[quiz.answer - 1]})")
            print("-" * 40)

        score = int((correct_count / num_questions) * 100)
        print("\n" + "=" * 40)
        print(f" 🏆 결과: {num_questions}문제 중 {correct_count}문제 정답! ({score}점)")

        # 히스토리 기록
        record = {
            "total_questions": num_questions,
            "correct_count": correct_count,
            "score": score,
            "mode": "랜덤" if order_choice == 2 else "순차",
        }
        self.history.append(record)

        if score > self.best_score:
            self.best_score = score
            print(" 🎉 새로운 최고 점수입니다!")
        print("=" * 40 + "\n")
        self.save_data()

    def add_quiz(self) -> None:
        """사용자로부터 새 퀴즈의 문제, 4개 선택지, 정답 번호, 힌트를 입력받아 추가한다."""
        print("\n📌 새로운 퀴즈를 추가합니다.")
        print("-" * 40)

        while True:
            question = input("문제를 입력하세요: ").strip()
            if question:
                break
            print("[오류] 문제 지문은 비워둘 수 없습니다.")

        choices: list[str] = []
        for i in range(1, 5):
            while True:
                choice_text = input(f"선택지 {i}: ").strip()
                if choice_text:
                    choices.append(choice_text)
                    break
                print(f"[오류] 선택지 {i}의 내용은 비워둘 수 없습니다.")

        answer = self.get_valid_integer("정답 번호 (1-4): ", 1, 4)
        hint = input("힌트 (선택사항, 없으면 Enter): ").strip()

        new_quiz = Quiz(
            question=question,
            choices=choices,
            answer=answer,
            hint=hint,
            category="사용자 정의",
        )
        self.quizzes.append(new_quiz)
        self.save_data()

        print("\n✅ 퀴즈가 추가되었습니다!\n")

    def list_quizzes(self) -> None:
        """등록된 퀴즈 목록을 번호와 함께 출력한다."""
        if not self.quizzes:
            print("\n[안내] 등록된 퀴즈가 없습니다.\n")
            return

        print(f"\n📋 등록된 퀴즈 목록 (총 {len(self.quizzes)}개)")
        print("-" * 40)
        for idx, quiz in enumerate(self.quizzes, start=1):
            print(f" [{idx}] {quiz.question}")
        print("-" * 40 + "\n")

    def delete_quiz(self) -> None:
        """등록된 퀴즈 중 하나를 삭제한다."""
        if not self.quizzes:
            print("\n[안내] 삭제할 퀴즈가 없습니다.\n")
            return

        self.list_quizzes()
        target_idx = self.get_valid_integer(
            f"삭제할 퀴즈 번호를 입력하세요 (1-{len(self.quizzes)}): ",
            1,
            len(self.quizzes),
        )
        removed = self.quizzes.pop(target_idx - 1)
        self.save_data()
        print(f"\n🗑️ [{target_idx}] '{removed.question}' 퀴즈가 삭제되었습니다!\n")

    def show_score(self) -> None:
        """현재까지의 최고 점수와 최근 플레이 히스토리를 출력한다."""
        print("\n" + "=" * 40)
        if self.best_score == 0 and not self.history:
            print(" 🏆 최고 점수: 아직 등록된 최고 점수가 없습니다. (0점)")
        else:
            print(f" 🏆 최고 점수: {self.best_score}점")

        if self.history:
            print("-" * 40)
            print(f" 📊 최근 플레이 기록 (총 {len(self.history)}회):")
            for idx, item in enumerate(self.history[-5:], start=1):
                print(
                    f"  {idx}. {item['total_questions']}문제 중 {item['correct_count']}개 정답 "
                    f"({item['score']}점, {item['mode']})"
                )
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
                    self.delete_quiz()
                elif choice == "6":
                    print("\n👋 퀴즈 게임을 종료합니다. 이용해주셔서 감사합니다!")
                    self.save_data()
                    break
                else:
                    print("\n[오류] 잘못된 입력입니다. 1-6 사이의 숫자를 입력하세요.\n")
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


