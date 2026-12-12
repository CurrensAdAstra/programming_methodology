"""1주차 실습 테스트. 자료 버전: 0.3.0

같은 테스트를 grades_a와 grades_b에 똑같이 적용한다.
예시 풀이: 실습 3에서 추가한 일관성 테스트가 들어 있고, A+ 신설에 맞춰 기대값을 고쳤다.
실행: python -m pytest -q
"""
import importlib

import pytest


@pytest.fixture(params=["grades_a", "grades_b"])
def grades(request):
    """테스트 하나를 두 모듈에 대해 한 번씩 실행한다."""
    return importlib.import_module(request.param)


@pytest.mark.parametrize(
    ("score", "letter"),
    [(100, "A+"), (90, "A"), (89, "B"), (80, "B"), (79, "C"), (70, "C"), (60, "D"), (59, "F"), (0, "F")],
)
def test_letter_grade(grades, score, letter):
    assert grades.letter_grade(score) == letter


def test_summarize(grades):
    average, distribution = grades.summarize([95, 85, 75, 65, 55])
    assert average == 75.0
    assert distribution == {"A+": 1, "A": 0, "B": 1, "C": 1, "D": 1, "F": 1}


def test_distribution_agrees_with_letter_grade(grades):
    """[실습 3] 분포는 학생 한 명씩 letter_grade로 매긴 등급을 센 것과 같아야 한다."""
    scores = [90, 80, 70, 60, 59]
    _, distribution = grades.summarize(scores)
    for letter in set(distribution) | {grades.letter_grade(score) for score in scores}:
        expected = sum(1 for score in scores if grades.letter_grade(score) == letter)
        assert distribution.get(letter, 0) == expected, letter
