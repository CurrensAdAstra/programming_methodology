"""실습 1: 할인 전략. 자료 버전: 0.3.0"""
import pytest

import orders
from orders import Customer, LineItem, Order, best_promo, bulk_item_promo, gold_member_promo, large_order_promo

KIM = Customer("김하늘", "gold")
LEE = Customer("이도윤", "basic")

BOOKS = [LineItem("코드 컴플리트", 35_000, 1), LineItem("리팩터링", 32_000, 1)]  # 67,000원
PENS = [LineItem("볼펜", 1_000, 10), LineItem("공책", 2_000, 2)]  # 14,000원. 볼펜 10개
VARIETY = [LineItem(name, 3_000, 1) for name in ["연필", "지우개", "자", "풀", "가위"]]  # 15,000원. 5종


def test_order_without_promotion():
    assert Order(LEE, BOOKS).due() == 67_000


@pytest.mark.parametrize("customer, expected", [(KIM, 63_650), (LEE, 67_000)], ids=["gold", "basic"])
def test_gold_member_promo(customer, expected):
    assert Order(customer, BOOKS, gold_member_promo).due() == expected


def test_bulk_item_promo():
    assert Order(LEE, PENS, bulk_item_promo).due() == 13_000


def test_large_order_promo():
    assert Order(LEE, VARIETY, large_order_promo).due() == 13_950


@pytest.mark.parametrize(
    "customer, items, expected",
    [(KIM, BOOKS, 63_650), (KIM, PENS, 13_000), (KIM, VARIETY, 13_950), (LEE, BOOKS, 67_000)],
    ids=["gold-wins", "bulk-wins", "large-wins", "none"],
)
def test_best_promo_picks_the_largest_discount(customer, items, expected):
    assert Order(customer, items, best_promo).due() == expected


def test_any_function_can_be_a_promotion():
    assert Order(LEE, BOOKS, lambda order: 2_000).due() == 65_000


def test_discount_never_exceeds_subtotal():
    assert Order(LEE, PENS, lambda order: 1_000_000).due() == 0


def test_best_promo_sees_new_promotions(monkeypatch):
    def first_order_promo(order):
        return 5_000

    monkeypatch.setattr(orders, "PROMOTIONS", [*orders.PROMOTIONS, first_order_promo])
    assert Order(LEE, BOOKS, best_promo).due() == 62_000
