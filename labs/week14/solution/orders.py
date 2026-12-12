"""주문과 할인 - 14주차 실습 1 예시 풀이.

자료 버전: 0.3.0

할인은 주문을 받아 할인액을 돌려주는 함수(전략)다. Order는 할인 함수를 받아 두었다가 결제 금액을 계산할 때 쓴다.
결제 금액을 계산하는 절차(due)는 Order에 그대로 있다. 바뀌는 부분(할인)만 밖에서 받는다.
"""
from collections.abc import Callable
from dataclasses import dataclass

Promotion = Callable[["Order"], int]  # 할인 전략: 주문을 받아 할인액(원)을 돌려주는 함수


@dataclass(frozen=True)
class Customer:
    name: str
    grade: str  # "basic" 또는 "gold"


@dataclass(frozen=True)
class LineItem:
    product: str
    unit_price: int
    quantity: int

    def total(self) -> int:
        return self.unit_price * self.quantity


class Order:
    def __init__(self, customer: Customer, items: list[LineItem], promotion: Promotion | None = None) -> None:
        self.customer = customer
        self.items = list(items)
        self.promotion = promotion

    def subtotal(self) -> int:
        return sum(item.total() for item in self.items)

    def discount(self) -> int:
        return 0 if self.promotion is None else self.promotion(self)

    def due(self) -> int:
        """결제 금액 = 상품 금액 - 할인액. 할인액은 상품 금액을 넘지 않는다."""
        return self.subtotal() - min(self.discount(), self.subtotal())


def gold_member_promo(order: Order) -> int:
    """골드 회원은 5% 할인."""
    return order.subtotal() * 5 // 100 if order.customer.grade == "gold" else 0


def bulk_item_promo(order: Order) -> int:
    """같은 상품을 10개 이상 사면 그 상품 금액의 10% 할인."""
    return sum(item.total() * 10 // 100 for item in order.items if item.quantity >= 10)


def large_order_promo(order: Order) -> int:
    """서로 다른 상품이 5종 이상이면 전체 7% 할인."""
    products = {item.product for item in order.items}
    return order.subtotal() * 7 // 100 if len(products) >= 5 else 0


PROMOTIONS: list[Promotion] = [gold_member_promo, bulk_item_promo, large_order_promo]


def best_promo(order: Order) -> int:
    """PROMOTIONS 중 할인액이 가장 큰 것을 고른다. 이것도 할인 전략이다."""
    return max(promo(order) for promo in PROMOTIONS)
