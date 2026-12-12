"""주문 금액 계산 - 11주차 실습 예시 풀이.

자료 버전: 0.3.0

예전 코드(legacy_orders.py)의 OrderService에서 금액 계산 책임만 떼어 온 모듈이다.
저장, 메일, 시각은 전혀 모른다.
"""
from dataclasses import dataclass
from typing import Protocol

STANDARD_FEE = 2_500  # 원
FREE_SHIPPING_FROM = 30_000  # 원. 쿠폰 적용 후 금액 기준
EXPRESS_FEE = 4_000  # 원


@dataclass(frozen=True)
class Item:
    """주문한 상품 한 줄."""

    title: str
    price: int  # 원
    quantity: int


def subtotal(items: list[Item]) -> int:
    """상품 금액의 합(원)."""
    return sum(item.price * item.quantity for item in items)


# ---- 쿠폰 ----

class Coupon(Protocol):
    """할인 쿠폰.

    약속: apply(amount)의 결과는 0 이상이고 amount 이하다.
    """

    def apply(self, amount: int) -> int: ...


@dataclass(frozen=True)
class NoCoupon:
    """쿠폰을 쓰지 않을 때. 금액을 그대로 돌려준다."""

    def apply(self, amount: int) -> int:
        return amount


@dataclass(frozen=True)
class PercentCoupon:
    """정률 할인 쿠폰. 원 미만은 버린다."""

    percent: int

    def apply(self, amount: int) -> int:
        return amount * (100 - self.percent) // 100


@dataclass(frozen=True)
class FixedAmountCoupon:
    """정액 할인 쿠폰. 할인액이 금액보다 크면 0원이 된다."""

    amount_off: int

    def apply(self, amount: int) -> int:
        # [실습 3] 예전 계산은 금액이 할인액보다 작으면 음수가 되어 Coupon의 약속을 어겼다.
        return max(0, amount - self.amount_off)


COUPONS: dict[str, Coupon] = {
    "WELCOME10": PercentCoupon(10),
    "MINUS5000": FixedAmountCoupon(5_000),
}


# ---- 배송 ----

class Delivery(Protocol):
    """배송 방법. 쿠폰 적용 후 금액을 받아 배송비(원)를 돌려준다."""

    def fee(self, amount: int) -> int: ...


@dataclass(frozen=True)
class StandardDelivery:
    """일반 배송. 기준 금액 이상이면 무료."""

    def fee(self, amount: int) -> int:
        return 0 if amount >= FREE_SHIPPING_FROM else STANDARD_FEE


@dataclass(frozen=True)
class FlatDelivery:
    """금액과 상관없이 배송비가 정해진 배송."""

    flat_fee: int

    def fee(self, amount: int) -> int:
        return self.flat_fee


DELIVERIES: dict[str, Delivery] = {
    "standard": StandardDelivery(),
    "express": FlatDelivery(EXPRESS_FEE),
    "pickup": FlatDelivery(0),
}


def order_total(items: list[Item], coupon: Coupon, delivery: Delivery) -> int:
    """결제 금액(원) = 쿠폰 적용 후 금액 + 배송비."""
    amount = coupon.apply(subtotal(items))
    return amount + delivery.fee(amount)
