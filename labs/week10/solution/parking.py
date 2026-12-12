"""주차 요금 계산 (새 설계) - 10주차 실습 예시 풀이.

자료 버전: 0.3.0

요금 규칙
- 주차 시간은 입차부터 출차까지를 분 단위로 센다. 초는 버린다.
- 처음 30분까지 1,000원, 그 뒤로 10분마다 500원이다. 10분이 안 되는 시간도 10분으로 센다.
- 한 번 주차한 요금은 20,000원을 넘지 않는다.
- 할인에 여러 개 해당하면 할인율이 가장 큰 것 하나만 적용한다. 원 미만은 버린다.

할인 종류(실습 3, 4에서 만든다): 경차 50%, 전기차 30%, 장애인 차량 80%, 주말 입차 30%.
"""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

FIRST_PERIOD_MINUTES = 30
FIRST_PERIOD_FEE = 1_000  # 원
UNIT_MINUTES = 10
UNIT_FEE = 500  # 원
MAX_FEE = 20_000  # 원
SATURDAY = 5  # datetime.weekday()는 월요일 0, 일요일 6


def base_fee(minutes: int) -> int:
    """할인 전 요금(원)."""
    if minutes <= FIRST_PERIOD_MINUTES:
        return FIRST_PERIOD_FEE
    extra_units = -(-(minutes - FIRST_PERIOD_MINUTES) // UNIT_MINUTES)  # 올림 나눗셈
    return min(FIRST_PERIOD_FEE + extra_units * UNIT_FEE, MAX_FEE)


@dataclass(frozen=True)
class Ticket:
    """주차권 한 장. 만든 뒤에는 바꿀 수 없다."""

    plate: str
    entered_at: datetime
    exited_at: datetime

    def __post_init__(self) -> None:
        # [실습 1] 불변식: 번호가 있고, 출차는 입차보다 앞서지 않는다. 어기는 주차권은 만들 수 없다.
        if not self.plate:
            raise ValueError("차량 번호가 비어 있다")
        if self.exited_at < self.entered_at:
            raise ValueError(f"출차 시각이 입차 시각보다 앞선다: {self.entered_at} → {self.exited_at}")

    def parked_minutes(self) -> int:
        """주차한 시간(분). 초는 버린다. 하루를 넘겨도 전체 시간을 센다."""
        return int((self.exited_at - self.entered_at).total_seconds()) // 60

class Discount(Protocol):
    """[실습 4] 할인의 약속. 이 주차권에 적용할 할인율(%)을 돌려준다. 해당하지 않으면 0이다.

    rate 메서드만 있으면 어떤 클래스든 할인으로 쓸 수 있다. 이 클래스를 상속할 필요는 없다.
    """

    def rate(self, ticket: Ticket) -> int: ...


@dataclass(frozen=True)
class FixedDiscount:
    """차량에 붙는 고정 할인. 할인마다 다른 것은 이름과 할인율(값)뿐이다."""

    name: str
    percent: int

    def rate(self, ticket: Ticket) -> int:
        """[실습 4] 주차권과 상관없이 늘 같은 할인율."""
        return self.percent


@dataclass(frozen=True)
class WeekendDiscount:
    """[실습 4] 토요일, 일요일에 들어온 차에 주는 할인. 할인율이 주차권에 따라 달라진다."""

    name: str = "주말 입차"
    percent: int = 30

    def rate(self, ticket: Ticket) -> int:
        return self.percent if ticket.entered_at.weekday() >= SATURDAY else 0


COMPACT = FixedDiscount("경차", 50)
ELECTRIC = FixedDiscount("전기차", 30)
DISABLED = FixedDiscount("장애인", 80)


@dataclass(frozen=True)
class Vehicle:
    """등록 차량. 할인은 상속이 아니라 할인 객체를 가지는 것(합성)으로 나타낸다."""

    plate: str
    discounts: tuple[Discount, ...] = ()


def parking_fee(ticket: Ticket, discounts: Iterable[Discount]) -> int:
    """주차 요금(원). 할인 여러 개 중 할인율이 가장 큰 것 하나만 적용한다."""
    best = max((discount.rate(ticket) for discount in discounts), default=0)
    return base_fee(ticket.parked_minutes()) * (100 - best) // 100
