"""주문 모델: 금액은 원 단위 정수이며 결제는 외부 의존성으로 주입한다."""
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class OrderLine:
    sku: str
    price: int
    quantity: int
    def __post_init__(self):
        if not self.sku or self.price < 0 or self.quantity <= 0:
            raise ValueError('상품, 단가, 수량을 확인하세요')
    @property
    def subtotal(self) -> int:
        return self.price * self.quantity

@dataclass(frozen=True)
class Order:
    order_id: str
    lines: tuple[OrderLine, ...]
    def __post_init__(self):
        if not self.order_id or not self.lines:
            raise ValueError('주문 ID와 항목은 필수입니다')
    @property
    def total(self) -> int:
        return sum(line.subtotal for line in self.lines)

class Payment(Protocol):
    def pay(self, amount: int) -> str: ...

class CardPayment:
    def pay(self, amount: int) -> str:
        return f'card:{amount}'  # 실제 결제 연동을 모방한 예제

class FakePayment:
    def __init__(self):
        self.amounts = []
    def pay(self, amount: int) -> str:
        self.amounts.append(amount)
        return 'test-approved'

def checkout(order: Order, payment: Payment) -> str:
    return payment.pay(order.total)
