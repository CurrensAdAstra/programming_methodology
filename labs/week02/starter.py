"""분해할 예제. 터미널에서 직접 실행한다."""

p = int(input("단가(원): "))
q = int(input("수량: "))
if p < 0 or q < 1:
    print("잘못된 값")
else:
    x = p * q
    print("합계:", x, "원")
