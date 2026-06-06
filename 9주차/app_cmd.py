# app_cmd.py
import os, subprocess, re
from flask import Flask, request, render_template_string

app = Flask(__name__)

HTML = """
<h2>1. 명령 주입 (Command Injection) 테스트</h2>
<form action="/vuln" method="POST">
    <input type="text" name="ip" placeholder="취약한 폼: 8.8.8.8; ls -al" style="width:300px;">
    <button type="submit">Ping (취약)</button>
</form>
<form action="/secure" method="POST" style="margin-top:10px;">
    <input type="text" name="ip" placeholder="안전한 폼: 8.8.8.8" style="width:300px;">
    <button type="submit">Ping (안전)</button>
</form>
{% if result %}<hr><h3>결과:</h3><pre>{{ result }}</pre>{% endif %}
<br><a href="/">돌아가기</a>
"""

@app.route('/')
def index(): return render_template_string(HTML)

@app.route('/vuln', methods=['POST'])
def vuln():
    ip = request.form.get('ip')
    # 취약점: 입력값을 그대로 쉘 명령어에 결합
    cmd = f"ping -c 2 {ip}" if os.name != 'nt' else f"ping -n 2 {ip}"
    result = os.popen(cmd).read()
    return render_template_string(HTML, result=f"실행된 명령어: {cmd}\n\n{result}")

@app.route('/secure', methods=['POST'])
def secure():
    ip = request.form.get('ip')
    # 방어 1: 정규표현식으로 IP 형식 검증
    if not re.match(r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$", ip):
        return render_template_string(HTML, result="[차단] 유효한 IP 주소가 아닙니다.")
    
    # 방어 2: 쉘(shell) 문자열 결합 대신 배열(List) 형태로 인자 전달
    cmd_list = ["ping", "-c", "2", ip] if os.name != 'nt' else ["ping", "-n", "2", ip]
    try:
        res = subprocess.run(cmd_list, capture_output=True, text=True)
        result = res.stdout + res.stderr
    except Exception as e:
        result = "실행 오류"
    return render_template_string(HTML, result=result)

if __name__ == '__main__':
    app.run(port=5001, debug=True)