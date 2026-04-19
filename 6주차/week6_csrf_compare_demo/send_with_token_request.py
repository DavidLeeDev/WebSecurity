"""로컬 Flask 실습 서버에 정상적인 '토큰 있는 요청'을 보내는 예제.

실행 전:
    pip install requests
    python app.py

실행:
    python send_with_token_request.py
"""

from __future__ import annotations

import re

import requests

BASE_URL = "http://127.0.0.1:5000"

with requests.Session() as s:
    # 1) 로그인하여 세션 쿠키 받기
    login_response = s.post(f"{BASE_URL}/login", data={"username": "student"}, allow_redirects=True)
    print("[1] 로그인 상태 코드:", login_response.status_code)

    # 2) 보호된 폼을 받아 hidden csrf_token 값 추출
    form_response = s.get(f"{BASE_URL}/change-email/safe")
    print("[2] 보호된 폼 조회 상태 코드:", form_response.status_code)

    match = re.search(r'name="csrf_token" value="([^"]+)"', form_response.text)
    if not match:
        raise RuntimeError("csrf_token 값을 찾지 못했습니다.")
    csrf_token = match.group(1)
    print("[3] 추출한 csrf_token:", csrf_token)

    # 3) 토큰을 포함한 정상 요청 보내기
    change_response = s.post(
        f"{BASE_URL}/change-email/safe",
        data={"new_email": "normal-with-token@example.com", "csrf_token": csrf_token},
    )
    print("[4] 이메일 변경 상태 코드:", change_response.status_code)
    print("[5] 결과 일부:", change_response.text[:120].replace("\n", " "))
