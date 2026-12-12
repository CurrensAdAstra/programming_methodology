"""6주차 실습 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q
시작 코드에서 3개 모두 통과한다. 실습 4에서 회귀 테스트를 추가한다.
"""
import pytest

from stock import apply, parse_line, report


def test_parse_line():
    assert parse_line("P01,IN,5\n") == ("P01", "IN", 5)
    with pytest.raises(ValueError):
        parse_line("P01,IN,0\n")


def test_report_sorted_with_total():
    assert report({"P02": -3, "P01": 5}) == "P01: +5\nP02: -3\n합계: +2"


def test_apply_one_day():
    lines = ["# 주석\n", "P01,IN,5\n", "\n", "P01,OUT,2\n", "P02,IN,1\n"]
    assert apply(lines) == {"P01": 3, "P02": 1}
