import pytest
from model import OrderLine, Order, FakePayment, CardPayment, checkout

def test_order_total_and_payment():
    order = Order('A', (OrderLine('book', 1200, 2), OrderLine('pen', 500, 1)))
    fake = FakePayment()
    assert order.total == 2900
    assert checkout(order, fake) == 'test-approved'
    assert fake.amounts == [2900]
    assert checkout(order, CardPayment()) == 'card:2900'

@pytest.mark.parametrize('price, quantity', [(-1, 1), (1, 0), (1, -1)])
def test_invalid_line(price, quantity):
    with pytest.raises(ValueError):
        OrderLine('sku', price, quantity)

def test_empty_order():
    with pytest.raises(ValueError):
        Order('A', ())
