"""줄 단위 프로파일 - 9주차 실습 1. 자료 버전: 0.3.0

준비: python -m pip install line_profiler
실행: python lineprof.py 40000
daily_latency 함수를 줄 단위로 계측해 줄마다 실행 횟수와 시간을 출력한다.
"""
import sys

from line_profiler import LineProfiler

from logstat2 import daily_latency, parse
from make_log import make_log

if __name__ == "__main__":
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 40_000
    records = parse(make_log(size))  # 계측 범위 밖
    profiler = LineProfiler(daily_latency)  # 계측할 함수를 등록한다
    profiler.runcall(daily_latency, records)  # 계측하면서 한 번 실행한다
    profiler.print_stats()
