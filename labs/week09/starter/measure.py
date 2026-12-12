"""함수별 실행 시간 측정 - 9주차 실습. 자료 버전: 0.3.0

실행: python measure.py 40000
네 기능을 각각 3번 실행해 중앙값(초)을 출력한다. 입력 생성과 parse는 측정 범위 밖이다.
"""
import statistics
import sys
import timeit

from logstat2 import category_counts, daily_latency, error_rate, parse, process_queue
from make_log import make_log

if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 40_000
    lines = make_log(size)
    records = parse(lines)
    targets = [
        ("daily_latency", lambda: daily_latency(records)),
        ("error_rate", lambda: error_rate(lines)),
        ("process_queue", lambda: process_queue(records)),
        ("category_counts", lambda: category_counts(records)),
    ]
    print(f"n = {size}")
    for name, call in targets:
        runs = timeit.repeat(call, repeat=3, number=1)
        print(f"{name:<16} median {statistics.median(runs):.4f}s  (min {min(runs):.4f}, max {max(runs):.4f})")
