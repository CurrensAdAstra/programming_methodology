"""1주차 실습 4 - 요구사항 변경 테스트. 자료 버전: 0.3.0

변경 요청: 95점 이상은 A+ 등급으로 한다. 나머지 기준은 그대로다.
처음에는 두 모듈 모두 실패한다. 각 모듈을 고치면 그 모듈의 테스트가 통과한다.
실행: python -m pytest -q test_change_request.py
"""
import importlib

import pytest


@pytest.fixture(params=["grades_a", "grades_b"])
def grades(request):
    return importlib.import_module(request.param)


@pytest.mark.parametrize(("score", "letter"), [(100, "A+"), (95, "A+"), (94, "A"), (90, "A"), (89, "B")])
def test_letter_grade_with_a_plus(grades, score, letter):
    assert grades.letter_grade(score) == letter


def test_summarize_with_a_plus(grades):
    _, distribution = grades.summarize([100, 95, 94, 80, 50])
    assert distribution == {"A+": 2, "A": 1, "B": 1, "C": 0, "D": 0, "F": 1}
