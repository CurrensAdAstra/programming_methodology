"""10주차 실습 3 - 새 설계가 예전 코드와 같은 요금을 내는지 확인한다. 자료 버전: 0.3.0

실행: python -m pytest -q test_same_as_legacy.py
하루(24시간) 안의 주차만 비교한다. 하루를 넘기면 예전 코드가 틀린다(실습 1).
"""
from datetime import datetime

import pytest

import legacy_parking as legacy
from parking import COMPACT, ELECTRIC, Ticket, parking_fee

PERIODS = [
    (datetime(2026, 3, 2, 9, 0), datetime(2026, 3, 2, 9, 20)),  # 20분
    (datetime(2026, 3, 2, 9, 0), datetime(2026, 3, 2, 9, 31)),  # 31분
    (datetime(2026, 3, 2, 9, 0), datetime(2026, 3, 2, 10, 45)),  # 1시간 45분
    (datetime(2026, 3, 2, 23, 30), datetime(2026, 3, 3, 0, 40)),  # 자정을 넘김
    (datetime(2026, 3, 2, 8, 0), datetime(2026, 3, 2, 22, 0)),  # 최대 요금
]

CARS = [
    (legacy.Car, ()),
    (legacy.CompactCar, (COMPACT,)),
    (legacy.ElectricCar, (ELECTRIC,)),
    (legacy.ElectricCompactCar, (COMPACT, ELECTRIC)),
]


@pytest.mark.parametrize(("entered_at", "exited_at"), PERIODS)
@pytest.mark.parametrize(("legacy_class", "discounts"), CARS)
def test_same_fee_as_legacy(entered_at, exited_at, legacy_class, discounts):
    expected = legacy.parking_fee(legacy_class("12가3456"), {"in": entered_at, "out": exited_at})
    assert parking_fee(Ticket("12가3456", entered_at, exited_at), discounts) == expected
