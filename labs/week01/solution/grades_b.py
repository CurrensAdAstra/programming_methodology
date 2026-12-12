"""성적 처리 B - 1주차 실습. 자료 버전: 0.3.0

실습 4의 변경 요청(A+ 신설)을 반영한 예시 풀이. 고친 곳은 표 한 줄이다.
"""

MIN_SCORE = 0
MAX_SCORE = 100

# (하한 점수, 등급). 위에서부터 차례로 검사하므로 높은 기준을 먼저 적는다.
GRADE_CUTOFFS = [(95, "A+"), (90, "A"), (80, "B"), (70, "C"), (60, "D")]  # [변경] A+ 추가
FAILING_GRADE = "F"
ALL_GRADES = [letter for _, letter in GRADE_CUTOFFS] + [FAILING_GRADE]


def check_score(score: int) -> None:
    """점수가 0~100 사이의 정수가 아니면 ValueError를 낸다."""
    if not isinstance(score, int) or not MIN_SCORE <= score <= MAX_SCORE:
        raise ValueError(f"점수는 {MIN_SCORE}~{MAX_SCORE} 사이의 정수여야 한다: {score!r}")


def letter_grade(score: int) -> str:
    """점수 하나를 등급 문자로 바꾼다."""
    check_score(score)
    for cutoff, letter in GRADE_CUTOFFS:
        if score >= cutoff:
            return letter
    return FAILING_GRADE


def summarize(scores: list[int]) -> tuple[float, dict[str, int]]:
    """평균(소수 첫째 자리까지 반올림)과 등급별 인원을 돌려준다."""
    if not scores:
        raise ValueError("점수가 하나도 없다")
    distribution = {letter: 0 for letter in ALL_GRADES}
    for score in scores:
        distribution[letter_grade(score)] += 1
    average = round(sum(scores) / len(scores), 1)
    return average, distribution
