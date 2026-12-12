"""실행: python benchmark.py. 시간은 기기마다 다르다."""
import cProfile
import pstats
import statistics
import timeit

def count_list(items, allowed):
    return sum(item in allowed for item in items)

def count_set(items, allowed):
    lookup = set(allowed)
    return sum(item in lookup for item in items)

def main():
    items = list(range(10000))
    allowed = list(range(0, 10000, 2))
    assert count_list(items, allowed) == count_set(items, allowed) == 5000
    for fn in (count_list, count_set):
        runs = timeit.repeat(lambda: fn(items, allowed), repeat=5, number=1)
        print(fn.__name__, 'median=', statistics.median(runs), 'range=', (min(runs), max(runs)))
    cProfile.runctx('count_list(items, allowed)', globals(), locals(), 'profile.out')
    pstats.Stats('profile.out').strip_dirs().sort_stats('cumulative').print_stats(8)

if __name__ == '__main__':
    main()
