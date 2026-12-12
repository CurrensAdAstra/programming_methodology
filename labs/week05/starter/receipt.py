"""영수증 계산기 - 5주차 실습용 시작 코드.

자료 버전: 0.3.0
실행: python receipt.py orders.csv

이 파일에는 결함이 3개 들어 있다. 위치는 표시하지 않았다.
"""
import sys
from dataclasses import dataclass

CATEGORY_LABELS = {"food": "식품", "book": "도서", "etc": "기타"}


@dataclass
class Item:
    name: str
    unit_price: int  # 원
    quantity: int
    category: str  # CATEGORY_LABELS의 키


def parse_line(line: str) -> Item:
    """'이름,단가,수량,분류' 한 줄을 Item으로 바꾼다."""
    name, unit_price, quantity, category = line.rstrip("\n").split(",")
    return Item(name, int(unit_price), int(quantity), category)


def load_items(lines: list[str]) -> list[Item]:
    """첫 줄(헤더)을 건너뛰고 빈 줄이 아닌 줄을 모두 읽는다."""
    items = []
    for line in lines[1:]:
        if line.strip():
            items.append(parse_line(line))
    return items


def subtotal(items: list[Item]) -> int:
    """할인 전 합계."""
    total = 0
    for item in items:
        total += item.unit_price * item.quantity
    return total


def category_totals(items: list[Item]) -> dict[str, int]:
    """분류별 합계."""
    totals: dict[str, int] = {}
    for item in items:
        amount = item.unit_price * item.quantity
        totals[item.category] = amount
    return totals


def discount_rate(total: int) -> int:
    """할인율(%). 5만 원 이상 10%, 10만 원 이상 20%."""
    if total >= 50_000:
        return 10
    if total >= 100_000:
        return 20
    return 0


def format_report(items: list[Item]) -> str:
    """분류별 합계, 할인율, 결제 금액을 여러 줄 문자열로 만든다."""
    report = []
    for category, amount in category_totals(items).items():
        label = CATEGORY_LABELS[category]
        report.append(f"{label}: {amount:,}원")
    total = subtotal(items)
    rate = discount_rate(total)
    payment = total * (100 - rate) // 100
    report.append(f"합계: {total:,}원")
    report.append(f"할인: {rate}%")
    report.append(f"결제 금액: {payment:,}원")
    return "\n".join(report)


def main(path: str) -> None:
    with open(path, encoding="utf-8") as source:
        items = load_items(source.readlines())
    print(format_report(items))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "orders.csv")
