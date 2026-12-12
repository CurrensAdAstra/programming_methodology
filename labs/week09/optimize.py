"""필터 최적화: 순서와 중복을 보존하며 list와 set 검색을 비교한다."""
import statistics
import timeit
import tracemalloc

def baseline(items, allowed):
    return [item for item in items if item in allowed]

def optimized(items, allowed):
    allowed_set = set(allowed)
    return [item for item in items if item in allowed_set]

def measure_peak(fn, items, allowed):
    tracemalloc.start()
    try:
        result = fn(items, allowed)
        _, peak = tracemalloc.get_traced_memory()
        return len(result), peak
    finally:
        tracemalloc.stop()

def main():
    items = list(range(10000)); allowed = list(range(0, 10000, 2))
    assert baseline(items, allowed) == optimized(items, allowed)
    for fn in (baseline, optimized):
        times = timeit.repeat(lambda: fn(items, allowed), repeat=5, number=1)
        print(fn.__name__, 'median seconds', statistics.median(times),
              'range', (min(times), max(times)), 'count/peak bytes', measure_peak(fn, items, allowed))

if __name__ == '__main__':
    main()
