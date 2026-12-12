# 변경 기록

자료 전체에 하나의 버전을 쓴다. 현재 버전은 `VERSION` 파일에 있고, 각 문서의 머리말(`version`)과 코드 파일의 첫 주석에도 같은 값을 적는다.

- 첫째 자리: 과목 구성이 바뀔 때(주차 순서, 주제 변경)
- 둘째 자리: 주차 자료의 구조나 내용이 바뀔 때
- 셋째 자리: 오탈자, 명령 수정 같은 작은 고침

## 0.3.0 (2026-12-11) - 작성 중

- 1~4주차를 Session 1(이론)·Session 2(실습) 구조로 새로 작성
  - 1주: 품질 특성과 세 기준(가독성, 정확성, 변경 용이성), 수업용 환경 만들기. 같은 일을 하는 두 코드(`grades_a.py`, `grades_b.py`)를 읽는 시간, 경계 입력, 변경 크기(`git show --stat`)로 비교
  - 2주: 이름, 함수, 주석, 타입 힌트, 모듈 분해. 도서관 연체 보고서(`library_report.py`)를 출력 비교 테스트를 지키며 네 모듈로 고쳐 쓰고, 타입 힌트로 숨은 정렬 결함을 찾음
  - 3주: 반환값과 예외, 예외 설계, 바리케이드, assert와 계약, with와 오류 메시지. 수강 신청 처리기(`enroll.py`)의 테스트 7개를 실습마다 하나씩 통과시킴
  - 4주: 테스트 구조, 동치 분할과 경계값, 픽스처·매개변수화·커버리지, TDD. 배송비(`shipping.py`)의 경계 결함 찾기와 반납 예정일(`due_date.py`) TDD 일곱 단계
- 10~11주차를 Session 1(이론)·Session 2(실습) 구조로 새로 작성
  - 10주: 추상 데이터 타입, 캡슐화와 불변식, 상속의 한계, 합성, 다형성과 Protocol. 상속으로 짠 예전 주차 요금 코드(`legacy_parking.py`)는 비교 기준으로 두고, 새 설계(`parking.py`)를 실습마다 테스트 파일 하나씩 통과시키며 만듦
  - 11주: 결합도와 응집도, SRP, OCP, LSP(계약 테스트), ISP, DIP, 의존성 주입과 테스트 대역. 모든 일을 하는 예전 주문 처리 클래스(`legacy_orders.py`)의 테스트가 두 번째 실행에서 실패하는 것을 확인하고, 금액 계산·쿠폰·저장·메일·시계를 나눔
- 팀 프로젝트 안내 추가: `PROJECT.md`(주제 조건, 필수 요건, 주차별 점검, 평가)
- 수업용 ruff 규칙 고정: `ruff.toml` 추가. ruff 버전마다 기본 규칙이 달라 학생마다 검사 결과가 달라지는 것을 막는다
- `.gitignore`에 가상 환경과 도구 캐시 추가(기존 `.build/` 줄은 유지)
- 6, 7, 9주차를 Session 1(이론)·Session 2(실습) 구조로 새로 작성
  - 6주: 로깅, 최소 재현, `git bisect`, 회귀 테스트. 실습용 Git 이력 묶음(`stock_history.bundle`)과 생성 스크립트 포함
  - 7주: 측정 원칙, `timeit`, cProfile. 실습 코드 `logstat.py`
  - 9주: line_profiler, py-spy, tracemalloc, 최적화 기법 다섯 가지. 실습 코드 `logstat2.py`
- 수업용 도구 목록 `requirements.txt` 추가. 모든 실습은 1주차에 만드는 가상 환경 하나에서 진행한다(uv로 만든 환경에는 pip가 없으므로 실습 문서의 `pip install` 안내를 없앰)
- 5주차: 실습 준비 단계의 설치 명령을 위 방식에 맞춤
- 교재 안내: 주차별 장 범위를 실제 강의 노트에 맞게 고침
- 모든 실습을 Python 3.12와 3.13에서 실행해 문서의 결과와 대조함

대체되는 이전 파일(삭제하지 않고 남겨 둠):

- `labs/week01/average.py`, `test_average.py`, `README.md`
- `labs/week02/app.py`, `pricing.py`, `starter.py`, `test_pricing.py`, `README.md`
- `labs/week03/orders.py`, `orders.csv`, `starter.py`, `test_orders.py`, `README.md`
- `labs/week04/cart.py`, `test_cart.py`, `README.md`
- `labs/week06/parser.py`, `test_parser.py`
- `labs/week10/model.py`, `test_model.py`
- `examples/week11_15/week11.py`(11주 부분)
- `labs/week07/benchmark.py`, `test_benchmark.py`
- `labs/week09/optimize.py`, `optimize_line.py`, `test_optimize.py`
- `labs/README_05_10.md`의 6~9주 부분
- `weeks/week01.md`~`week07.md`, `week09.md`~`week11.md` (주차 폴더의 두 세션 문서로 대체)

## 0.2.0 (2026-11-21) - 검토용 초안, 5주차만 적용

- 주차 자료를 Session 1(이론 2시간)과 Session 2(실습 2시간)로 분리: `weeks/week05/session1_theory.md`, `session2_lab.md`
- 교재 선정과 주차별 범위 추가: `TEXTBOOKS.md`
- 이론을 교재 범위에 맞춰 구간별 강의 노트로 다시 작성(핵심 질문, 설명, 예, 흔한 오해, 확인 질문)
- 실습을 이론 구간과 1:1로 대응시키고 각 실습을 "이론 연결, 예제 설명, 코드 설명, 따라 하기, 확인" 순서로 구성
- 5주차 실습 코드를 새로 작성: `labs/week05/starter/`(학생 배포용), `labs/week05/solution/`(강사용)
- 모든 생성물에 버전 표기

대체되는 이전 파일(삭제하지 않고 남겨 둠): `labs/week05/checkout.py`, `solution.py`, `test_checkout.py`, `labs/README_05_10.md`의 5주차 부분.

## 0.1.0 (2026-11-19)

- 16주 강의계획서(`README.md`)와 주차별 계획(`weeks/weekNN.md`)
- 이후 별도 작업으로 슬라이드, `labs/`, `examples/`가 추가됨(버전 표기 없음)
