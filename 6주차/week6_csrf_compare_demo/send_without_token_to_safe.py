"""로컬 Flask 실습 서버의 '보호된 엔드포인트'에 토큰 없이 보내면 차단되는 예제.

실행 전:
    pip install requests
    python app.py

실행:
    python send_without_token_to_safe.py
"""

from __future__ import annotations

import requests

BASE_URL = "http://127.0.0.1:5000"

with requests.Session() as s:
    login_response = s.post(f"{BASE_URL}/login", data={"username": "student"}, allow_redirects=True)
    print("[1] 로그인 상태 코드:", login_response.status_code)

    blocked_response = s.post(
        f"{BASE_URL}/change-email/safe",
        data={"new_email": "should-be-blocked@example.com"},
    )
    print("[2] 토큰 없는 요청 상태 코드:", blocked_response.status_code)
    print("[3] 결과 일부:", blocked_response.text[:120].replace("\n", " "))
