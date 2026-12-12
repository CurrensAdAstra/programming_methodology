"""재입고 알림 - 14주차 실습 3 예시 풀이.

자료 버전: 0.3.0

Product는 구독자 목록만 안다. 재입고되면 재입고 소식(Restocked)을 구독자 모두에게 알린다(옵서버 패턴).
누가 구독하는지는 조립하는 쪽(main)이 정한다. 할 일이 늘면 구독자를 하나 더 등록한다.
구독자 하나가 실패해도 나머지 구독자에게는 소식이 간다. 실패는 기록으로 남긴다.
"""
import logging
from collections.abc import Callable
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Restocked:
    """재입고 소식. 구독자에게 전달된다."""

    sku: str
    name: str
    quantity: int  # 이번에 들어온 수량
    stock: int  # 들어온 뒤의 재고
    was_out_of_stock: bool  # 들어오기 전에 재고가 0이었는가


Listener = Callable[[Restocked], None]  # 구독자: 재입고 소식을 받는 함수


# ---------------------------------------------------------------------------
# 재입고 소식을 받아 일하는 쪽. 모두 채워 두었다. 고치지 않는다.
# ---------------------------------------------------------------------------
class AlertList:
    """재입고 알림 신청 목록. 품절이었던 상품이 들어오면 신청한 사람에게 한 번 알리고 목록을 비운다."""

    def __init__(self) -> None:
        self.waiting: dict[str, list[str]] = {}  # 상품 코드 -> 신청한 이메일들
        self.sent: list[tuple[str, str]] = []  # (이메일, 메시지). 실제 발송 대신 기록한다

    def request(self, sku: str, email: str) -> None:
        self.waiting.setdefault(sku, []).append(email)

    def on_restocked(self, event: Restocked) -> None:
        if not event.was_out_of_stock:
            return
        for email in self.waiting.pop(event.sku, []):
            self.sent.append((email, f"{event.name} 재입고되었습니다"))


class SearchIndex:
    """검색 결과에 보일 재고 수량."""

    def __init__(self) -> None:
        self.stock: dict[str, int] = {}

    def on_restocked(self, event: Restocked) -> None:
        self.stock[event.sku] = event.stock


class RestockStats:
    """상품별 재입고 수량 합계."""

    def __init__(self) -> None:
        self.totals: dict[str, int] = {}

    def on_restocked(self, event: Restocked) -> None:
        self.totals[event.sku] = self.totals.get(event.sku, 0) + event.quantity


# ---------------------------------------------------------------------------
# 상품
# ---------------------------------------------------------------------------
class Product:
    def __init__(self, sku: str, name: str) -> None:
        self.sku = sku
        self.name = name
        self.stock = 0
        self._listeners: list[Listener] = []

    def subscribe(self, listener: Listener) -> None:
        self._listeners.append(listener)

    def unsubscribe(self, listener: Listener) -> None:
        self._listeners.remove(listener)

    def restock(self, quantity: int) -> None:
        """quantity개가 들어온다. quantity는 1 이상이어야 한다(아니면 ValueError)."""
        if quantity < 1:
            raise ValueError(f"재입고 수량은 1 이상이어야 합니다: {quantity}")
        was_out = self.stock == 0
        self.stock += quantity
        event = Restocked(self.sku, self.name, quantity, self.stock, was_out)
        for listener in list(self._listeners):  # 알리는 도중에 구독을 끊어도 안전하도록 복사본을 돈다
            try:
                listener(event)
            except Exception:
                logger.exception("재입고 구독자 실패: %r", listener)


def main() -> None:
    alerts, index, stats = AlertList(), SearchIndex(), RestockStats()
    product = Product("B-001", "실용주의 프로그래머")
    for listener in [alerts.on_restocked, index.on_restocked, stats.on_restocked]:
        product.subscribe(listener)
    alerts.request("B-001", "kim@example.com")
    product.restock(5)
    print(alerts.sent, index.stock, stats.totals)


if __name__ == "__main__":
    main()
