"""수량과 단가가 있는 주문의 총액 계산."""


def cart_total(items: list[tuple[int, int]]) -> int:
    """(단가 원, 수량) 목록의 총액을 반환한다."""
    total = 0
    for price, quantity in items:
        if price < 0 or quantity < 1:
            raise ValueError("단가는 0 이상, 수량은 1 이상이어야 합니다")
        total += price * quantity
    return total
