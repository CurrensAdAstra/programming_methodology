"""재고 집계기 - 6주차 실습용 시작 코드.

자료 버전: 0.3.0
실행: python stock.py data/mon.csv data/tue.csv data/wed.csv

파일마다 그날의 입출고만 집계해 품목별 순증감을 출력한다.
"""
import sys


def parse_line(line: str) -> tuple[str, str, int]:
    """'품목코드,구분,수량' 한 줄을 (코드, 구분, 수량)으로 바꾼다."""
    code, kind, text = line.strip().split(",")
    quantity = int(text)
    if quantity < 1:
        raise ValueError(f"수량은 1 이상이어야 한다: {quantity}")
    return code, kind, quantity


def apply(lines: list[str], stock: dict[str, int] = {}) -> dict[str, int]:
    """입출고 줄들을 반영한 품목별 수량을 반환한다.

    stock을 주면 그 재고에 이어서 집계하고, 주지 않으면 빈 재고에서 시작한다.
    """
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        code, kind, quantity = parse_line(line)
        if kind == "IN":
            stock[code] = stock.get(code, 0) + quantity
        elif kind == "OUT":
            stock[code] = stock.get(code, 0) - quantity
        else:
            raise ValueError(f"알 수 없는 구분: {kind}")
    return stock


def report(stock: dict[str, int]) -> str:
    """품목 코드순으로 '코드: 증감'을 한 줄씩 만든다."""
    lines = []
    for code in sorted(stock):
        lines.append(f"{code}: {stock[code]:+d}")
    lines.append(f"합계: {sum(stock.values()):+d}")
    return "\n".join(lines)


def main(paths: list[str]) -> None:
    for path in paths:
        with open(path, encoding="utf-8") as source:
            stock = apply(source.readlines())
        print(f"== {path}")
        print(report(stock))


if __name__ == "__main__":
    main(sys.argv[1:])
