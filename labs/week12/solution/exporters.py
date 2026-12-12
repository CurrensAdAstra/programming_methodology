"""성적 내보내기 - 12주차 실습 1 예시 풀이.

자료 버전: 0.3.0

형식마다 클래스를 하나씩 두고, register 데코레이터로 형식 이름과 함께 등록한다.
make_exporter(팩토리)는 등록부에서 클래스를 찾아 객체를 만든다.
새 형식은 클래스 하나를 더하고 등록하면 끝난다. 팩토리와 기존 함수는 고치지 않는다.
"""
import json
from collections.abc import Callable
from typing import Protocol, TypeVar

from rows import Row


# ---------------------------------------------------------------------------
# 기존 함수. 호출하는 쪽을 깨지 않도록 이름과 서명은 그대로 두고, 안쪽만 팩토리에 맡긴다.
# ---------------------------------------------------------------------------
def export(rows: list[Row], fmt: str) -> str:
    """성적 목록을 fmt 형식의 문자열로 바꾼다. 점수는 소수 첫째 자리까지."""
    return make_exporter(fmt).export(rows)


def extension_for(fmt: str) -> str:
    """fmt 형식으로 저장할 때 쓸 파일 확장자."""
    return make_exporter(fmt).extension


# ---------------------------------------------------------------------------
# 새 설계
# ---------------------------------------------------------------------------
class Exporter(Protocol):
    """내보내기 형식이 지켜야 할 약속."""

    extension: str  # 저장할 때 쓸 확장자. 예: ".csv"

    def export(self, rows: list[Row]) -> str:
        """성적 목록을 이 형식의 문자열로 바꾼다."""
        ...


EXPORTERS: dict[str, type[Exporter]] = {}  # 형식 이름 -> 내보내기 클래스. register가 채운다.

T = TypeVar("T", bound=Exporter)


def register(fmt: str) -> Callable[[type[T]], type[T]]:
    """클래스를 형식 이름 fmt로 EXPORTERS에 등록하는 데코레이터. 클래스는 그대로 돌려준다."""

    def decorate(cls: type[T]) -> type[T]:
        EXPORTERS[fmt] = cls
        return cls

    return decorate


def make_exporter(fmt: str) -> Exporter:
    """형식 이름으로 내보내기 객체를 만든다(팩토리).

    등록되지 않은 형식이면 ValueError. 메시지에 가능한 형식을 이름순으로 보여 준다.
    예: "지원하지 않는 형식: pdf (가능한 형식: csv, json, md)"
    """
    try:
        exporter_class = EXPORTERS[fmt]
    except KeyError:
        available = ", ".join(sorted(EXPORTERS))
        raise ValueError(f"지원하지 않는 형식: {fmt} (가능한 형식: {available})") from None
    return exporter_class()


@register("csv")
class CsvExporter:
    extension = ".csv"

    def export(self, rows: list[Row]) -> str:
        lines = ["name,score"] + [f"{row.name},{row.score:.1f}" for row in rows]
        return "\n".join(lines)


@register("json")
class JsonExporter:
    extension = ".json"

    def export(self, rows: list[Row]) -> str:
        data = [{"name": row.name, "score": round(row.score, 1)} for row in rows]
        return json.dumps(data, ensure_ascii=False)


@register("md")
class MarkdownExporter:
    extension = ".md"

    def export(self, rows: list[Row]) -> str:
        lines = ["| 이름 | 점수 |", "|---|---|"] + [f"| {row.name} | {row.score:.1f} |" for row in rows]
        return "\n".join(lines)


@register("tsv")
class TsvExporter:
    """[실습 1의 3단계] 새 형식. 팩토리와 기존 함수는 고치지 않았다."""

    extension = ".tsv"

    def export(self, rows: list[Row]) -> str:
        lines = ["name\tscore"] + [f"{row.name}\t{row.score:.1f}" for row in rows]
        return "\n".join(lines)
