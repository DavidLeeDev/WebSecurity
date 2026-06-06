import os
import requests
import socket
import ipaddress
from urllib.parse import urlparse
from flask import Flask, request, render_template_string

app = Flask(__name__)

# --- HTML 템플릿 (UI) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>10주차 웹 보안 실습: SSRF</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f8f9fa; }
        .container { max-width: 800px; margin: auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        h1, h2 { color: #2c3e50; }
        .section { margin-bottom: 40px; padding-bottom: 20px; border-bottom: 1px solid #eee; }
        .vuln { border-left: 5px solid #e74c3c; background: #fadbd8; padding: 15px; margin-bottom:10px; }
        .secure { border-left: 5px solid #2ecc71; background: #d5f5e3; padding: 15px; margin-bottom:10px; }
        .target { border-left: 5px solid #f39c12; background: #fcf3cf; padding: 15px; margin-bottom:10px; }
        input[type="text"] { width: 70%; padding: 8px; margin-right: 10px; border: 1px solid #ccc; }
        button { padding: 8px 15px; background: #34495e; color: white; border: none; cursor: pointer; border-radius: 4px;}
        button:hover { background: #2c3e50; }
        pre { background: #2c3e50; color: #ecf0f1; padding: 15px; border-radius: 4px; overflow-x: auto; white-space: pre-wrap; word-wrap: break-word; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🕵️ 10주차: SSRF (서버 측 요청 위조) 및 내부망 침투 실습</h1>
        <p>웹 서버가 사용자가 입력한 URL을 대신 방문하여 결과를 가져옵니다.</p>

        <div class="target">
            <h3>🎯 [레드팀 타겟] 내부망 관리자 API</h3>
            <p>이 URL은 오직 서버 내부(127.0.0.1)에서만 접근 가능하도록 설계된 가상의 중요 페이지입니다.<br>
            <strong>타겟 주소:</strong> <code>http://127.0.0.1:5000/internal/admin-secret</code></p>
        </div>
        
        <div class="section">
            <div class="vuln">
                <h3>🔴 취약한 URL Fetcher (SSRF 발생)</h3>
                <p>입력된 URL에 대한 검증 없이 <code>requests.get()</code>을 수행합니다.</p>
                <form action="/ssrf/vuln" method="POST">
                    <input type="text" name="url" placeholder="예: https://example.com" required>
                    <button type="submit">가져오기 (취약)</button>
                </form>
            </div>
            
            <div class="secure">
                <h3>🟢 안전한 URL Fetcher (SSRF 방어)</h3>
                <p>입력된 URL의 IP를 분석하여 사설 IP 및 루프백(localhost) 대역을 차단합니다.</p>
                <form action="/ssrf/secure" method="POST">
                    <input type="text" name="url" placeholder="예: https://example.com" required>
                    <button type="submit">가져오기 (안전)</button>
                </form>
            </div>

            {% if result_html %}
                <h4>서버 응답 결과:</h4>
                <pre>{{ result_html }}</pre>
            {% endif %}
        </div>
        <a href="/">[초기화 및 메인으로 돌아가기]</a>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

# --- [레드팀 타겟] 내부망 전용 관리자 페이지 ---
# 실제 환경에서는 방화벽으로 보호되어 외부 접근이 불가능한 내부 API를 묘사합니다.
@app.route('/internal/admin-secret')
def internal_secret():
    # 간단한 보안 검사: 요청이 localhost에서 온 것인지 확인 (SSRF를 통해서만 우회 가능)
    if request.remote_addr != '127.0.0.1':
         return "Access Denied. Internal Network Only."
    return """
    [CRITICAL] 내부망 접근 성공!
    ======================================
    시스템 최고 관리자 계정 정보:
    ID: superadmin
    PW: RedTeam!@#2026_Secured
    AWS_ACCESS_KEY: AKIAIOSFODNN7EXAMPLE
    ======================================
    """

# --- 1. SSRF 취약한 로직 ---
@app.route('/ssrf/vuln', methods=['POST'])
def ssrf_vuln():
    target_url = request.form.get('url')
    try:
        # 취약점: 사용자가 입력한 URL을 맹목적으로 신뢰하고 서버가 요청을 보냄
        # 공격자가 localhost를 입력하면 서버가 스스로에게 요청을 보내게 됨
        response = requests.get(target_url, timeout=3)
        result = response.text[:1000] # 너무 길면 잘라서 보여줌
    except Exception as e:
        result = f"Error fetching URL: {str(e)}"
    
    return render_template_string(HTML_TEMPLATE, result_html=f"[요청 URL: {target_url}]\n\n{result}")

# --- 2. SSRF 방어 로직 ---
@app.route('/ssrf/secure', methods=['POST'])
def ssrf_secure():
    target_url = request.form.get('url')
    
    try:
        # 1차 방어: URL 프로토콜(Scheme) 검증 - file:// 등 로컬 파일 접근 시도 차단
        parsed_url = urlparse(target_url)
        if parsed_url.scheme not in ['http', 'https']:
            return render_template_string(HTML_TEMPLATE, result_html="[차단됨] 허용되지 않는 프로토콜입니다. (http/https만 가능)")
        
        # 2차 방어: 도메인을 IP로 변환 후, 해당 IP가 내부망(사설/루프백) 대역인지 철저히 검증
        try:
            ip_address = socket.gethostbyname(parsed_url.hostname)
            ip_obj = ipaddress.ip_address(ip_address)
        except Exception:
            return render_template_string(HTML_TEMPLATE, result_html="[에러] 도메인의 IP를 찾을 수 없습니다.")

        # 루프백(127.x.x.x) 및 사설 IP(192.168.x.x, 10.x.x.x 등) 차단 로직
        if ip_obj.is_loopback or ip_obj.is_private:
            return render_template_string(HTML_TEMPLATE, result_html=f"[차단됨] 내부망 IP({ip_address})로의 접근은 금지되어 있습니다.")
        
        # 모든 검증을 통과한 경우에만 요청 수행
        response = requests.get(target_url, timeout=3)
        result = response.text[:1000]
        
    except Exception as e:
        result = f"요청 중 에러 발생: {str(e)}"
        
    return render_template_string(HTML_TEMPLATE, result_html=f"[요청 URL: {target_url}]\n\n{result}")

if __name__ == '__main__':
    # 외부 접속 허용 설정 없이 기본(127.0.0.1)으로 실행
    app.run(port=5000, debug=True)