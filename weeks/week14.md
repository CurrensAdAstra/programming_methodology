# 14주차. 디자인 패턴 3: 행위 패턴

**3부. 설계와 디자인 패턴** · 이론 2시간 + 실습 2시간

## 학습 목표

- 조건문으로 분기하는 알고리즘을 Strategy와 State로 대체할 수 있다
- Observer로 객체 간 통지를 느슨하게 연결할 수 있다
- 요청을 Command 객체로 다룰 수 있다

## 이론 1교시: Strategy, Template Method, State

- Strategy: 알고리즘 교체
- Python에서의 간소화: 일급 함수
- Template Method: 골격은 고정, 단계는 교체
- State: 상태에 따른 행위 변화

## 이론 2교시: Observer, Command

- Observer: 발행과 구독
- 통지 순서와 메모리 누수 주의점
- Command: 요청의 객체화, 실행 취소
- 행위 패턴 간 비교와 선택 기준

## 실습 (2시간): 조건문 덩어리 걷어내기

따라 하기 30분, 개인 과제 70분, 풀이와 정리 20분으로 진행한다.

1. 긴 `if/elif` 분기를 Strategy로 대체
2. 상태 플래그를 State 패턴으로 대체
3. Observer로 이벤트 알림 구현
4. Command로 실행 취소 구현, 팀 프로젝트 점검(20분)

## 제출물

- 패턴 적용 전후 코드와 테스트

## 사용 도구

- abc
- typing.Callable

---

[← 13주차](week13.md) · [강의계획서](../README.md) · [15주차 →](week15.md)
