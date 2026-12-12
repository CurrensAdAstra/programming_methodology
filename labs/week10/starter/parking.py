"""주차 요금 계산 (새 설계) - 10주차 실습용 시작 코드.

자료 버전: 0.3.0

요금 규칙
- 주차 시간은 입차부터 출차까지를 분 단위로 센다. 초는 버린다.
- 처음 30분까지 1,000원, 그 뒤로 10분마다 500원이다. 10분이 안 되는 시간도 10분으로 센다.
- 한 번 주차한 요금은 20,000원을 넘지 않는다.
- 할인에 여러 개 해당하면 할인율이 가장 큰 것 하나만 적용한다. 원 미만은 버린다.

할인 종류(실습 3, 4에서 만든다): 경차 50%, 전기차 30%, 장애인 차량 80%, 주말 입차 30%.
"""

FIRST_PERIOD_MINUTES = 30
FIRST_PERIOD_FEE = 1_000  # 원
UNIT_MINUTES = 10
UNIT_FEE = 500  # 원
MAX_FEE = 20_000  # 원


def base_fee(minutes: int) -> int:
    """할인 전 요금(원)."""
    if minutes <= FIRST_PERIOD_MINUTES:
        return FIRST_PERIOD_FEE
    extra_units = -(-(minutes - FIRST_PERIOD_MINUTES) // UNIT_MINUTES)  # 올림 나눗셈
    return min(FIRST_PERIOD_FEE + extra_units * UNIT_FEE, MAX_FEE)


# 실습 1: 여기에 Ticket 클래스를 만든다.

# 실습 3: 여기에 FixedDiscount, Vehicle, 할인 상수, parking_fee를 만든다.

# 실습 4: 여기에 Discount 프로토콜과 WeekendDiscount를 만든다.
