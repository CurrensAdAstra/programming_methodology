"""배송비 계산 - 4주차 실습 예시 풀이.

자료 버전: 0.3.0

배송비 규칙
- 기본 배송비는 3,000원이다.
- 주문 금액이 50,000원 이상이면 기본 배송비가 무료다.
- 제주, 울릉 지역은 3,000원을 더 낸다. 기본 배송비가 무료여도 더 낸다.
- 무게가 20kg을 넘으면 넘은 무게 1kg마다 500원을 더 낸다. 1kg 미만은 1kg으로 올려 센다.
- 주문 금액이나 무게가 0 이하이면 ValueError를 낸다.

실습 2에서 찾은 경계 결함(50,000원)을 고쳤다. 테스트는 test_shipping.py에 있다.
"""
import csv
import math

BASE_FEE = 3_000  # 원
FREE_SHIPPING_FROM = 50_000  # 원. 이 금액 이상이면 기본 배송비 무료
REMOTE_SURCHARGE = 3_000  # 원
REMOTE_REGIONS = {"제주", "울릉"}
HEAVY_FROM_KG = 20  # 이 무게를 넘으면 추가 요금
HEAVY_FEE_PER_KG = 500  # 원


def shipping_fee(order_total: int, weight_kg: float, region: str) -> int:
    """주문 한 건의 배송비(원)."""
    if order_total <= 0:
        raise ValueError(f"주문 금액은 0보다 커야 한다: {order_total}")
    if weight_kg <= 0:
        raise ValueError(f"무게는 0보다 커야 한다: {weight_kg}")
    fee = 0 if order_total >= FREE_SHIPPING_FROM else BASE_FEE  # [수정] "이상"이므로 >=
    if region in REMOTE_REGIONS:
        fee += REMOTE_SURCHARGE
    if weight_kg > HEAVY_FROM_KG:
        fee += math.ceil(weight_kg - HEAVY_FROM_KG) * HEAVY_FEE_PER_KG
    return fee


def fees_from_file(path: str) -> list[int]:
    """주문 CSV(order_total,weight_kg,region)를 읽어 주문마다 배송비를 계산한다."""
    with open(path, encoding="utf-8", newline="") as file:
        return [
            shipping_fee(int(row["order_total"]), float(row["weight_kg"]), row["region"])
            for row in csv.DictReader(file)
        ]
