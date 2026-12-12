"""메모리 최고치 측정 - 9주차 실습 3. 자료 버전: 0.3.0

실행: python memcheck.py 40000
error_rate가 실행되는 동안 새로 할당한 Python 메모리의 최고치를 출력한다.
"""
import sys
import tracemalloc

from logstat2 import error_rate
from make_log import make_log

if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 40_000
    lines = make_log(size)  # 추적 시작 전에 만든다: 입력 자체는 세지 않는다

    tracemalloc.start()
    result = error_rate(lines)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"n = {size}, 결과 = {result:.4f}")
    print(f"끝났을 때 남은 할당: {current / 1024:,.0f} KiB")
    print(f"실행 중 최고치:      {peak / 1024:,.0f} KiB")
