"""15주차: 계산 규칙을 분리해 회귀 테스트하는 예."""
from collections.abc import Callable


def order_total(prices: list[int], discount: Callable[[int], int]) -> int:
    if not prices or any(price < 0 for price in prices):
        raise ValueError('상품과 가격을 확인하세요')
    subtotal = sum(prices)
    result = discount(subtotal)
    if not 0 <= result <= subtotal:
        raise ValueError('할인 금액이 유효하지 않습니다')
    return result


def ten_percent(subtotal: int) -> int:
    return subtotal * 90 // 100
