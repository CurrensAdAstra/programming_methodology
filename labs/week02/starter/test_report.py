"""2주차 실습 테스트. 자료 버전: 0.3.0

프로그램을 실제로 실행해서 출력이 expected_report.txt와 한 글자도 다르지 않은지 확인한다.
코드를 어떻게 고쳐 쓰든 이 테스트가 통과하면 겉으로 보이는 동작은 그대로다.
실행: python -m pytest -q
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def run_report(loans_path, members_path, today):
    """library_report.py를 별도 프로세스로 실행하고 화면 출력을 문자열로 돌려준다."""
    result = subprocess.run(
        [sys.executable, "library_report.py", str(loans_path), str(members_path), today],
        cwd=HERE,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONUTF8": "1"},  # Windows에서도 출력을 UTF-8로 받는다
        check=True,
    )
    return result.stdout


def test_report_output_is_unchanged():
    expected = (HERE / "expected_report.txt").read_text(encoding="utf-8")
    assert run_report("loans.csv", "members.csv", "2026-03-31") == expected
