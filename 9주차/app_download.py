# app_download.py
import os
from flask import Flask, request, render_template_string, send_file, send_from_directory

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__name__))
DOWNLOAD_DIR = os.path.join(BASE_DIR, 'downloads')
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# 다운로드용 샘플 파일 생성
with open(os.path.join(DOWNLOAD_DIR, 'hello.txt'), 'w') as f:
    f.write("이것은 정상적인 파일입니다.")

# 해커가 노리는 가짜 시스템 중요 파일 생성 (다운로드 폴더 바깥에 위치)
SECRET_FILE = os.path.join(BASE_DIR, 'secret_passwords.txt')
with open(SECRET_FILE, 'w') as f:
    f.write("admin_id: admin\nadmin_pw: SuperSecret1234!")

HTML = """
<h2>3. 파일 다운로드 (Path Traversal) 테스트</h2>
<p>기본 제공 파일: hello.txt</p>
<form action="/vuln" method="GET">
    <input type="text" name="file" value="hello.txt">
    <button type="submit">다운로드 (취약)</button>
</form>
<form action="/secure" method="GET" style="margin-top:10px;">
    <input type="text" name="file" value="hello.txt">
    <button type="submit">다운로드 (안전)</button>
</form>
<br><a href="/">돌아가기</a>
"""

@app.route('/')
def index(): return render_template_string(HTML)

@app.route('/vuln', methods=['GET'])
def vuln():
    filename = request.args.get('file')
    # 취약점: ../ 와 같은 경로 탐색 문자를 그대로 파일 경로에 결합 허용
    file_path = os.path.join(DOWNLOAD_DIR, filename)
    try:
        return send_file(file_path, as_attachment=True)
    except:
        return "파일을 찾을 수 없습니다."

@app.route('/secure', methods=['GET'])
def secure():
    filename = request.args.get('file')
    # 방어: send_from_directory는 지정된 DOWNLOAD_DIR 외부 접근을 원천 차단
    try:
        return send_from_directory(os.path.abspath(DOWNLOAD_DIR), filename, as_attachment=True)
    except:
        return "[차단] 올바르지 않은 접근이거나 파일을 찾을 수 없습니다."

if __name__ == '__main__':
    app.run(port=5003, debug=True)