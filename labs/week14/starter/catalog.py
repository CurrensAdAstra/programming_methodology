"""관리자 작업 - 14주차 실습 4용 시작 코드.

자료 버전: 0.3.0

관리자는 가격 변경, 재고 조정, 판매 중지를 한다. 지금은 위쪽의 함수들이 상품 정보를 바로 고친다.
고치기 전 값은 어디에도 남지 않으므로 "방금 한 작업 되돌리기"를 할 수 없다.
아래쪽은 작업 하나하나를 객체(커맨드)로 만드는 새 설계의 뼈대다. 실습 4에서 채운다.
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


# ---------------------------------------------------------------------------
# 지금 쓰는 함수. 실습 4를 마치면 지운다.
# ---------------------------------------------------------------------------
def change_price(catalog: Catalog, sku: str, new_price: int) -> None:
    catalog.get(sku).price = new_price


def adjust_stock(catalog: Catalog, sku: str, delta: int) -> None:
    item = catalog.get(sku)
    if item.stock + delta < 0:
        raise ValueError(f"재고가 음수가 됩니다: {item.stock} {delta:+d}")
    item.stock += delta


def stop_sale(catalog: Catalog, sku: str) -> None:
    catalog.get(sku).on_sale = False


# ---------------------------------------------------------------------------
# 새 설계: 커맨드. 실습 4에서 채운다.
# ---------------------------------------------------------------------------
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
        raise NotImplementedError("실습 4")

    def undo(self) -> None:
        raise NotImplementedError("실습 4")

    def describe(self) -> str:
        return f"재고 조정 {self.sku} {self.delta:+d}"


class StopSale:
    """판매를 멈춘다. 되돌리면 실행 전의 판매 여부로 돌아간다."""

    def __init__(self, catalog: Catalog, sku: str) -> None:
        self.catalog = catalog
        self.sku = sku

    def execute(self) -> None:
        raise NotImplementedError("실습 4")

    def undo(self) -> None:
        raise NotImplementedError("실습 4")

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
        raise NotImplementedError("실습 4")

    def undo(self) -> str:
        """마지막 작업을 되돌리고 그 작업의 설명을 돌려준다. 되돌릴 작업이 없으면 IndexError."""
        raise NotImplementedError("실습 4")

    def log(self) -> list[str]:
        """실행한 작업들의 설명. 먼저 한 것부터."""
        raise NotImplementedError("실습 4")
