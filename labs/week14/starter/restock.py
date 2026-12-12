"""재입고 알림 - 14주차 실습 3용 시작 코드.

자료 버전: 0.3.0

상품이 다시 들어오면(restock) 세 가지 일이 일어나야 한다.
    재입고 알림을 신청한 손님에게 메일 보내기(AlertList), 검색 색인 갱신(SearchIndex), 재입고 통계(RestockStats).
지금은 Product가 세 객체를 생성자로 받아 restock에서 직접 부른다.
할 일이 하나 늘 때마다 Product의 생성자와 restock을 고쳐야 하고, 셋 중 하나가 실패하면 나머지는 실행되지 않는다.
실습 3에서 Product는 구독자 목록만 알고, 재입고 소식(Restocked)을 구독자들에게 알리게(옵서버 패턴) 바꾼다.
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
# 상품. 실습 3에서 고친다.
# ---------------------------------------------------------------------------
class Product:
    def __init__(self, sku: str, name: str, alerts: AlertList, index: SearchIndex, stats: RestockStats) -> None:
        self.sku = sku
        self.name = name
        self.stock = 0
        self.alerts = alerts
        self.index = index
        self.stats = stats

    def restock(self, quantity: int) -> None:
        """quantity개가 들어온다. quantity는 1 이상이어야 한다(아니면 ValueError)."""
        if quantity < 1:
            raise ValueError(f"재입고 수량은 1 이상이어야 합니다: {quantity}")
        was_out = self.stock == 0
        self.stock += quantity
        event = Restocked(self.sku, self.name, quantity, self.stock, was_out)
        self.alerts.on_restocked(event)
        self.index.on_restocked(event)
        self.stats.on_restocked(event)


def main() -> None:
    alerts, index, stats = AlertList(), SearchIndex(), RestockStats()
    product = Product("B-001", "실용주의 프로그래머", alerts, index, stats)
    alerts.request("B-001", "kim@example.com")
    product.restock(5)
    print(alerts.sent, index.stock, stats.totals)


if __name__ == "__main__":
    main()
