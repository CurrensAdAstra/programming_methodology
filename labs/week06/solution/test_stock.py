"""6주차 실습 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q
예시 풀이: 실습 4의 회귀 테스트가 추가되어 4개가 통과한다.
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


def test_apply_does_not_remember_previous_call():
    """[실습 4] 회귀 테스트: 인자 없이 두 번 호출해도 두 번째 결과에 첫 번째가 섞이지 않는다."""
    apply(["P01,IN,1\n"])
    assert apply(["P01,IN,1\n"]) == {"P01": 1}
