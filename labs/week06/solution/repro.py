"""[실습 2] 최소 재현 사례. 자료 버전: 0.3.0

정상이면 아무것도 출력하지 않고 종료 코드 0, 결함이 있으면 AssertionError로 종료 코드 1.
git bisect run python repro.py 의 판정 명령으로 그대로 쓴다.
"""
from stock import apply

apply(["P01,IN,1"])
assert apply(["P01,IN,1"]) == {"P01": 1}
