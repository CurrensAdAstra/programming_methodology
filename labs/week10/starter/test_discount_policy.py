"""10주차 실습 4 - 다형성과 프로토콜 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q test_discount_policy.py
"""
from datetime import datetime

from parking import COMPACT, Discount, Ticket, WeekendDiscount, parking_fee

SATURDAY_9 = datetime(2026, 3, 7, 9, 0)
MONDAY_9 = datetime(2026, 3, 2, 9, 0)


def one_hour_from(entered_at):
    return Ticket("12가3456", entered_at, entered_at.replace(hour=entered_at.hour + 1))


def test_weekend_entry_gets_weekend_discount():
    assert parking_fee(one_hour_from(SATURDAY_9), (WeekendDiscount(),)) == 1_750


def test_weekday_entry_gets_no_weekend_discount():
    assert parking_fee(one_hour_from(MONDAY_9), (WeekendDiscount(),)) == 2_500


def test_best_of_vehicle_and_policy_discounts():
    assert parking_fee(one_hour_from(SATURDAY_9), (COMPACT, WeekendDiscount())) == 1_250


def test_fixed_discount_follows_the_protocol():
    discount: Discount = COMPACT
    assert discount.rate(one_hour_from(MONDAY_9)) == 50


class FreeParking:
    """parking.py를 고치지 않고 바깥에서 만든 할인. Discount를 상속하지 않는다."""

    name = "무료 행사"

    def rate(self, ticket: Ticket) -> int:
        return 100


def test_any_object_with_rate_can_be_a_discount():
    assert parking_fee(one_hour_from(MONDAY_9), (FreeParking(),)) == 0
