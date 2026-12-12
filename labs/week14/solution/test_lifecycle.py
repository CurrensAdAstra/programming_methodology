"""실습 2: 주문 상태. 자료 버전: 0.3.0"""
import pytest

from lifecycle import InvalidTransition, OrderLifecycle, Paid, Pending

# 허용되는 동작과 그 결과. 표에 없는 (상태, 동작)은 모두 거절해야 한다.
TRANSITIONS = {
    ("pending", "pay"): "paid",
    ("pending", "cancel"): "cancelled",
    ("paid", "ship"): "shipped",
    ("paid", "cancel"): "cancelled",
    ("shipped", "deliver"): "delivered",
}
STATES = ["pending", "paid", "shipped", "delivered", "cancelled"]
ACTIONS = ["pay", "ship", "deliver", "cancel"]
PATHS = {  # 각 상태로 가는 동작 순서
    "pending": [],
    "paid": ["pay"],
    "shipped": ["pay", "ship"],
    "delivered": ["pay", "ship", "deliver"],
    "cancelled": ["cancel"],
}


def lifecycle_in(state):
    order = OrderLifecycle()
    for action in PATHS[state]:
        getattr(order, action)()
    return order


@pytest.mark.parametrize("action", ACTIONS)
@pytest.mark.parametrize("state", STATES)
def test_transition_table(state, action):
    order = lifecycle_in(state)
    expected = TRANSITIONS.get((state, action))
    if expected is None:
        with pytest.raises(InvalidTransition):
            getattr(order, action)()
        assert order.status == state  # 거절하면 상태는 그대로다
    else:
        getattr(order, action)()
        assert order.status == expected


def test_refund_only_when_paid_order_is_cancelled():
    paid, pending = lifecycle_in("paid"), lifecycle_in("pending")
    paid.cancel()
    pending.cancel()
    assert paid.refunded is True
    assert pending.refunded is False


def test_lifecycle_keeps_a_state_object():
    order = OrderLifecycle()
    assert isinstance(order.state, Pending)
    order.pay()
    assert isinstance(order.state, Paid)
