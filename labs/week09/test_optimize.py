from optimize import baseline, optimized

def test_same_order_and_duplicates():
    for items, allowed in [([], []), ([3, 1, 3, 2], [3, 3, 8]), ([1], [])]:
        assert baseline(items, allowed) == optimized(items, allowed)
