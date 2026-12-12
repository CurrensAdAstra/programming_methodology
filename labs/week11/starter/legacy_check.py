"""11주차 실습 1 - 예전 코드를 테스트하기 어려운 이유를 보여 주는 테스트. 자료 버전: 0.3.0

실행: python -m pytest -q legacy_check.py
파일 이름이 test_로 시작하지 않아서, 폴더 전체를 테스트할 때는 실행되지 않는다.
처음 실행하면 통과한다. 같은 명령을 한 번 더 실행해 본다.
"""
from legacy_orders import OrderService

BOOK = {"title": "코드 컴플리트 2", "price": 35_000, "quantity": 1}


def test_first_order_gets_id_1():
    service = OrderService()
    assert service.place_order("reader@example.com", [BOOK], "standard") == 1
