"""주차 요금 계산 (예전 코드) - 10주차 실습. 자료 버전: 0.3.0

이 파일은 고치지 않는다. 새 설계(parking.py)와 결과를 비교하는 기준으로만 쓴다.
실행: python legacy_parking.py
"""
from datetime import datetime


class Car:
    """일반 차량. 할인 없음."""

    def __init__(self, plate):
        self.plate = plate

    def discount_rate(self):
        return 0


class CompactCar(Car):
    """경차. 50% 할인."""

    def discount_rate(self):
        return 50


class ElectricCar(Car):
    """전기차. 30% 할인."""

    def discount_rate(self):
        return 30


class ElectricCompactCar(CompactCar):
    """경차이면서 전기차. 두 할인 중 큰 것 하나만 적용한다."""

    def discount_rate(self):
        return max(super().discount_rate(), 30)


def parking_fee(car, ticket):
    """주차 요금(원). ticket은 {"in": 입차 시각, "out": 출차 시각} 사전이다."""
    minutes = (ticket["out"] - ticket["in"]).seconds // 60
    if minutes <= 30:
        fee = 1000
    else:
        fee = 1000 + -(-(minutes - 30) // 10) * 500
    if fee > 20000:
        fee = 20000
    return fee * (100 - car.discount_rate()) // 100


if __name__ == "__main__":
    ticket = {"in": datetime(2026, 3, 2, 9, 0), "out": datetime(2026, 3, 2, 10, 45)}
    for car in [Car("11가1111"), CompactCar("22나2222"), ElectricCar("33다3333"), ElectricCompactCar("44라4444")]:
        print(f"{type(car).__name__:<20} {car.plate}  {parking_fee(car, ticket):>6,}원")
