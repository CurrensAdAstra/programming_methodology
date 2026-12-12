---
title: 2주차 실습 예시 풀이 (강사용)
version: 0.3.0
updated: 2026-12-12
status: 검토용 초안
---

# 2주차 실습 예시 풀이 (강사용)

학생에게는 `starter` 폴더만 배포한다. 이 폴더는 실습 4까지 마친 상태다.

| 파일 | 맡는 일 |
|---|---|
| `library_report.py` | 실행 진입점. 인자 읽기, 자료 읽기, 출력 |
| `records.py` | `Member`, `Loan` 클래스와 CSV 읽기 |
| `rules.py` | 대출 기간·연체료 상수와 `overdue_days`, `fine_for` |
| `report.py` | `fines_by_member`, `overdue_list`, `longest_overdue`, `format_report` |
| `test_report.py` | 출력 비교 테스트와 실습 3의 정렬 테스트 |

```sh
cd labs/week02/solution
python -m pytest -q                                          # 2 passed
mypy library_report.py records.py rules.py report.py         # Success
ruff check --extend-select PLW0602,PLW0603,PLR2004 .         # All checks passed
```

프로그램 코드 네 파일은 `mypy --strict`도 통과한다. 연체 목록의 원소는 실습 문서의 `tuple[str, str, int]` 대신 `OverdueItem` dataclass를 썼다. 둘 다 정답이다.

## 단계별 기대 결과

| 시점 | 테스트 | ruff (추가 규칙 포함) | mypy |
|---|---|---|---|
| 준비 | 1 passed | 4건(PLW0602 ×2, PLW0603 ×1, PLR2004 ×1) | 2건(전역 `data`, `mem`의 타입) |
| 실습 1 뒤 | 1 passed | 3건(전역 변수만 남음) | 2건 |
| 실습 2 뒤 | 1 passed | 0건 | Success (힌트가 없어 함수 안을 보지 않음) |
| 실습 3, 힌트만 단 직후 | 1 passed | 0건 | 1건 |
| 실습 3, 테스트 추가 직후 | 1 failed, 1 passed | | |
| 실습 3 끝 | 2 passed | 0건 | Success |
| 실습 4 끝 | 2 passed | 0건 | Success |

실습 3에서 mypy가 내는 오류는 학생이 빈 목록에 힌트를 달았는지에 따라 둘 중 하나다.

```
error: Incompatible return value type (got "list[tuple[str, str, str]]", expected "list[tuple[str, str, int]]")  [return-value]
error: Argument 1 to "append" of "list" has incompatible type "tuple[str, str, str]"; expected "tuple[str, str, int]"  [arg-type]
```

## 숨은 결함

시작 코드는 연체 목록에 `str(b) + "일"`을 넣고 그 문자열로 정렬한다. 문자열은 앞 글자부터 비교하므로 `"9일"`이 `"35일"`보다 크다. 주어진 `loans.csv`는 연체 일수가 모두 두 자리(11~35일)라서 출력이 우연히 맞다. 한 자리 연체가 끼면 순위가 틀린다. 계산과 출력 형식을 섞은 데서 생긴 결함이라는 점(2.2)과, 타입 힌트를 정직하게 적자 도구가 찾아냈다는 점(2.4)을 연결해 설명한다.

## 확인 질문의 요점

- **실습 1**: `d`를 찾아 바꾸기 하면 `date`, `fromisoformat`, `days` 등 `d`가 들어간 단어가 함께 바뀐다. `calc`의 정확한 이름은 "연체 일수 또는 연체료"인데, 이름이 어색하다는 것 자체가 두 가지 일을 한다는 신호다. 이름만으로 풀리지 않는 줄은 `mem[r[0]][1]` 같은 위치 접근이다(실습 4에서 풀림).
- **실습 2**: 실습 2 전에는 `overdue_days`를 쓰려면 전역 `mem`과 `TODAY`를 먼저 채워야 했다.
- **실습 3**: 내림차순 문자열 정렬에서 `"9일"`이 먼저다(`"9" > "1"`).
- **실습 4**: 순환 가져오기를 넣으면 `ImportError: cannot import name 'format_report' from partially initialized module 'report' (most likely due to a circular import)`가 난다. 학기 중 대출 기간 규칙은 `rules.py`만 고치면 되지만, 학기 기간 정보를 어디서 받을지(상수인가, 설정 파일인가)는 설계 결정으로 남는다. 줄 수는 94줄에서 약 150줄(테스트 제외)로 늘지만, 1주차 방식으로 질문 답하기 시간을 재면 줄어든다.

## 진행 시 유의점

- 실습 2가 가장 오래 걸린다. 단계마다 테스트를 돌리지 않고 한꺼번에 고친 학생은 실패 원인을 찾느라 시간을 쓴다. "네 단계마다 테스트"를 강하게 안내한다.
- 실습 2에서 연체 일수의 "일"을 미리 고쳐 버린 학생은 실습 3에서 mypy 오류를 보지 못한다. 그 학생에게는 실습 3의 테스트만 확인하게 하고, 왜 그렇게 고쳤는지 설명하게 한다.
- `ruff`의 기본 규칙은 강의 자료 폴더의 `ruff.toml`이 정한다. 학생이 다른 폴더에 복사해서 작업하면 규칙이 달라질 수 있다.
