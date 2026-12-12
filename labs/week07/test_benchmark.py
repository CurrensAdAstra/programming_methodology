from benchmark import count_list, count_set

def test_same_count_for_duplicates_and_empty():
    for items, allowed in [([], []), ([1, 1, 2, 3], [1, 2, 2]), ([4], [])]:
        assert count_list(items, allowed) == count_set(items, allowed)
