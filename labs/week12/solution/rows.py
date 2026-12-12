"""성적 자료 - 12주차 실습 공용. 자료 버전: 0.3.0"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Row:
    """학생 한 명의 성적."""

    name: str
    score: float


SAMPLE_ROWS = [Row("김하늘", 91.3), Row("이도윤", 78.0), Row("박서준", 85.6), Row("최지우", 66.4)]
