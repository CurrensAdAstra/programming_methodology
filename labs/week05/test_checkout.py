"""수정 전 세 테스트가 실패하고 수정 후 통과해야 한다."""
from checkout import total, latest

def test_multiple_quantities():
    assert total([(1200, 2), (500, 1)]) == 2900

def test_discount():
    assert total([(1000, 1)], 10) == 900

def test_last():
    assert latest(['A', 'B']) == 'B'
