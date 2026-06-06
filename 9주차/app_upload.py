# app_upload.py
import os, uuid
from flask import Flask, request, render_template_string
from werkzeug.utils import secure_filename

app = Flask(__name__)
UPLOAD_DIR = './uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

HTML = """
<h2>2. 파일 업로드 (Web Shell) 테스트</h2>
<p>현재 업로드 폴더: ./uploads</p>
<form action="/vuln" method="POST" enctype="multipart/form-data">
    <input type="file" name="file" required>
    <button type="submit">업로드 (취약)</button>
</form>
<form action="/secure" method="POST" enctype="multipart/form-data" style="margin-top:10px;">
    <input type="file" name="file" required>
    <button type="submit">업로드 (안전)</button>
</form>
{% if msg %}<hr><h3>결과:</h3><p>{{ msg }}</p>{% endif %}
<br><a href="/">돌아가기</a>
"""

@app.route('/')
def index(): return render_template_string(HTML)

@app.route('/vuln', methods=['POST'])
def vuln():
    file = request.files['file']
    # 취약점: 확장자/파일명 검증 없이 그대로 저장
    file.save(os.path.join(UPLOAD_DIR, file.filename))
    return render_template_string(HTML, msg=f"[경고] '{file.filename}' 파일이 그대로 저장되었습니다. 악성 스크립트일 경우 위험합니다.")

@app.route('/secure', methods=['POST'])
def secure():
    file = request.files['file']
    ALLOWED = {'png', 'jpg', 'jpeg', 'gif'}
    
    # 방어 1: 확장자 검증 (화이트리스트)
    if '.' not in file.filename or file.filename.rsplit('.', 1)[1].lower() not in ALLOWED:
         return render_template_string(HTML, msg="[차단] 이미지 파일만 업로드 가능합니다.")
    
    # 방어 2: 경로 탐색 문자 차단 및 파일명 난독화(UUID)
    ext = secure_filename(file.filename).rsplit('.', 1)[1].lower()
    safe_name = f"{uuid.uuid4().hex}.{ext}"
    file.save(os.path.join(UPLOAD_DIR, safe_name))
    return render_template_string(HTML, msg=f"[안전] 파일이 난독화되어 '{safe_name}' 이름으로 저장되었습니다.")

if __name__ == '__main__':
    app.run(port=5002, debug=True)