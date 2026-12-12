"""6주차 예제: 재현 가능한 CSV 집계와 맥락 로그."""
import logging
log = logging.getLogger(__name__)

def total_amount(rows):
    total = 0
    for number, row in enumerate(rows, 1):
        try:
            quantity = int(row['quantity'])
            price = int(row['price'])
            if quantity < 0 or price < 0:
                raise ValueError('음수 금액 또는 수량')
        except (ValueError, KeyError) as exc:
            log.warning('invalid row=%d reason=%s', number, type(exc).__name__)
            raise ValueError(f'행 {number} 오류') from exc
        total += quantity * price
    return total
