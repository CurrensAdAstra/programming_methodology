"""성적 보고서 설정 - 12주차 실습 3용 시작 코드.

자료 버전: 0.3.0

Report 하나를 만들려면 인자 일곱 개를 순서대로 넘겨야 한다. 불리언 두 개와 숫자 하나는
호출하는 줄만 봐서는 무엇인지 알 수 없다. make_sample_report에 순서가 뒤바뀐 곳이 있다.
실습 3에서 Report를 키워드로만 만들 수 있는 불변 객체로 바꾸고,
성적을 한 줄씩 받아 단계마다 검사하는 빌더(ReportBuilder)를 완성한다.
"""
from typing import Self

from rows import SAMPLE_ROWS, Row


class Report:
    """성적 보고서의 내용과 표시 방법."""

    def __init__(self, title, rows, author, sort_by, descending, top, show_average):
        self.title = title
        self.rows = rows
        self.author = author
        self.sort_by = sort_by  # "name" 또는 "score"
        self.descending = descending  # 참이면 큰 것부터
        self.top = top  # 앞에서부터 몇 명만 보일지. None이면 전부
        self.show_average = show_average  # 참이면 마지막 줄에 전체 평균을 보인다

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
    return Report("2026-1 프로그래밍 방법론", SAMPLE_ROWS, "홍길동", "score", False, 3, True)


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
        raise NotImplementedError("실습 3")

    def by_author(self, author: str) -> Self:
        raise NotImplementedError("실습 3")

    def sorted_by(self, key: str, *, descending: bool = False) -> Self:
        raise NotImplementedError("실습 3")

    def top(self, count: int) -> Self:
        raise NotImplementedError("실습 3")

    def with_average(self) -> Self:
        raise NotImplementedError("실습 3")

    def build(self) -> Report:
        raise NotImplementedError("실습 3")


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
