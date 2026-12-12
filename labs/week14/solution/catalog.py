"""관리자 작업 - 14주차 실습 4 예시 풀이.

자료 버전: 0.3.0

작업 하나하나가 객체(커맨드)다. 커맨드는 실행할 때 되돌리는 데 필요한 값을 스스로 기억한다.
History는 커맨드를 실행하고 기록하며, 마지막 작업부터 되돌린다.
"""
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Item:
    sku: str
    name: str
    price: int
    stock: int
    on_sale: bool = True


class Catalog:
    def __init__(self, items: list[Item]) -> None:
        self._items = {item.sku: item for item in items}

    def get(self, sku: str) -> Item:
        try:
            return self._items[sku]
        except KeyError:
            raise KeyError(f"없는 상품: {sku}") from None


class Command(Protocol):
    def execute(self) -> None:
        """작업을 한다. 실패하면 아무것도 바꾸지 않고 예외를 던진다."""
        ...

    def undo(self) -> None:
        """execute로 바꾼 것을 execute 전으로 되돌린다."""
        ...

    def describe(self) -> str:
        """작업 기록에 남길 한 줄."""
        ...


class ChangePrice:
    """채워 둔 예. 나머지 커맨드도 이 모양으로 만든다."""

    def __init__(self, catalog: Catalog, sku: str, new_price: int) -> None:
        self.catalog = catalog
        self.sku = sku
        self.new_price = new_price
        self._old_price: int | None = None

    def execute(self) -> None:
        item = self.catalog.get(self.sku)
        self._old_price = item.price
        item.price = self.new_price

    def undo(self) -> None:
        if self._old_price is None:
            raise RuntimeError("실행하지 않은 작업은 되돌릴 수 없습니다")
        self.catalog.get(self.sku).price = self._old_price

    def describe(self) -> str:
        return f"가격 변경 {self.sku} {self.new_price:,}원"


class AdjustStock:
    """재고를 delta만큼 바꾼다. 결과가 음수가 되면 ValueError를 던지고 아무것도 바꾸지 않는다."""

    def __init__(self, catalog: Catalog, sku: str, delta: int) -> None:
        self.catalog = catalog
        self.sku = sku
        self.delta = delta

    def execute(self) -> None:
        item = self.catalog.get(self.sku)
        if item.stock + self.delta < 0:
            raise ValueError(f"재고가 음수가 됩니다: {item.stock} {self.delta:+d}")
        item.stock += self.delta

    def undo(self) -> None:
        self.catalog.get(self.sku).stock -= self.delta

    def describe(self) -> str:
        return f"재고 조정 {self.sku} {self.delta:+d}"


class StopSale:
    """판매를 멈춘다. 되돌리면 실행 전의 판매 여부로 돌아간다."""

    def __init__(self, catalog: Catalog, sku: str) -> None:
        self.catalog = catalog
        self.sku = sku
        self._was_on_sale: bool | None = None

    def execute(self) -> None:
        item = self.catalog.get(self.sku)
        self._was_on_sale = item.on_sale
        item.on_sale = False

    def undo(self) -> None:
        if self._was_on_sale is None:
            raise RuntimeError("실행하지 않은 작업은 되돌릴 수 없습니다")
        self.catalog.get(self.sku).on_sale = self._was_on_sale

    def describe(self) -> str:
        return f"판매 중지 {self.sku}"


class MacroCommand:
    """여러 커맨드를 하나처럼 실행한다. 중간에 실패하면 이미 한 것을 되돌리고 예외를 다시 던진다."""

    def __init__(self, name: str, commands: list[Command]) -> None:
        self.name = name
        self.commands = list(commands)

    def execute(self) -> None:
        done: list[Command] = []
        try:
            for command in self.commands:
                command.execute()
                done.append(command)
        except Exception:
            for command in reversed(done):
                command.undo()
            raise

    def undo(self) -> None:
        for command in reversed(self.commands):
            command.undo()

    def describe(self) -> str:
        return f"{self.name}({len(self.commands)}개 작업)"


class History:
    """커맨드를 실행하고 기록한다. 마지막 작업부터 되돌린다."""

    def __init__(self) -> None:
        self._done: list[Command] = []

    def run(self, command: Command) -> None:
        """command를 실행하고 기록한다. 실행이 실패하면 기록하지 않는다(예외는 그대로 나간다)."""
        command.execute()
        self._done.append(command)

    def undo(self) -> str:
        """마지막 작업을 되돌리고 그 작업의 설명을 돌려준다. 되돌릴 작업이 없으면 IndexError."""
        if not self._done:
            raise IndexError("되돌릴 작업이 없습니다")
        command = self._done.pop()
        command.undo()
        return command.describe()

    def log(self) -> list[str]:
        """실행한 작업들의 설명. 먼저 한 것부터."""
        return [command.describe() for command in self._done]
