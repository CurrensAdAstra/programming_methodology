"""순수 계산과 입출력의 분리."""


def calculate_total(unit_price: int, quantity: int) -> int:
    """단가와 수량을 받아 원 단위 정수 합계를 반환한다."""
    if unit_price < 0:
        raise ValueError("단가는 0 이상이어야 합니다")
    if quantity < 1:
        raise ValueError("수량은 1 이상이어야 합니다")
    return unit_price * quantity
