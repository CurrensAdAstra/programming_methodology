"""11주차 실습 4 - 주문 처리 테스트(의존성 역전, 테스트 대역). 자료 버전: 0.3.0

실행: python -m pytest -q test_order_service.py
OrderService에 진짜 파일, 메일, 시계 대신 가짜를 넘겨 시험한다.
몇 번을 실행해도, 어떤 순서로 실행해도 결과가 같다.
"""
from datetime import datetime
from unittest.mock import Mock

import pytest

from orders import Order, OrderService
from pricing import DELIVERIES, Item, NoCoupon

FIXED_TIME = datetime(2026, 3, 2, 9, 30)
BOOK = Item("코드 컴플리트 2", 35_000, 1)


class InMemoryOrderStore:
    """파일 대신 리스트에 저장하는 가짜 저장소."""

    def __init__(self):
        self.orders = []

    def next_id(self):
        return len(self.orders) + 1

    def save(self, order):
        self.orders.append(order)


class FakeMailer:
    """보내지 않고 보낸 내용만 기록하는 가짜 발송기."""

    def __init__(self):
        self.sent = []

    def send(self, to, subject, body):
        self.sent.append((to, subject, body))


class FixedClock:
    """늘 같은 시각을 알려 주는 가짜 시계."""

    def now(self):
        return FIXED_TIME


@pytest.fixture
def store():
    return InMemoryOrderStore()


@pytest.fixture
def mailer():
    return FakeMailer()


@pytest.fixture
def service(store, mailer):
    return OrderService(store, mailer, FixedClock())


def test_first_order_gets_id_1(service):
    order = service.place_order("reader@example.com", [BOOK], DELIVERIES["standard"], NoCoupon())
    assert order.order_id == 1


def test_order_is_saved_with_total_and_time(service, store):
    order = service.place_order("reader@example.com", [BOOK], DELIVERIES["standard"], NoCoupon())
    assert store.orders == [Order(1, "reader@example.com", (BOOK,), 35_000, FIXED_TIME)]
    assert order.total == 35_000


def test_ids_increase(service):
    first = service.place_order("a@example.com", [BOOK], DELIVERIES["pickup"], NoCoupon())
    second = service.place_order("b@example.com", [BOOK], DELIVERIES["pickup"], NoCoupon())
    assert (first.order_id, second.order_id) == (1, 2)


def test_confirmation_mail_is_sent(service, mailer):
    service.place_order("reader@example.com", [BOOK], DELIVERIES["express"], NoCoupon())
    assert len(mailer.sent) == 1
    to, subject, body = mailer.sent[0]
    assert to == "reader@example.com"
    assert "1번" in subject
    assert "39,000원" in body


def test_empty_order_is_rejected_and_nothing_happens(service, store, mailer):
    with pytest.raises(ValueError):
        service.place_order("reader@example.com", [], DELIVERIES["standard"], NoCoupon())
    assert store.orders == []
    assert mailer.sent == []


def test_mailer_is_called_once_with_mock(store):
    """unittest.mock.Mock으로 만든 발송기. 무엇으로 불렸는지 기록한다."""
    mailer = Mock()
    OrderService(store, mailer, FixedClock()).place_order(
        "reader@example.com", [BOOK], DELIVERIES["pickup"], NoCoupon()
    )
    mailer.send.assert_called_once()
    call = mailer.send.call_args
    # Mock은 위치 인자(call.args)와 키워드 인자(call.kwargs)를 따로 기록한다.
    # 어느 방식으로 불렀든 받는 사람을 꺼낼 수 있게 둘 다 본다.
    recipient = call.kwargs.get("to") or call.args[0]
    assert recipient == "reader@example.com"
