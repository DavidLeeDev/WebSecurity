# 7주차 실습 자료 - SQL Injection 비교 실습

이 폴더는 **로컬 학습용** 예제입니다.  
취약한 로그인과 안전한 로그인을 비교하면서 SQL Injection의 동작 원리와 방어 방법을 관찰할 수 있습니다.

## 1. 준비
```bash
pip install flask requests
```

## 2. 서버 실행
```bash
python app.py
```

브라우저에서 아래 주소로 접속합니다.

- 홈: `http://127.0.0.1:5000/`
- 취약한 로그인: `http://127.0.0.1:5000/login/vulnerable`
- 안전한 로그인: `http://127.0.0.1:5000/login/safe`
- 쿼리 로그: `http://127.0.0.1:5000/query-log`

## 3. 자동 요청 스크립트 실행
서버를 켠 뒤, 다른 터미널에서 아래를 실행합니다.

```bash
python send_normal_login.py
python send_sqli_to_vulnerable.py
python send_sqli_to_safe.py
```

## 4. 기대 결과

### 정상 로그인
- 취약한 로그인 또는 안전한 로그인 모두 `alice / alice123`으로 로그인 성공

### 로컬 학습용 SQL Injection 입력
```text
username: ' OR '1'='1' -- 
password: anything
```

- 취약한 로그인: 로그인 성공 또는 여러 행 조회
- 안전한 로그인: 로그인 실패

## 5. 쿼리 로그에서 확인할 점
`/query-log` 페이지에서 아래를 비교합니다.

- 취약한 로그인은 입력 문자열이 SQL 문장 안에 직접 들어감
- 안전한 로그인은 `?` 플레이스홀더와 파라미터로 분리됨
- 같은 입력값이라도 결과가 달라짐

## 6. 보고서용 활동사진 추천
- 취약한 로그인 페이지에서 폼이 보이는 화면
- 안전한 로그인 페이지에서 폼이 보이는 화면
- 쿼리 로그 페이지에서 취약한 SQL과 안전한 SQL이 비교되는 화면
- 개발자 도구 Network 탭에서 POST 요청이 보이는 화면

자세한 캡처 순서는 `week7_capture_guide.md`를 참고하세요.
