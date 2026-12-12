"""영수증 계산기 - 5주차 실습 예시 풀이.

자료 버전: 0.3.0
실행: python receipt.py orders.csv

시작 코드의 결함 3개를 고친 버전이다. 고친 곳에 [수정] 주석을 달았다.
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
    # [수정 1] 쉼표 뒤 공백이 분류 이름에 섞이지 않도록 각 필드의 공백을 제거한다.
    name, unit_price, quantity, category = (field.strip() for field in line.split(","))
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
        # [수정 2] 덮어쓰지 않고 같은 분류의 기존 합계에 더한다.
        totals[item.category] = totals.get(item.category, 0) + amount
    return totals


def discount_rate(total: int) -> int:
    """할인율(%). 5만 원 이상 10%, 10만 원 이상 20%."""
    # [수정 3] 더 큰 기준을 먼저 검사해야 20% 구간에 도달한다.
    if total >= 100_000:
        return 20
    if total >= 50_000:
        return 10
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
