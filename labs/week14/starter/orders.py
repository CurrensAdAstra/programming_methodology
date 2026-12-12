"""주문과 할인 - 14주차 실습 1용 시작 코드.

자료 버전: 0.3.0

지금은 할인을 하위 클래스로 정한다(템플릿 메서드). Order.due()가 결제 금액을 계산하는 절차를 정하고,
그 안에서 부르는 discount()만 하위 클래스가 재정의한다.
할인을 바꾸려면 주문 객체를 다른 클래스로 다시 만들어야 하고, 할인 여러 개 중에서 고르기도 어렵다.
실습 1에서 할인을 함수(전략)로 바꾸고, Order가 할인 함수를 받게 한다.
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


# ---------------------------------------------------------------------------
# 지금의 설계: 템플릿 메서드. 실습 1에서 전략으로 바꾼 뒤 하위 클래스는 지운다.
# ---------------------------------------------------------------------------
class Order:
    """주문. due()는 정해진 절차로 결제 금액을 계산한다(템플릿 메서드)."""

    def __init__(self, customer: Customer, items: list[LineItem]) -> None:
        self.customer = customer
        self.items = list(items)

    def subtotal(self) -> int:
        return sum(item.total() for item in self.items)

    def discount(self) -> int:
        """할인액. 하위 클래스가 재정의하는 훅이다. 기본은 할인 없음."""
        return 0

    def due(self) -> int:
        """결제 금액 = 상품 금액 - 할인액. 할인액은 상품 금액을 넘지 않는다."""
        return self.subtotal() - min(self.discount(), self.subtotal())


class GoldMemberOrder(Order):
    """골드 회원은 5% 할인."""

    def discount(self) -> int:
        return self.subtotal() * 5 // 100 if self.customer.grade == "gold" else 0


class BulkItemOrder(Order):
    """같은 상품을 10개 이상 사면 그 상품 금액의 10% 할인."""

    def discount(self) -> int:
        return sum(item.total() * 10 // 100 for item in self.items if item.quantity >= 10)


class LargeOrder(Order):
    """서로 다른 상품이 5종 이상이면 전체 7% 할인."""

    def discount(self) -> int:
        products = {item.product for item in self.items}
        return self.subtotal() * 7 // 100 if len(products) >= 5 else 0


# ---------------------------------------------------------------------------
# 새 설계: 전략. 실습 1에서 채운다.
# ---------------------------------------------------------------------------
def gold_member_promo(order: Order) -> int:
    """골드 회원은 5% 할인."""
    raise NotImplementedError("실습 1")


def bulk_item_promo(order: Order) -> int:
    """같은 상품을 10개 이상 사면 그 상품 금액의 10% 할인."""
    raise NotImplementedError("실습 1")


def large_order_promo(order: Order) -> int:
    """서로 다른 상품이 5종 이상이면 전체 7% 할인."""
    raise NotImplementedError("실습 1")


PROMOTIONS: list[Promotion] = [gold_member_promo, bulk_item_promo, large_order_promo]


def best_promo(order: Order) -> int:
    """PROMOTIONS 중 할인액이 가장 큰 것을 고른다. 이것도 할인 전략이다."""
    raise NotImplementedError("실습 1")
