import logging
import pytest
from parser import total_amount

def test_total():
    assert total_amount([{'price': '100', 'quantity': '2'}]) == 200

def test_invalid_row_reports_context(caplog):
    with caplog.at_level(logging.WARNING), pytest.raises(ValueError, match='행 2 오류'):
        total_amount([{'price':'100','quantity':'2'}, {'price':'9','quantity':'-1'}])
    assert 'row=2' in caplog.text
    assert "'quantity': '-1'" not in caplog.text
