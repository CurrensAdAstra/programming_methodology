"""CSV 주문의 형식과 범위를 검증한다."""

import csv
from pathlib import Path


class InvalidOrderError(ValueError):
    """주문 파일의 내용이 계약에 맞지 않는다."""


def total_from_csv(path: str | Path) -> int:
    """상품명, 수량, 단가 열을 읽어 합계를 원 단위 정수로 반환한다."""
    total = 0
    with open(path, encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        required = {"name", "quantity", "unit_price"}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise InvalidOrderError("필수 열: name, quantity, unit_price")
        for row in reader:
            line = reader.line_num
            if not row["name"] or not row["name"].strip():
                raise InvalidOrderError(f"{line}행: 상품명이 비어 있습니다")
            try:
                quantity = int(row["quantity"] or "")
                unit_price = int(row["unit_price"] or "")
            except ValueError as exc:
                raise InvalidOrderError(f"{line}행: 수량과 단가는 정수여야 합니다") from exc
            if quantity < 1 or unit_price < 0:
                raise InvalidOrderError(f"{line}행: 수량은 1 이상, 단가는 0 이상이어야 합니다")
            total += quantity * unit_price
    return total
