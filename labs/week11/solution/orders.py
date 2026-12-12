"""주문 처리 - 11주차 실습 예시 풀이.

자료 버전: 0.3.0

OrderService는 저장소, 메일 발송기, 시계를 생성자에서 받는다(의존성 주입).
실제 프로그램은 아래의 JsonOrderStore, ConsoleMailer, SystemClock을 넘기고,
테스트는 가짜(test_order_service.py 참고)를 넘긴다.
"""
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Protocol

from pricing import Coupon, Delivery, Item, order_total


@dataclass(frozen=True)
class Order:
    """저장된 주문 한 건."""

    order_id: int
    email: str
    items: tuple[Item, ...]
    total: int  # 원
    created_at: datetime


# ---- OrderService가 의존하는 작은 약속들 ----

class OrderStore(Protocol):
    """주문 저장소."""

    def next_id(self) -> int: ...

    def save(self, order: Order) -> None: ...


class Mailer(Protocol):
    """메일 발송기."""

    def send(self, to: str, subject: str, body: str) -> None: ...


class Clock(Protocol):
    """현재 시각을 알려 주는 것."""

    def now(self) -> datetime: ...


# ---- 주문 처리 ----

class OrderService:
    """주문을 받아 금액을 계산하고, 저장하고, 확인 메일을 보낸다."""

    def __init__(self, store: OrderStore, mailer: Mailer, clock: Clock) -> None:
        self.store = store
        self.mailer = mailer
        self.clock = clock

    def place_order(self, email: str, items: list[Item], delivery: Delivery, coupon: Coupon) -> Order:
        """주문을 처리하고 저장한 Order를 돌려준다. 상품이 없으면 ValueError."""
        if not items:
            raise ValueError("주문할 상품이 없다")
        order = Order(
            order_id=self.store.next_id(),
            email=email,
            items=tuple(items),
            total=order_total(items, coupon, delivery),
            created_at=self.clock.now(),
        )
        self.store.save(order)
        self.mailer.send(
            to=email,
            subject=f"주문 {order.order_id}번 확인",
            body=f"결제 금액: {order.total:,}원",
        )
        return order


# ---- 실제 프로그램에서 쓰는 구현 ----

class JsonOrderStore:
    """주문을 JSON 파일 하나에 모아 저장한다."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def _load(self) -> list[dict[str, object]]:
        if not self.path.exists():
            return []
        with open(self.path, encoding="utf-8") as file:
            data: list[dict[str, object]] = json.load(file)
            return data

    def next_id(self) -> int:
        return len(self._load()) + 1

    def save(self, order: Order) -> None:
        records = self._load()
        record = asdict(order)
        record["created_at"] = order.created_at.isoformat(timespec="seconds")
        records.append(record)
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=2)


class ConsoleMailer:
    """메일을 보내는 대신 화면에 출력한다(수업용)."""

    def send(self, to: str, subject: str, body: str) -> None:
        print(f"[메일] 받는 사람: {to}\n[메일] 제목: {subject}\n{body}")


class SystemClock:
    """컴퓨터의 현재 시각."""

    def now(self) -> datetime:
        return datetime.now()
