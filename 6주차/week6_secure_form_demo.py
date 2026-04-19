from __future__ import annotations

import secrets
from flask import Flask, request, session, render_template_string, redirect, url_for, abort

app = Flask(__name__)
app.secret_key = "jijvlasdfjalksdfj"

FORM_HTML = """
<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <title>CSRF Token Demo</title>
</head>
<body>
  <h1>비밀번호 변경 예제</h1>
  <p>이 예제는 상태 변경 요청에서 CSRF 토큰 검증이 왜 필요한지 보여줍니다.</p>
  <form method="post" action="{{ url_for('change_password') }}">
    <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
    <label for="new_password">새 비밀번호</label>
    <input id="new_password" name="new_password" type="password" required>
    <button type="submit">변경</button>
  </form>
</body>
</html>
"""

RESULT_HTML = """
<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <title>변경 완료</title>
</head>
<body>
  <h1>비밀번호 변경 요청이 처리되었습니다.</h1>
  <p>입력된 새 비밀번호 길이: {{ length }}</p>
  <p><a href="{{ url_for('index') }}">다시 돌아가기</a></p>
</body>
</html>
"""


def get_or_create_csrf_token() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


@app.route("/")
def index():
    csrf_token = get_or_create_csrf_token()
    return render_template_string(FORM_HTML, csrf_token=csrf_token)


@app.post("/change-password")
def change_password():
    sent_token = request.form.get("csrf_token", "")
    real_token = session.get("csrf_token", "")

    if not sent_token or not real_token or sent_token != real_token:
        abort(403, description="유효하지 않은 CSRF 토큰입니다.")

    new_password = request.form.get("new_password", "")
    session["csrf_token"] = secrets.token_urlsafe(32)
    return render_template_string(RESULT_HTML, length=len(new_password))


@app.route("/reset-demo")
def reset_demo():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
