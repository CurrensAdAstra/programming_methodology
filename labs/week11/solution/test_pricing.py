"""11주차 실습 2 - 금액 계산 테스트(단일 책임, 개방-폐쇄). 자료 버전: 0.3.0

실행: python -m pytest -q test_pricing.py
파일도 메일도 시계도 없이 금액 계산만 시험한다.
"""
import pytest

from pricing import COUPONS, DELIVERIES, FlatDelivery, Item, NoCoupon, StandardDelivery, order_total, subtotal

BOOKS = [Item("코드 컴플리트 2", 35_000, 1), Item("클린 코드", 12_000, 2)]


def test_subtotal():
    assert subtotal(BOOKS) == 59_000


def test_no_coupon_keeps_amount():
    assert NoCoupon().apply(59_000) == 59_000


def test_percent_coupon_drops_fraction():
    assert COUPONS["WELCOME10"].apply(12_345) == 11_110


@pytest.mark.parametrize(("amount", "fee"), [(29_999, 2_500), (30_000, 0), (45_000, 0)])
def test_standard_delivery_is_free_from_30000(amount, fee):
    assert StandardDelivery().fee(amount) == fee


def test_flat_delivery():
    assert FlatDelivery(4_000).fee(100_000) == 4_000


def test_order_total_uses_amount_after_coupon_for_free_shipping():
    """쿠폰 적용 전 33,000원, 적용 후 29,700원이면 배송비가 붙는다."""
    items = [Item("책", 33_000, 1)]
    assert order_total(items, COUPONS["WELCOME10"], DELIVERIES["standard"]) == 29_700 + 2_500


def test_order_total_with_express():
    assert order_total(BOOKS, NoCoupon(), DELIVERIES["express"]) == 63_000


class ConvenienceStorePickup:
    """pricing.py를 고치지 않고 바깥에서 더한 배송 방법."""

    def fee(self, amount: int) -> int:
        return 1_500


def test_new_delivery_needs_no_change_in_pricing():
    assert order_total(BOOKS, NoCoupon(), ConvenienceStorePickup()) == 60_500
