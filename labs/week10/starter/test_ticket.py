"""10주차 실습 1 - Ticket 클래스 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q test_ticket.py
Ticket을 만들기 전에는 가져오기 오류로 실패한다.
"""
import dataclasses
from datetime import datetime

import pytest

from parking import Ticket


def at(day, hour, minute=0):
    """2026년 3월 day일 hour시 minute분."""
    return datetime(2026, 3, day, hour, minute)


def test_parked_minutes_same_day():
    assert Ticket("12가3456", at(2, 9), at(2, 10, 45)).parked_minutes() == 105


def test_parked_minutes_across_midnight():
    assert Ticket("12가3456", at(2, 23, 30), at(3, 0, 40)).parked_minutes() == 70


def test_parked_minutes_over_a_day():
    """하루를 넘긴 주차도 전체 시간을 센다(25시간 = 1,500분)."""
    assert Ticket("12가3456", at(2, 9), at(3, 10)).parked_minutes() == 1_500


def test_seconds_are_dropped():
    ticket = Ticket("12가3456", datetime(2026, 3, 2, 9, 0, 0), datetime(2026, 3, 2, 9, 30, 59))
    assert ticket.parked_minutes() == 30


def test_exit_before_entry_is_rejected():
    with pytest.raises(ValueError):
        Ticket("12가3456", at(2, 10), at(2, 9))


def test_empty_plate_is_rejected():
    with pytest.raises(ValueError):
        Ticket("", at(2, 9), at(2, 10))


def test_ticket_cannot_be_changed_after_creation():
    ticket = Ticket("12가3456", at(2, 9), at(2, 10))
    with pytest.raises(dataclasses.FrozenInstanceError):
        ticket.exited_at = at(2, 11)  # type: ignore[misc]
