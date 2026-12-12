"""10주차 실습 3 - 합성으로 만든 할인 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q test_vehicle.py
"""
from datetime import datetime, timedelta

from parking import COMPACT, DISABLED, ELECTRIC, FixedDiscount, Ticket, Vehicle, parking_fee

START = datetime(2026, 3, 2, 9, 0)  # 월요일


def ticket_for(minutes):
    return Ticket("12가3456", START, START + timedelta(minutes=minutes))


def test_no_discount():
    assert parking_fee(ticket_for(60), ()) == 2_500  # 1,000 + 500 × 3


def test_single_discount():
    assert parking_fee(ticket_for(60), (ELECTRIC,)) == 1_750


def test_only_the_best_discount_applies():
    assert parking_fee(ticket_for(60), (COMPACT, ELECTRIC)) == 1_250


def test_disabled_discount():
    assert parking_fee(ticket_for(60), (DISABLED,)) == 500


def test_fee_is_capped_before_discount():
    assert parking_fee(ticket_for(24 * 60), (COMPACT,)) == 10_000


def test_vehicle_holds_its_discounts():
    vehicle = Vehicle("12가3456", (COMPACT, ELECTRIC))
    assert parking_fee(ticket_for(60), vehicle.discounts) == 1_250


def test_new_discount_kind_needs_no_new_class():
    """새 할인이 생겨도 할인율만 다르면 클래스를 새로 만들 필요가 없다."""
    veteran = FixedDiscount("국가유공자", 100)
    assert parking_fee(ticket_for(60), (veteran,)) == 0
