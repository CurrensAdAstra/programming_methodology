"""주문 진행 상태 - 14주차 실습 2용 시작 코드.

자료 버전: 0.3.0

    결제 대기(pending) --pay--> 결제 완료(paid) --ship--> 배송 중(shipped) --deliver--> 배송 완료(delivered)
    결제 대기, 결제 완료에서는 cancel로 취소(cancelled)할 수 있다. 결제 완료에서 취소하면 환불한다.
    그 밖의 동작은 InvalidTransition으로 거절하고, 상태는 그대로 둔다.

위쪽의 OrderLifecycle은 동작마다 지금 상태를 묻는 if 문을 쓴다. 상태가 하나 늘면 네 메서드를 모두 고쳐야 한다.
아래쪽은 상태마다 클래스를 두는 새 설계(상태 패턴)의 뼈대다. 실습 2에서 채우고 OrderLifecycle이 쓰게 바꾼다.
"""


class InvalidTransition(Exception):
    """지금 상태에서 할 수 없는 동작."""


class OrderLifecycle:
    def __init__(self) -> None:
        self.status = "pending"
        self.refunded = False

    def pay(self) -> None:
        if self.status == "pending":
            self.status = "paid"
        else:
            raise InvalidTransition(f"{self.status} 상태에서는 결제할 수 없습니다")

    def ship(self) -> None:
        if self.status == "paid":
            self.status = "shipped"
        elif self.status == "pending":
            self.status = "shipped"  # 급한 주문은 먼저 보내 달라는 요청 때문에 넣은 줄
        else:
            raise InvalidTransition(f"{self.status} 상태에서는 배송할 수 없습니다")

    def deliver(self) -> None:
        if self.status == "shipped":
            self.status = "delivered"
        else:
            raise InvalidTransition(f"{self.status} 상태에서는 배송 완료할 수 없습니다")

    def cancel(self) -> None:
        if self.status == "pending":
            self.status = "cancelled"
        elif self.status == "paid":
            self.status = "cancelled"
            self.refunded = True
        else:
            raise InvalidTransition(f"{self.status} 상태에서는 취소할 수 없습니다")


# ---------------------------------------------------------------------------
# 새 설계: 상태 패턴. 실습 2에서 채운다.
# ---------------------------------------------------------------------------
class OrderState:
    """상태의 기본 동작: 모든 동작을 거절한다. 상태마다 허용하는 동작만 재정의해 다음 상태를 돌려준다."""

    name = "?"

    def pay(self, order: OrderLifecycle) -> "OrderState":
        raise InvalidTransition(f"{self.name} 상태에서는 결제할 수 없습니다")

    def ship(self, order: OrderLifecycle) -> "OrderState":
        raise InvalidTransition(f"{self.name} 상태에서는 배송할 수 없습니다")

    def deliver(self, order: OrderLifecycle) -> "OrderState":
        raise InvalidTransition(f"{self.name} 상태에서는 배송 완료할 수 없습니다")

    def cancel(self, order: OrderLifecycle) -> "OrderState":
        raise InvalidTransition(f"{self.name} 상태에서는 취소할 수 없습니다")


class Pending(OrderState):
    name = "pending"


class Paid(OrderState):
    name = "paid"


class Shipped(OrderState):
    name = "shipped"


class Delivered(OrderState):
    name = "delivered"


class Cancelled(OrderState):
    name = "cancelled"
