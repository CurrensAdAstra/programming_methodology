"""4주차 실습 1~3 - shipping.py의 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q test_shipping.py
처음에는 예시 테스트 하나만 있다. 실습을 진행하며 이 파일에 테스트를 채운다.
"""
from shipping import shipping_fee


def test_basic_fee_for_small_order():
    # 준비(Arrange): 기본 배송비가 붙는 평범한 주문
    order_total, weight_kg, region = 10_000, 1.0, "서울"

    # 실행(Act)
    fee = shipping_fee(order_total, weight_kg, region)

    # 검증(Assert)
    assert fee == 3_000
