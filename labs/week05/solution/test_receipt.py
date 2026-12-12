"""5주차 실습 테스트. 자료 버전: 0.3.0

시작 코드에서는 일부가 실패하고, 결함 3개를 모두 고치면 전부 통과한다.
실행: python -m pytest -q
"""
import pytest

from receipt import Item, category_totals, discount_rate, format_report, load_items

HEADER = "name,unit_price,quantity,category\n"


def test_subtotal_in_report_single_item():
    items = [Item("노트", 1500, 2, "etc")]
    assert "합계: 3,000원" in format_report(items)


def test_category_totals_adds_items_in_same_category():
    items = [Item("사과", 3000, 4, "food"), Item("우유", 2500, 2, "food")]
    assert category_totals(items) == {"food": 17000}


@pytest.mark.parametrize(
    ("total", "expected"),
    [(0, 0), (49_999, 0), (50_000, 10), (99_999, 10), (100_000, 20), (150_000, 20)],
)
def test_discount_rate_boundaries(total, expected):
    assert discount_rate(total) == expected


def test_category_with_space_after_comma():
    items = load_items([HEADER, "키보드,45000,1, etc\n"])
    assert "기타: 45,000원" in format_report(items)


def test_full_receipt():
    lines = [
        HEADER,
        "사과,3000,4,food\n",
        "우유,2500,2,food\n",
        "파이썬 책,32000,2,book\n",
        "노트,1500,10,etc\n",
        "키보드,45000,1, etc\n",
    ]
    report = format_report(load_items(lines))
    assert report.splitlines() == [
        "식품: 17,000원",
        "도서: 64,000원",
        "기타: 60,000원",
        "합계: 141,000원",
        "할인: 20%",
        "결제 금액: 112,800원",
    ]
