"""성적 내보내기 - 12주차 실습 1용 시작 코드.

자료 버전: 0.3.0

위쪽의 export, extension_for는 지금 프로그램 곳곳에서 쓰는 함수다. 형식마다 갈라지는
if 문이 두 함수에 흩어져 있어서, 새 형식을 넣으려면 두 곳을 모두 고쳐야 한다.

아래쪽은 새 설계의 뼈대다. 형식마다 클래스를 하나씩 두고, 형식 이름으로 객체를 만들어 주는
팩토리 함수 make_exporter를 둔다. 실습 1에서 뼈대를 채우고, 위쪽 두 함수가 팩토리를 쓰게 바꾼다.
"""
import json
from collections.abc import Callable
from typing import Protocol, TypeVar

from rows import Row


# ---------------------------------------------------------------------------
# 지금 쓰는 함수. 실습 1의 4단계에서 팩토리를 쓰도록 바꾼다.
# ---------------------------------------------------------------------------
def export(rows: list[Row], fmt: str) -> str:
    """성적 목록을 fmt 형식의 문자열로 바꾼다. 점수는 소수 첫째 자리까지."""
    if fmt == "csv":
        lines = ["name,score"] + [f"{row.name},{row.score:.1f}" for row in rows]
        return "\n".join(lines)
    elif fmt == "json":
        data = [{"name": row.name, "score": round(row.score, 1)} for row in rows]
        return json.dumps(data, ensure_ascii=False)
    elif fmt == "md":
        lines = ["| 이름 | 점수 |", "|---|---|"] + [f"| {row.name} | {row.score:.1f} |" for row in rows]
        return "\n".join(lines)
    raise ValueError(f"지원하지 않는 형식: {fmt}")


def extension_for(fmt: str) -> str:
    """fmt 형식으로 저장할 때 쓸 파일 확장자."""
    if fmt == "csv":
        return ".csv"
    elif fmt == "json":
        return ".json"
    elif fmt == "md":
        return ".md"
    raise ValueError(f"지원하지 않는 형식: {fmt}")


# ---------------------------------------------------------------------------
# 새 설계. 실습 1에서 채운다.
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
    raise NotImplementedError("실습 1: EXPORTERS에서 클래스를 찾아 객체를 만든다")


@register("csv")
class CsvExporter:
    """채워 둔 예. 나머지 형식도 이 모양으로 만든다."""

    extension = ".csv"

    def export(self, rows: list[Row]) -> str:
        lines = ["name,score"] + [f"{row.name},{row.score:.1f}" for row in rows]
        return "\n".join(lines)


@register("json")
class JsonExporter:
    extension = ".json"

    def export(self, rows: list[Row]) -> str:
        raise NotImplementedError("실습 1: 위쪽 export 함수의 json 부분을 옮긴다")


@register("md")
class MarkdownExporter:
    extension = ".md"

    def export(self, rows: list[Row]) -> str:
        raise NotImplementedError("실습 1: 위쪽 export 함수의 md 부분을 옮긴다")


# 실습 1의 3단계: 여기에 TSV 형식을 더한다.
