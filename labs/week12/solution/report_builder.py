"""성적 보고서 설정 - 12주차 실습 3 예시 풀이.

자료 버전: 0.3.0

Report는 키워드로만 만들 수 있는 불변 객체다. 설정 값의 검사는 Report가 만들어질 때 한다.
ReportBuilder는 성적을 한 줄씩 받아 그때그때 검사하고, 마지막에 Report를 만든다.
"""
from dataclasses import dataclass
from typing import Self

from rows import SAMPLE_ROWS, Row

@dataclass(frozen=True, kw_only=True)
class Report:
    """성적 보고서의 내용과 표시 방법."""

    title: str
    rows: tuple[Row, ...]
    author: str = "익명"
    sort_by: str = "name"  # "name" 또는 "score"
    descending: bool = False  # 참이면 큰 것부터
    top: int | None = None  # 앞에서부터 몇 명만 보일지. None이면 전부
    show_average: bool = False  # 참이면 마지막 줄에 전체 평균을 보인다

    def __post_init__(self) -> None:
        if not self.title:
            raise ValueError("제목이 비어 있습니다")
        if not self.rows:
            raise ValueError("성적이 한 줄도 없습니다")
        if self.sort_by not in ("name", "score"):
            raise ValueError(f"정렬 기준은 name 또는 score여야 합니다: {self.sort_by!r}")
        if self.top is not None and self.top < 1:
            raise ValueError(f"top은 1 이상이어야 합니다: {self.top}")

    def visible_rows(self) -> list[Row]:
        """정렬하고 앞에서부터 top명을 고른다."""
        ordered = sorted(self.rows, key=lambda row: getattr(row, self.sort_by), reverse=self.descending)
        return ordered if self.top is None else ordered[: self.top]

    def average(self) -> float:
        """전체 학생의 평균 점수(보이지 않는 학생 포함)."""
        return sum(row.score for row in self.rows) / len(self.rows)

    def render(self) -> str:
        lines = [f"{self.title} (작성: {self.author})"]
        lines += [f"{row.name} {row.score:.1f}" for row in self.visible_rows()]
        if self.show_average:
            lines.append(f"평균 {self.average():.1f}")
        return "\n".join(lines)


def make_sample_report() -> Report:
    """점수 높은 순으로 상위 3명. 평균은 보이지 않는다."""
    return Report(
        title="2026-1 프로그래밍 방법론",
        rows=tuple(SAMPLE_ROWS),
        author="홍길동",
        sort_by="score",
        descending=True,
        top=3,
    )


class ReportBuilder:
    """Report를 단계별로 만든다(빌더).

    성적은 add_row로 한 줄씩 받고, 받을 때마다 검사한다(점수 범위 0~100, 이름 중복).
    설정 메서드는 모두 자기 자신을 돌려주므로 이어서 부를 수 있다.
    build는 모아 둔 값으로 Report를 만든다. 설정 값 자체의 검사는 Report가 한다.
    """

    def __init__(self, title: str) -> None:
        self._title = title
        self._rows: list[Row] = []
        self._author = "익명"
        self._sort_by = "name"
        self._descending = False
        self._top: int | None = None
        self._show_average = False

    def add_row(self, name: str, score: float) -> Self:
        if not 0 <= score <= 100:
            raise ValueError(f"점수는 0~100이어야 합니다: {name} {score}")
        if any(row.name == name for row in self._rows):
            raise ValueError(f"이름이 중복되었습니다: {name}")
        self._rows.append(Row(name, score))
        return self

    def by_author(self, author: str) -> Self:
        self._author = author
        return self

    def sorted_by(self, key: str, *, descending: bool = False) -> Self:
        self._sort_by = key
        self._descending = descending
        return self

    def top(self, count: int) -> Self:
        self._top = count
        return self

    def with_average(self) -> Self:
        self._show_average = True
        return self

    def build(self) -> Report:
        return Report(
            title=self._title,
            rows=tuple(self._rows),
            author=self._author,
            sort_by=self._sort_by,
            descending=self._descending,
            top=self._top,
            show_average=self._show_average,
        )


def report_from_lines(title: str, lines: list[str]) -> Report:
    """'이름,점수' 줄들로 보고서를 만든다. 잘못된 줄이 있으면 몇째 줄인지 알려 준다."""
    builder = ReportBuilder(title)
    for number, line in enumerate(lines, start=1):
        try:
            name, score = line.split(",")
            builder.add_row(name.strip(), float(score))
        except ValueError as error:
            raise ValueError(f"{number}번째 줄 {line!r}: {error}") from error
    return builder.build()


if __name__ == "__main__":
    print(make_sample_report().render())
