# 3주차 실습: 실패를 드러내는 CSV 처리기

## 계약

UTF-8 CSV에 `name,quantity,unit_price` 열이 필요하다. 수량은 1 이상의 정수, 단가는 0 이상의 원 단위 정수다. 헤더만 있는 파일의 합계는 0이다. 빈 파일, 열 누락, 빈 이름, 잘못된 숫자와 범위 위반은 `InvalidOrderError`를 발생시킨다. 파일이 없을 때는 `FileNotFoundError`를 호출자에게 전파한다. 잘못된 행을 건너뛰어 부분 합계를 정상 결과처럼 반환하지 않는다.

| 입력 | 기대 결과 |
| --- | --- |
| pen 2개 × 500원, notebook 1개 × 1500원 | 2500원 |
| 정상 헤더만 있는 파일 | 0원 |
| 빈 파일 또는 필수 열 누락 | `InvalidOrderError` |
| 두 번째 줄의 수량 `abc` | 원인 `ValueError`를 연결한 `InvalidOrderError` |
| 존재하지 않는 경로 | `FileNotFoundError` |

## 30분 따라 하기

1. `starter.py`를 읽고 `except Exception: pass`가 수량 오류를 숨기는 방법을 설명한다.
2. `python -m unittest -v`로 `orders.py`의 정상·오류 경로를 실행한다.
3. 예외의 `__cause__`와 메시지의 행 번호가 어떤 진단 정보를 제공하는지 확인한다.

## 70분 개인 과제

1. `starter.py`를 복사해 직접 개선한다. 헤더를 확인하고 각 행에서 형식 검증 후 범위를 검증한다.
2. 파일은 `with open(..., newline="", encoding="utf-8")`로 열어 예외 발생 시에도 닫는다.
3. 각 실패에 대해 위 표와 같이 입력, 예상 예외, 오류 메시지를 기록한다. 숫자 변환 오류의 원인은 `raise ... from exc`로 보존한다.
4. 불필요한 광범위 예외 포착을 제거하고, 잘못된 입력에 `assert`를 사용하지 않는다.

## 풀이와 검토 (20분)

`orders.py`와 `test_orders.py`가 예시 풀이다. 변환 오류는 도메인 예외로 감싸되 원인을 남긴다. 파일이 없을 때 재입력받을지 종료할지는 이 함수를 호출하는 계층이 결정한다. `DictReader.line_num`은 읽은 물리적 줄 수이므로 여러 줄이 포함된 CSV 레코드에서는 레코드 시작 줄과 다를 수 있다.
