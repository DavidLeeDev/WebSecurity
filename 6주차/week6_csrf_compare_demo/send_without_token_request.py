"""로컬 Flask 실습 서버의 '취약한 엔드포인트'에 토큰 없는 요청을 보내는 예제.

실행 전:
    pip install requests
    python app.py

실행:
    python send_without_token_request.py
"""

from __future__ import annotations

import requests

BASE_URL = "http://127.0.0.1:5000"

with requests.Session() as s:
    # 1) 로그인하여 세션 쿠키 받기
    login_response = s.post(f"{BASE_URL}/login", data={"username": "student"}, allow_redirects=True)
    print("[1] 로그인 상태 코드:", login_response.status_code)

    # 2) csrf_token 없이 바로 상태 변경 요청 보내기
    change_response = s.post(
        f"{BASE_URL}/change-email/unsafe",
        data={"new_email": "changed-without-token@example.com"},
    )
    print("[2] 토큰 없는 요청 상태 코드:", change_response.status_code)
    print("[3] 결과 일부:", change_response.text[:120].replace("\n", " "))
