import pytest

from cart import cart_total


@pytest.mark.parametrize(
    ("items", "expected"),
    [([], 0), ([(500, 2)], 1000), ([(500, 2), (1500, 1)], 2500), ([(0, 1)], 0)],
)
def test_cart_total(items, expected):
    assert cart_total(items) == expected


@pytest.mark.parametrize("item", [(-1, 1), (100, 0), (100, -1)])
def test_invalid_price_or_quantity(item):
    with pytest.raises(ValueError, match="단가는"):
        cart_total([item])
