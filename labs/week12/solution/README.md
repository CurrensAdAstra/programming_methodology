---
title: 12주차 실습 예시 풀이 (강사용)
version: 0.3.0
updated: 2026-12-12
---

# 12주차 실습 예시 풀이 (강사용)

학생에게는 `starter` 폴더만 배포한다. 이 폴더는 실습 1~4를 모두 마친 상태다. `singleton_check.py`는 실습 4에서 지우므로 이 폴더에는 없다.

```sh
cd labs/week12/solution
python -m pytest -q      # 39 passed
ruff check .             # All checks passed!
mypy .                   # Success: no issues found in 9 source files
python report_builder.py
python numbering.py
```

네 모듈은 `mypy --strict`도 통과한다(테스트 파일 제외).

## 단계별 기대 결과

Python 3.12, pytest 8 환경에서 실제로 실행한 결과다.

| 시점 | `test_exporters` | `test_documents` | `test_report_builder` | `test_numbering` |
|---|---|---|---|---|
| 처음 | 7 passed, 7 failed | 2 passed, 5 failed | 14 failed | 4 failed |
| 실습 1의 2단계 후 | 12 passed, 2 failed | | | |
| 실습 1의 3단계 후 | 13 passed, 1 failed | | | |
| 실습 1의 4단계 후 | 14 passed | | | |
| 실습 2의 2단계 후 | | 4 passed, 3 failed | | |
| 실습 2의 3단계 후 | | 5 passed, 2 failed | | |
| 실습 2의 4단계 후 | | 7 passed | | |
| 실습 3에서 `Report`만 바꾼 직후 | | | 8 passed, 6 failed | |
| 실습 3의 3단계 후 | | | 9 passed, 5 failed | |
| 실습 3의 4단계 후 | | | 14 passed | |
| 실습 4의 2단계 후 | | | | 4 passed |

폴더 전체로는 처음 `30 failed, 9 passed`, 마지막 `39 passed`다.

`singleton_check.py`(실습 4의 1단계):

| 명령 | 결과 | 실패 메시지 |
|---|---|---|
| `::test_numbers_increase_one_by_one`만 | 1 passed | |
| 파일 전체 | 1 failed, 1 passed | `assert ('R-0002 중간고사', 'R-0003 기말고사') == ('R-0001 중간고사', 'R-0002 기말고사')` |
| 순서를 바꿔 둘 다 | 1 failed, 1 passed | `assert 'R-0003 1학기 성적' == 'R-0001 1학기 성적'` |

`ReportNumberer._instance = None`으로 되돌리는 autouse 픽스처를 넣으면 세 명령 모두 통과한다(확인 질문의 임시방편). 번호기를 주입하도록 바꾼 뒤에는 `TypeError`로 2개 모두 실패한다.

## 실습별 메모

### 실습 1

- `make_exporter`가 객체 대신 클래스를 돌려주는 실수가 흔하다. 테스트는 `TypeError: CsvExporter.export() missing 1 required positional argument: 'rows'`로 실패하고, mypy는 `Incompatible return value type (got "type[Exporter]", expected "Exporter")`로 그 줄을 짚는다.
- `EXPORTERS.get(fmt)()`처럼 쓰면 모르는 형식에서 `TypeError: 'NoneType' object is not callable`이 난다. 3주차의 "오류는 원인에 가까운 곳에서 알린다"와 연결한다.
- mypy 실험의 메시지(`Value of type variable "T" of function cannot be ...`)는 읽기 어렵다. "T는 `Exporter` 약속을 지키는 클래스여야 하는데 이 클래스는 아니다"로 풀어 준다.

확인 질문 답:

- 처음 코드에서는 `export`와 `extension_for` 두 함수의 if 사슬을 모두 고쳐야 한다. 실제 프로그램이라면 도움말, 명령줄 선택지 등 형식을 묻는 모든 곳이 더해진다. 새 설계에서는 클래스 하나를 더하는 것뿐이다.
- 메시지가 `sorted(EXPORTERS)`로 만들어지기 때문이다. 형식 목록의 정본이 등록부 한 곳에 있다.
- 다른 패키지(플러그인)가 형식을 더하는 경우, 고객사마다 다른 형식을 따로 배포하는 경우, 테스트에서 가짜 형식을 끼우는 경우.
- 쓰지 않는 것이 좋다. 함수 하나면 충분하고, 형식이 실제로 늘어날 때 바꾸면 된다. 6주차의 회귀 테스트가 있으면 그때 바꾸어도 안전하다.

### 실습 2

- `HtmlFooter`에서 `escape`를 빠뜨리면 `test_html_escapes_special_characters`만 실패한다.
- `build_document` 안에 `isinstance(factory, HtmlFactory)` 같은 분기를 넣는 학생이 있다. 테스트는 통과하지만 패턴의 요점을 놓친 것이므로 감점한다.
- 6번 실험의 mypy 메시지에는 빠진 메서드 이름이 나오지 않는다. "약속을 더 이상 지키지 않는다"는 뜻으로 읽게 한다. 시간이 모자라면 6번은 강사가 시연한다.

확인 질문 답:

- `HtmlFactory.footer`가 `MarkdownFooter`를 돌려주도록 쓰거나, `build_document`가 공장을 거치지 않고 부분을 직접 만들어야 한다. 둘 다 공장 클래스 한 곳만 보면 드러나므로 실수로 쓰기 어렵다.
- 공장마다 새 메서드를 만들어야 한다는 뜻이다. 양식이 다섯 개면 공장 다섯 곳과 부분 클래스 다섯 개를 새로 만든다. 부분 종류 추가에는 닫혀 있지 않다(12.3).
- `PlainHeading`, `PlainTable`, `PlainFooter`, `PlainFactory`를 새로 만들고, 기존 코드는 `FACTORIES`에 한 줄을 더한다. `FACTORIES`도 등록 데코레이터로 채우면 기존 코드 수정이 없다.

### 실습 3

- `rows`를 `list[Row]`로 선언하고 빌더가 리스트를 넘기면 `test_builder_makes_same_report_as_keywords`가 실패한다. 테스트는 튜플로 만든 `Report`와 비교하는데 `[...] != (...)`이기 때문이다. 불변 객체의 필드는 튜플로 둔다는 점을 짚는다.
- 설정 메서드에서 `return self`를 빠뜨리면 `AttributeError: 'NoneType' object has no attribute 'sorted_by'`가 나고, mypy는 `Missing return statement`로 그 메서드를 짚는다.
- `report_from_lines`의 오류 메시지는 쉼표가 없는 줄이면 `not enough values to unpack (expected 2, got 1)`처럼 Python의 영어 메시지를 그대로 담는다. 더 친절하게 바꾸는 것은 선택 과제로 둔다.

확인 질문 답:

- 순서를 바꿔 쓰는 결함은 생길 수 없다. 값을 잘못 쓰는 결함(`descending=False`)은 여전히 생길 수 있지만, 이름이 보이므로 코드 리뷰에서 눈에 띈다. 이것까지 막으려면 테스트가 필요하다.
- 규칙이 바뀌면 두 곳을 고쳐야 하고, 한 곳만 고치면 두 검사가 서로 다른 답을 낸다. `Report`를 빌더 없이 만드는 경로도 있으므로 검사는 `Report`에 있어야 한다.
- 표본 보고서는 재료가 처음부터 모두 있으므로 키워드 인자로 충분하다. 빌더로 바꾸면 코드만 길어진다.

### 실습 4

- `instance()`를 남겨 두고 `issue`에만 인자를 더하는 절충안을 내는 학생이 있다. 기존 호출부를 한꺼번에 바꾸기 어려운 실제 코드에서는 쓸 만한 이행 단계지만, 이 실습의 목표는 전역 접근점을 없애는 것이다.

확인 질문 답:

- 테스트에는 결함이 없다. "번호는 1부터"라는 가정은 테스트마다 새 번호기를 쓴다면 맞다. 결함은 숨은 전역 상태를 만든 설계에 있다.
- 테스트가 클래스 안쪽의 이름(`_instance`)을 알아야 하는 의미 결합이다. 픽스처를 빠뜨린 테스트 파일이 하나라도 생기면 간섭이 다시 생기고, 학과별 번호 요구는 여전히 들어줄 수 없다.
- 같은 점은 프로그램에 하나뿐이고 모든 테스트가 공유한다는 것이다. 다른 점은 등록부가 import될 때 한 번 채워지고 그 뒤로 바뀌지 않는다는 것이다. 그래서 결과가 실행 순서에 따라 달라지지 않는다. 테스트가 등록을 더하면 그때부터 바뀌는 상태가 되므로 `monkeypatch.setitem`으로 되돌린다. 그냥 넣으면 `txt`가 남아, 예를 들어 "가능한 형식"을 정확히 비교하는 테스트가 그 테스트보다 뒤에 실행될 때만 실패한다.
- 캐시된 함수가 인자 말고 다른 것(파일, 시계, 전역 변수)에 따라 결과가 달라지거나, 변경 가능한 객체를 돌려주고 받는 쪽이 그것을 고치는 경우다. 9주차 실습의 함수는 인자만으로 결과가 정해지므로 문제가 없었다. 필요하면 테스트에서 `cache_clear()`를 부른다.

## 시간이 모자랄 때

실습 2의 6번과 실습 4의 임시방편 픽스처는 강사가 시연으로 대신할 수 있다. 실습 3의 4단계(빌더)는 9개 테스트가 통과한 상태로 제출해도 기본 점수를 주고, 빌더는 다음 주 시작 전까지 마치게 한다.
