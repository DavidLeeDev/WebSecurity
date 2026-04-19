import requests

BASE = "http://127.0.0.1:5000"
data = {"username": "alice", "password": "alice123"}

r = requests.post(f"{BASE}/login/vulnerable", data=data)
print("[취약한 로그인 - 정상 계정]")
print("상태 코드:", r.status_code)
print("응답 길이:", len(r.text))

r = requests.post(f"{BASE}/login/safe", data=data)
print("\n[안전한 로그인 - 정상 계정]")
print("상태 코드:", r.status_code)
print("응답 길이:", len(r.text))
print("\n브라우저에서 /query-log 를 열어 로그를 확인하세요.")
