"""주문 처리 실행 예 - 11주차 실습 4. 자료 버전: 0.3.0

실행: python shop.py
실제 저장소(JSON 파일), 화면에 출력하는 메일, 컴퓨터 시계를 조립해 주문 두 건을 처리한다.
객체를 만들어 서로 연결하는 일은 이 파일 한 곳에서만 한다.
실행할 때마다 shop_orders.json에 주문이 쌓인다. 처음부터 다시 하려면 이 파일을 지운다.
"""
from pathlib import Path

from orders import ConsoleMailer, JsonOrderStore, OrderService, SystemClock
from pricing import COUPONS, DELIVERIES, Item, NoCoupon


def main() -> None:
    service = OrderService(JsonOrderStore(Path("shop_orders.json")), ConsoleMailer(), SystemClock())
    service.place_order(
        "reader@example.com", [Item("코드 컴플리트 2", 35_000, 1)], DELIVERIES["standard"], NoCoupon()
    )
    service.place_order(
        "student@example.com", [Item("클린 코드", 12_000, 1)], DELIVERIES["express"], COUPONS["WELCOME10"]
    )


if __name__ == "__main__":
    main()
