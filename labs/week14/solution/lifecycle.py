"""주문 진행 상태 - 14주차 실습 2 예시 풀이.

자료 버전: 0.3.0

    결제 대기(pending) --pay--> 결제 완료(paid) --ship--> 배송 중(shipped) --deliver--> 배송 완료(delivered)
    결제 대기, 결제 완료에서는 cancel로 취소(cancelled)할 수 있다. 결제 완료에서 취소하면 환불한다.
    그 밖의 동작은 InvalidTransition으로 거절하고, 상태는 그대로 둔다.

상태마다 클래스가 있고(상태 패턴), 각 상태는 자기가 허용하는 동작만 재정의한다.
OrderLifecycle은 지금 상태 객체에 동작을 맡기고, 돌려받은 다음 상태로 바꾼다.
"""


class InvalidTransition(Exception):
    """지금 상태에서 할 수 없는 동작."""


class OrderState:
    """상태의 기본 동작: 모든 동작을 거절한다. 상태마다 허용하는 동작만 재정의해 다음 상태를 돌려준다."""

    name = "?"

    def pay(self, order: "OrderLifecycle") -> "OrderState":
        raise InvalidTransition(f"{self.name} 상태에서는 결제할 수 없습니다")

    def ship(self, order: "OrderLifecycle") -> "OrderState":
        raise InvalidTransition(f"{self.name} 상태에서는 배송할 수 없습니다")

    def deliver(self, order: "OrderLifecycle") -> "OrderState":
        raise InvalidTransition(f"{self.name} 상태에서는 배송 완료할 수 없습니다")

    def cancel(self, order: "OrderLifecycle") -> "OrderState":
        raise InvalidTransition(f"{self.name} 상태에서는 취소할 수 없습니다")


class Pending(OrderState):
    name = "pending"

    def pay(self, order: "OrderLifecycle") -> OrderState:
        return Paid()

    def cancel(self, order: "OrderLifecycle") -> OrderState:
        return Cancelled()


class Paid(OrderState):
    name = "paid"

    def ship(self, order: "OrderLifecycle") -> OrderState:
        return Shipped()

    def cancel(self, order: "OrderLifecycle") -> OrderState:
        order.refunded = True
        return Cancelled()


class Shipped(OrderState):
    name = "shipped"

    def deliver(self, order: "OrderLifecycle") -> OrderState:
        return Delivered()


class Delivered(OrderState):
    name = "delivered"


class Cancelled(OrderState):
    name = "cancelled"


class OrderLifecycle:
    def __init__(self) -> None:
        self.state: OrderState = Pending()
        self.refunded = False

    @property
    def status(self) -> str:
        return self.state.name

    def pay(self) -> None:
        self.state = self.state.pay(self)

    def ship(self) -> None:
        self.state = self.state.ship(self)

    def deliver(self) -> None:
        self.state = self.state.deliver(self)

    def cancel(self) -> None:
        self.state = self.state.cancel(self)
