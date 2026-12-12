"""예시 풀이: 원 단위 금액은 정수로 다루고 소수점은 버린다."""
def total(lines, discount=0):
    if not 0 <= discount <= 100:
        raise ValueError('할인율은 0 이상 100 이하여야 합니다')
    subtotal = sum(price * quantity for price, quantity in lines)
    return subtotal * (100 - discount) // 100

def latest(items):
    if not items:
        raise ValueError('항목이 비었습니다')
    return items[-1]
