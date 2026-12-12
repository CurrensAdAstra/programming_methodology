"""온라인 서점 주문 처리 (예전 코드) - 11주차 실습. 자료 버전: 0.3.0

이 파일은 고치지 않는다. 책임을 나눈 새 설계(pricing.py, orders.py)와 비교하는 기준이다.

규칙
- 상품 금액 = 단가 × 수량의 합
- 쿠폰: WELCOME10은 10% 할인(원 미만 버림), MINUS5000은 5,000원 할인
- 배송: standard 2,500원(쿠폰 적용 후 30,000원 이상이면 무료), express 4,000원, pickup 0원
- 결제 금액 = 쿠폰 적용 후 금액 + 배송비
"""
import json
import os
from datetime import datetime


class OrderService:
    """주문을 검증하고, 금액을 계산하고, 파일에 저장하고, 확인 메일을 보낸다."""

    def __init__(self):
        self.db_path = "orders.json"

    def place_order(self, email, items, delivery, coupon=None):
        if not items:
            raise ValueError("주문할 상품이 없다")

        amount = 0
        for item in items:
            amount += item["price"] * item["quantity"]
        if coupon == "WELCOME10":
            amount = amount * 90 // 100
        elif coupon == "MINUS5000":
            amount = amount - 5000

        if delivery == "standard":
            fee = 0 if amount >= 30000 else 2500
        elif delivery == "express":
            fee = 4000
        elif delivery == "pickup":
            fee = 0
        else:
            raise ValueError(f"지원하지 않는 배송 방법: {delivery}")
        total = amount + fee

        orders = []
        if os.path.exists(self.db_path):
            with open(self.db_path, encoding="utf-8") as file:
                orders = json.load(file)
        order_id = len(orders) + 1
        orders.append(
            {
                "id": order_id,
                "email": email,
                "items": items,
                "total": total,
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
        )
        with open(self.db_path, "w", encoding="utf-8") as file:
            json.dump(orders, file, ensure_ascii=False, indent=2)

        print(f"[메일] 받는 사람: {email}")
        print(f"[메일] 제목: 주문 {order_id}번 확인")
        print(f"[메일] 결제 금액: {total:,}원")
        return order_id
