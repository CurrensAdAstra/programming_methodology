"""11주차 실습 3 - 쿠폰의 약속(리스코프 치환 원칙) 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q test_coupons.py
Coupon 약속: apply(amount)의 결과는 0 이상이고 amount 이하다.
COUPONS에 들어 있는 모든 쿠폰이 이 약속을 지켜야 Coupon 자리에 쓸 수 있다.
"""
import pytest

from pricing import COUPONS, NoCoupon

ALL_COUPONS = [NoCoupon(), *COUPONS.values()]
AMOUNTS = [0, 1_000, 4_999, 5_000, 30_000]


@pytest.mark.parametrize("amount", AMOUNTS)
@pytest.mark.parametrize("coupon", ALL_COUPONS, ids=repr)
def test_coupon_keeps_its_promise(coupon, amount):
    discounted = coupon.apply(amount)
    assert 0 <= discounted <= amount
