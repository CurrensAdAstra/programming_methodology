"""4주차 실습 4 - due_date.py의 테스트(TDD 예시 풀이). 자료 버전: 0.3.0

테스트는 실습 문서에 적힌 순서대로, 하나씩 추가하며 썼다.
실행: python -m pytest -q test_due_date.py
"""
from datetime import date

import pytest

from due_date import due_date

NO_CLOSED_DAYS: set[date] = set()


def test_due_date_is_loan_days_later():
    """1단계: 월요일에 14일 빌리면 2주 뒤 월요일."""
    assert due_date(date(2026, 3, 2), 14, NO_CLOSED_DAYS) == date(2026, 3, 16)


def test_saturday_moves_to_monday():
    """2단계: 반납일이 토요일이면 월요일로."""
    assert due_date(date(2026, 3, 14), 14, NO_CLOSED_DAYS) == date(2026, 3, 30)


def test_sunday_moves_to_monday():
    """3단계: 반납일이 일요일이면 월요일로."""
    assert due_date(date(2026, 3, 15), 14, NO_CLOSED_DAYS) == date(2026, 3, 30)


def test_closed_weekday_moves_to_next_day():
    """4단계: 반납일이 평일 휴관일이면 다음 날로."""
    assert due_date(date(2026, 4, 21), 14, {date(2026, 5, 5)}) == date(2026, 5, 6)


def test_closed_friday_moves_past_weekend():
    """5단계: 금요일 휴관이면 주말을 건너 월요일로."""
    assert due_date(date(2026, 5, 1), 14, {date(2026, 5, 15)}) == date(2026, 5, 18)


def test_consecutive_closed_days():
    """6단계: 휴관이 사흘 이어지고 주말이 붙으면 그다음 월요일로."""
    closed = {date(2026, 9, 24), date(2026, 9, 25), date(2026, 9, 26)}
    assert due_date(date(2026, 9, 10), 14, closed) == date(2026, 9, 28)


@pytest.mark.parametrize("loan_days", [0, -3])
def test_loan_days_must_be_positive(loan_days):
    """7단계: 대출 기간이 1일 미만이면 거부한다."""
    with pytest.raises(ValueError):
        due_date(date(2026, 3, 2), loan_days, NO_CLOSED_DAYS)
