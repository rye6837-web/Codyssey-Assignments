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
