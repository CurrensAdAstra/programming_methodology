"""1주차 실습 테스트. 자료 버전: 0.3.0

같은 테스트를 grades_a와 grades_b에 똑같이 적용한다.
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
    [(100, "A"), (90, "A"), (89, "B"), (80, "B"), (79, "C"), (70, "C"), (60, "D"), (59, "F"), (0, "F")],
)
def test_letter_grade(grades, score, letter):
    assert grades.letter_grade(score) == letter


def test_summarize(grades):
    average, distribution = grades.summarize([95, 85, 75, 65, 55])
    assert average == 75.0
    assert distribution == {"A": 1, "B": 1, "C": 1, "D": 1, "F": 1}
