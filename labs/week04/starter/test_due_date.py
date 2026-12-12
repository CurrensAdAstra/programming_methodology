"""4주차 실습 4 - due_date.py의 테스트(TDD). 자료 버전: 0.3.0

실행: python -m pytest -q test_due_date.py
실습 문서의 순서대로 테스트를 하나씩 추가한다. 추가할 때마다 실패를 먼저 확인한다.
"""
from datetime import date

# 1단계에서 이 줄 위에 `from due_date import due_date`를, 7단계에서 `import pytest`를 더한다.

NO_CLOSED_DAYS: set[date] = set()
