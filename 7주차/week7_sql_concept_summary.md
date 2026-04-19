# 7주차 핵심 개념 정리 - SQL Injection

## 1. SQL Injection이란?
사용자 입력값이 적절하게 검증·분리되지 않은 상태로 SQL 문장에 포함될 때,  
의도하지 않은 SQL 구문이 실행되는 취약점을 말한다.

## 2. 왜 발생하는가?
가장 대표적인 원인은 **문자열 결합으로 SQL 문장을 만드는 방식**이다.

예시:
```python
query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
```

이 경우 입력값이 SQL 문장의 일부로 해석될 수 있다.

## 3. 어떤 문제가 생길 수 있는가?
- 인증 우회
- 비정상적인 데이터 조회
- 데이터 변경 또는 삭제
- 애플리케이션 오류 유발

## 4. 방어 방법
가장 기본적인 방어 방법은 **파라미터 바인딩(Prepared Statement)** 이다.

예시:
```python
query = "SELECT * FROM users WHERE username = ? AND password = ?"
cursor.execute(query, (username, password))
```

이 방식은 입력값을 SQL 문장과 분리해서 처리한다.

## 5. 이번 실습의 핵심 비교
- 취약한 로그인: 문자열 결합
- 안전한 로그인: 파라미터 바인딩
- 같은 입력값을 넣어도 처리 결과가 다름

## 6. 보고서에 적기 좋은 문장
사용자 입력을 SQL 문장에 직접 결합하면 입력값이 데이터가 아니라 명령의 일부처럼 해석될 수 있다.  
반면 파라미터 바인딩을 사용하면 입력값과 SQL 구조가 분리되어 SQL Injection 위험을 줄일 수 있다.
