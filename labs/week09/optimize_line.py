"""kernprof -l -v optimize_line.py 로 실행한다."""
@profile
def baseline(items, allowed):
    return [item for item in items if item in allowed]

if __name__ == '__main__':
    items = list(range(10000))
    allowed = list(range(0, 10000, 2))
    assert len(baseline(items, allowed)) == 5000
