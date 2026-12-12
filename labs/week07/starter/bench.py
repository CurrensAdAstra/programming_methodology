"""측정 도구 - 7주차 실습. 자료 버전: 0.3.0

실행: python bench.py 5000 10000 20000
입력 크기마다 analyze를 5번 실행해 중앙값과 범위(초)를 출력한다.
입력 생성은 측정 범위 밖에서 한 번만 한다.
"""
import statistics
import sys
import timeit

from logstat import analyze
from make_log import make_log

REPEAT = 5


def measure(size: int) -> list[float]:
    lines = make_log(size)  # 측정 범위 밖
    return timeit.repeat(lambda: analyze(lines), repeat=REPEAT, number=1)


if __name__ == "__main__":
    sizes = [int(text) for text in sys.argv[1:]] or [5_000, 10_000, 20_000]
    print(f"{'n':>8} {'median(s)':>10} {'min(s)':>10} {'max(s)':>10}")
    for size in sizes:
        runs = measure(size)
        print(f"{size:>8} {statistics.median(runs):>10.4f} {min(runs):>10.4f} {max(runs):>10.4f}")
