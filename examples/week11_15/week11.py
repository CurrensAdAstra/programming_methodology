"""11주차: 주문 처리의 책임 분리와 의존성 주입."""
from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class Order:
    items: tuple[int, ...]


class Repository(Protocol):
    def save(self, order: Order, total: int) -> None: ...


class Notifier(Protocol):
    def send(self, total: int) -> None: ...


@dataclass
class MemoryRepository:
    records: list[tuple[Order, int]] = field(default_factory=list)

    def save(self, order: Order, total: int) -> None:
        self.records.append((order, total))


@dataclass
class MemoryNotifier:
    messages: list[int] = field(default_factory=list)

    def send(self, total: int) -> None:
        self.messages.append(total)


def place(order: Order, repo: Repository, notifier: Notifier) -> int:
    if not order.items or any(price < 0 for price in order.items):
        raise ValueError('상품은 1개 이상이고 가격은 음수가 아니어야 한다')
    total = sum(order.items)
    repo.save(order, total)  # 저장 실패 시 발송하지 않는다.
    notifier.send(total)
    return total
