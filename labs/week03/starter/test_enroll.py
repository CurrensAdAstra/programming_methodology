"""3주차 실습 테스트. 자료 버전: 0.3.0

프로그램을 별도 프로세스로 실행해 화면 출력, 오류 출력, 종료 코드를 확인한다.
시작 코드에서는 1개만 통과한다. 실습마다 표시된 테스트가 통과하게 된다.
실행: python -m pytest -q
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def run(*args, optimize=False):
    """enroll.py를 실행하고 (종료 코드, 화면 출력, 오류 출력)을 돌려준다."""
    command = [sys.executable] + (["-O"] if optimize else []) + ["enroll.py", *args]
    result = subprocess.run(
        command,
        cwd=HERE,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    return result.returncode, result.stdout, result.stderr


def rejection_line(stdout, line_no):
    """'N행 거절: ...' 줄을 찾아 돌려준다. 없으면 빈 문자열."""
    for line in stdout.splitlines():
        if line.startswith(f"{line_no}행 거절:"):
            return line
    return ""


def test_valid_requests_are_enrolled():
    """처음부터 통과한다. 고치는 동안 정상 신청의 처리 결과가 바뀌지 않았는지 지킨다."""
    _, stdout, _ = run("courses.csv", "requests.csv")
    for expected in [
        "CS201 프로그래밍 방법론: 2/2명",
        "MA201 선형대수: 1/30명",
        "GE102 영어 회화: 1/1명",
        "20260001: 8학점",
        "20260002: 5학점",
        "20260003: 3학점",
    ]:
        assert expected in stdout


def test_summary_counts_only_successful_requests():
    """[실습 1] 13건 중 6건만 성공했다."""
    _, stdout, _ = run("courses.csv", "requests.csv")
    assert "처리 결과: 성공 6건, 거절 7건" in stdout


def test_each_rejection_has_a_specific_reason():
    """[실습 1] 거절 이유가 원인마다 다르게 적혀야 한다."""
    _, stdout, _ = run("courses.csv", "requests.csv")
    assert "정원" in rejection_line(stdout, 4)
    assert "학점" in rejection_line(stdout, 6)
    assert "CS999" in rejection_line(stdout, 9)
    assert "정원" in rejection_line(stdout, 11)
    assert "이미" in rejection_line(stdout, 13)


def test_broken_catalog_stops_with_line_number():
    """[실습 2] 과목 목록이 깨졌으면 신청을 처리하지 않고, 어느 파일 몇 행인지 알린다."""
    returncode, stdout, stderr = run("courses_broken.csv", "requests.csv")
    assert returncode != 0
    assert "처리 결과" not in stdout
    assert "courses_broken.csv" in stderr
    assert "4행" in stderr


def test_invalid_student_id_is_rejected_even_with_optimizations():
    """[실습 3] python -O로 실행해도 잘못된 학번(8행)은 거절해야 한다."""
    _, stdout, _ = run("courses.csv", "requests.csv", optimize=True)
    assert "학번" in rejection_line(stdout, 8)
    assert "2026004:" not in stdout


def test_catalog_error_is_reported_without_traceback():
    """[실습 4] 사용자에게는 트레이스백 대신 무엇이 잘못됐는지만 알리고 종료 코드 1로 끝낸다."""
    returncode, _, stderr = run("courses_broken.csv", "requests.csv")
    assert returncode == 1
    assert "Traceback" not in stderr
    assert "4행" in stderr


def test_missing_file_is_reported_without_traceback():
    """[실습 4] 없는 파일을 주면 파일 이름을 알리고 종료 코드 1로 끝낸다."""
    returncode, _, stderr = run("courses.csv", "no_such_file.csv")
    assert returncode == 1
    assert "Traceback" not in stderr
    assert "no_such_file.csv" in stderr
