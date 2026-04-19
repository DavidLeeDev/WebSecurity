import requests

BASE = "http://127.0.0.1:5000"
payload = {
    "username": "' OR '1'='1' -- ",
    "password": "anything"
}

r = requests.post(f"{BASE}/login/safe", data=payload)
print("[안전한 로그인 - 같은 입력값]")
print("상태 코드:", r.status_code)
print("응답 길이:", len(r.text))
print("브라우저에서 /query-log 를 열어 파라미터 바인딩 결과를 확인하세요.")
