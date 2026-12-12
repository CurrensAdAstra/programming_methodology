"""12주차: 제품 생성과 설정 검증."""
from dataclasses import dataclass
from html import escape
from typing import Protocol


class Writer(Protocol):
    def write(self, text: str) -> str: ...


class TextWriter:
    def write(self, text: str) -> str:
        return text


class HtmlWriter:
    def write(self, text: str) -> str:
        return f'<p>{escape(text)}</p>'


def make_writer(kind: str) -> Writer:
    constructors = {'text': TextWriter, 'html': HtmlWriter}
    try:
        constructor = constructors[kind]
    except KeyError as exc:
        raise ValueError(f'지원하지 않는 형식: {kind}') from exc
    return constructor()


@dataclass(frozen=True)
class RequestConfig:
    url: str
    timeout: float = 3.0

    def __post_init__(self) -> None:
        if not self.url.startswith(('https://', 'http://')):
            raise ValueError('HTTP URL이 필요하다')
        if self.timeout <= 0:
            raise ValueError('timeout은 양수여야 한다')
