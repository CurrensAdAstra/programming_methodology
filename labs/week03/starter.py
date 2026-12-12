"""고쳐야 할 CSV 처리기: 실패를 숨기고 파일을 명시적으로 닫지 않는다."""
import csv


def total_from_csv(path):
    source = open(path, encoding="utf-8")
    total = 0
    for row in csv.DictReader(source):
        try:
            total += int(row["quantity"]) * int(row["unit_price"])
        except Exception:
            pass
    return total
