"""재고 집계기 - 6주차 실습 예시 풀이.

자료 버전: 0.3.0
실행: python stock.py data/mon.csv data/tue.csv data/wed.csv

파일마다 그날의 입출고만 집계해 품목별 순증감을 출력한다.
로그는 표준 오류로 나간다. 로그만 파일로 받으려면 명령 끝에 2> log.txt를 붙인다.
"""
import logging
import sys

logger = logging.getLogger(__name__)  # [실습 1] 모듈마다 자기 이름의 로거를 쓴다.


def parse_line(line: str) -> tuple[str, str, int]:
    """'품목코드,구분,수량' 한 줄을 (코드, 구분, 수량)으로 바꾼다."""
    code, kind, text = line.strip().split(",")
    quantity = int(text)
    if quantity < 1:
        raise ValueError(f"수량은 1 이상이어야 한다: {quantity}")
    return code, kind, quantity


def apply(lines: list[str], stock: dict[str, int] | None = None) -> dict[str, int]:
    """입출고 줄들을 반영한 품목별 수량을 반환한다.

    stock을 주면 그 재고에 이어서 집계하고, 주지 않으면 빈 재고에서 시작한다.
    """
    # [실습 4 수정] 기본값 {}는 함수 정의 때 한 번만 만들어져 호출 사이에 공유된다.
    # None을 기본값으로 두고 호출할 때마다 새 사전을 만든다.
    if stock is None:
        stock = {}
    # [실습 1] 함수에 들어올 때의 상태를 남긴다. 값은 %로 넘겨 필요할 때만 문자열로 만든다.
    logger.info("집계 시작: 입력 %d줄, 시작 재고 %d품목", len(lines), len(stock))
    for number, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue
        code, kind, quantity = parse_line(line)
        if kind == "IN":
            stock[code] = stock.get(code, 0) + quantity
        elif kind == "OUT":
            stock[code] = stock.get(code, 0) - quantity
        else:
            raise ValueError(f"알 수 없는 구분: {kind}")
        logger.debug("%d행: %s %s %d -> 현재 %d", number, code, kind, quantity, stock[code])
    logger.info("집계 끝: %d품목", len(stock))
    return stock


def report(stock: dict[str, int]) -> str:
    """품목 코드순으로 '코드: 증감'을 한 줄씩 만든다."""
    lines = []
    for code in sorted(stock):
        lines.append(f"{code}: {stock[code]:+d}")
    lines.append(f"합계: {sum(stock.values()):+d}")
    return "\n".join(lines)


def main(paths: list[str]) -> None:
    # [실습 1] 수준과 형식은 프로그램 시작 지점에서 한 번만 정한다.
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    for path in paths:
        with open(path, encoding="utf-8") as source:
            stock = apply(source.readlines())
        print(f"== {path}")
        print(report(stock))


if __name__ == "__main__":
    main(sys.argv[1:])
