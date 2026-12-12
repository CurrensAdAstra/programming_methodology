"""5주차: 디버깅 실습의 수정 전 예제. 각 결함을 찾아 수정하세요."""

def total(lines, discount=0):
    subtotal = 0
    for price, quantity in lines:
        subtotal += price + quantity  # BUG 1: 단가와 수량의 관계
    if discount:
        subtotal *= 1 - discount // 100  # BUG 2: 할인율 나눗셈
    return subtotal


def latest(items):
    return items[len(items)]  # BUG 3: 마지막 유효 인덱스

if __name__ == '__main__':
    print('total:', total([(1200, 2), (500, 1)], 10))
    print('latest:', latest(['A', 'B']))
