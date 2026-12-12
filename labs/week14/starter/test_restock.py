"""실습 3: 옵서버. 자료 버전: 0.3.0"""
import pytest

from restock import AlertList, Product, RestockStats, Restocked, SearchIndex


def test_listeners_receive_the_event_in_order():
    received = []
    product = Product("B-001", "실용주의 프로그래머")
    product.subscribe(lambda event: received.append(("첫째", event)))
    product.subscribe(lambda event: received.append(("둘째", event)))
    product.restock(5)
    expected = Restocked("B-001", "실용주의 프로그래머", quantity=5, stock=5, was_out_of_stock=True)
    assert received == [("첫째", expected), ("둘째", expected)]


def test_unsubscribed_listener_hears_nothing():
    received = []
    product = Product("B-001", "실용주의 프로그래머")
    listener = received.append
    product.subscribe(listener)
    product.unsubscribe(listener)
    product.restock(5)
    assert received == []


def test_restock_rejects_non_positive_quantity():
    with pytest.raises(ValueError):
        Product("B-001", "실용주의 프로그래머").restock(0)


def test_failing_listener_does_not_stop_the_others(caplog):
    received = []

    def broken(event):
        raise RuntimeError("검색 서버 응답 없음")

    product = Product("B-001", "실용주의 프로그래머")
    product.subscribe(broken)
    product.subscribe(received.append)
    product.restock(5)
    assert product.stock == 5
    assert len(received) == 1
    assert "검색 서버 응답 없음" in caplog.text


def test_real_subscribers_together():
    alerts, index, stats = AlertList(), SearchIndex(), RestockStats()
    product = Product("B-001", "실용주의 프로그래머")
    for listener in [alerts.on_restocked, index.on_restocked, stats.on_restocked]:
        product.subscribe(listener)
    alerts.request("B-001", "kim@example.com")
    product.restock(5)
    product.restock(3)  # 품절이 아니었으므로 알림은 다시 가지 않는다
    assert alerts.sent == [("kim@example.com", "실용주의 프로그래머 재입고되었습니다")]
    assert index.stock == {"B-001": 8}
    assert stats.totals == {"B-001": 8}
