# 6주차 CSRF 요청 비교 실습 자료

이 자료는 **로컬에서만** 사용하는 교육용 예제입니다. 같은 기능에 대해

- `토큰 있는 정상 요청`
- `토큰 없는 요청`
- `토큰 없는 요청이 보호된 엔드포인트에서 차단되는 경우`

를 비교할 수 있도록 구성했습니다.

## 구성 파일

- `app.py` : Flask 실습 서버
- `send_with_token_request.py` : 토큰 있는 정상 요청 예제
- `send_without_token_request.py` : 토큰 없는 요청 예제 (취약한 엔드포인트)
- `send_without_token_to_safe.py` : 토큰 없는 요청 차단 예제 (보호된 엔드포인트)

## 실행 방법

```bash
pip install flask requests
python app.py
```

다른 터미널에서 아래 스크립트 중 하나를 실행합니다.

```bash
python send_with_token_request.py
python send_without_token_request.py
python send_without_token_to_safe.py
```

또는 브라우저에서 다음 주소를 순서대로 열어도 됩니다.

1. `http://127.0.0.1:5000/login` 로그인
2. `http://127.0.0.1:5000/change-email/unsafe` 토큰 없는 일반 폼
3. `http://127.0.0.1:5000/change-email/safe` 토큰 있는 일반 폼
4. `http://127.0.0.1:5000/attacker-demo/unsafe` 토큰 없는 자동 전송
5. `http://127.0.0.1:5000/attacker-demo/safe` 토큰 없는 자동 전송이 차단되는 예시
6. `http://127.0.0.1:5000/request-log` 요청 비교 로그

## 활동사진으로 캡처하기 좋은 장면

- `safe_form.html` 에서 hidden `csrf_token` 이 보이는 화면
- `attacker-demo/unsafe` 실행 직후 Network 탭에서 `new_email` 만 전송된 화면
- `request-log` 표에서 `token_present=False` / `token_check=검사 안 함` 과 `token_check=실패` 를 비교한 화면
