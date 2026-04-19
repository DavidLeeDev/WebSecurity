from flask import Flask, request, render_template_string, g, redirect, url_for
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "week7_demo.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "week7-demo-secret"

QUERY_LOG = []


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    cur = db.cursor()
    cur.execute("DROP TABLE IF EXISTS users")
    cur.execute(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
        """
    )
    cur.executemany(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        [
            ("alice", "alice123", "student"),
            ("bob", "bob123", "teacher"),
            ("admin", "admin123", "admin"),
        ],
    )
    db.commit()
    db.close()


def add_log(route_name, mode, username, password, query_text, params, result, note):
    QUERY_LOG.insert(
        0,
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "route_name": route_name,
            "mode": mode,
            "username": username,
            "password": password,
            "query_text": query_text,
            "params": params,
            "result": result,
            "note": note,
        },
    )
    del QUERY_LOG[20:]


PAGE = """
<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <title>{{ title }}</title>
  <style>
    body { font-family: Arial, sans-serif; line-height: 1.55; margin: 30px; max-width: 980px; }
    h1, h2 { margin-bottom: 8px; }
    .card { border: 1px solid #d0d7de; padding: 18px; border-radius: 10px; margin-bottom: 20px; }
    .row { display: flex; gap: 20px; flex-wrap: wrap; }
    .col { flex: 1 1 420px; }
    input[type=text], input[type=password] { width: 100%; padding: 10px; margin-bottom: 10px; box-sizing: border-box; }
    button, a.button { display: inline-block; padding: 10px 14px; border: 1px solid #888; border-radius: 8px; text-decoration: none; color: #111; background: #f6f8fa; }
    code, pre { background: #f6f8fa; padding: 2px 4px; border-radius: 4px; }
    pre { padding: 12px; overflow-x: auto; }
    table { border-collapse: collapse; width: 100%; margin-top: 16px; }
    th, td { border: 1px solid #d0d7de; padding: 8px; text-align: left; vertical-align: top; }
    .success { color: #0b7a0b; font-weight: bold; }
    .fail { color: #b42318; font-weight: bold; }
    .muted { color: #57606a; }
  </style>
</head>
<body>
  {{ body|safe }}
</body>
</html>
"""

HOME_BODY = """
<h1>7주차 실습: SQL Injection 비교 실습</h1>
<div class="card">
  <p>이 예제는 <strong>로컬 학습용</strong>입니다. 취약한 로그인과 안전한 로그인을 비교해 SQL Injection의 원리와 방어 방법을 관찰할 수 있습니다.</p>
  <ul>
    <li><a href="{{ url_for('vuln_login') }}">취약한 로그인 페이지</a></li>
    <li><a href="{{ url_for('safe_login') }}">안전한 로그인 페이지</a></li>
    <li><a href="{{ url_for('query_log') }}">쿼리 로그 보기</a></li>
    <li><a href="{{ url_for('reset_db') }}">DB 초기화</a></li>
  </ul>
</div>

<div class="row">
  <div class="col card">
    <h2>실습 포인트</h2>
    <ol>
      <li>취약한 로그인은 문자열 결합으로 SQL을 만듭니다.</li>
      <li>안전한 로그인은 파라미터 바인딩을 사용합니다.</li>
      <li>같은 입력값이라도 처리 방식에 따라 결과가 달라집니다.</li>
    </ol>
  </div>
  <div class="col card">
    <h2>비교에 사용할 입력 예시</h2>
    <p>정상 로그인</p>
    <pre>username: alice
password: alice123</pre>
    <p>로컬 학습용 SQL Injection 입력</p>
    <pre>username: ' OR '1'='1' -- 
password: anything</pre>
  </div>
</div>
"""

FORM_BODY = """
<h1>{{ title }}</h1>
<div class="card">
  <p>{{ description }}</p>
  {% if mode == "vulnerable" %}
  <p><strong>현재 방식:</strong> 사용자 입력을 문자열로 직접 이어 붙여 SQL을 구성합니다.</p>
  {% else %}
  <p><strong>현재 방식:</strong> 플레이스홀더(<code>?</code>)와 파라미터 바인딩으로 입력값을 분리합니다.</p>
  {% endif %}
  <form method="post">
    <label>아이디</label>
    <input type="text" name="username" placeholder="alice">
    <label>비밀번호</label>
    <input type="password" name="password" placeholder="alice123">
    <button type="submit">로그인 시도</button>
  </form>
  <p class="muted">실습 후에는 <a href="{{ url_for('query_log') }}">쿼리 로그</a>에서 실제 실행된 SQL 문장을 확인하세요.</p>
</div>

{% if message %}
<div class="card">
  <h2>실행 결과</h2>
  <p class="{{ 'success' if success else 'fail' }}">{{ message }}</p>
  <p><strong>실행된 SQL</strong></p>
  <pre>{{ query_text }}</pre>
  {% if params %}
  <p><strong>바인딩 파라미터</strong></p>
  <pre>{{ params }}</pre>
  {% endif %}
</div>
{% endif %}

<div class="card">
  <a class="button" href="{{ url_for('home') }}">홈으로</a>
  <a class="button" href="{{ url_for('query_log') }}">쿼리 로그 보기</a>
</div>
"""


@app.route("/")
def home():
    return render_template_string(PAGE, title="Week 7 SQL Injection Demo", body=render_template_string(HOME_BODY))


@app.route("/reset-db")
def reset_db():
    init_db()
    QUERY_LOG.clear()
    return redirect(url_for("home"))


@app.route("/login/vulnerable", methods=["GET", "POST"])
def vuln_login():
    message = ""
    success = False
    query_text = ""
    params = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        query_text = (
            "SELECT id, username, role FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )

        try:
            rows = get_db().execute(query_text).fetchall()
            if rows:
                success = True
                roles = ", ".join(f"{row['username']}({row['role']})" for row in rows)
                message = f"로그인 성공 - 조회된 계정: {roles}"
                note = "문자열 결합으로 SQL 생성"
            else:
                message = "로그인 실패 - 일치하는 계정이 없습니다."
                note = "문자열 결합으로 SQL 생성"
        except sqlite3.Error as e:
            message = f"SQL 오류 발생: {e}"
            note = "문자열 결합으로 SQL 생성 중 오류"
        add_log(
            route_name="/login/vulnerable",
            mode="vulnerable",
            username=username,
            password=password,
            query_text=query_text,
            params="없음",
            result=message,
            note=note,
        )

    return render_template_string(
        PAGE,
        title="취약한 로그인",
        body=render_template_string(
            FORM_BODY,
            title="취약한 로그인 페이지",
            description="사용자 입력을 문자열 결합으로 SQL에 직접 넣는 예제입니다.",
            mode="vulnerable",
            message=message,
            success=success,
            query_text=query_text,
            params=params,
        ),
    )


@app.route("/login/safe", methods=["GET", "POST"])
def safe_login():
    message = ""
    success = False
    query_text = ""
    params = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        query_text = "SELECT id, username, role FROM users WHERE username = ? AND password = ?"
        params = (username, password)

        try:
            rows = get_db().execute(query_text, params).fetchall()
            if rows:
                success = True
                roles = ", ".join(f"{row['username']}({row['role']})" for row in rows)
                message = f"로그인 성공 - 조회된 계정: {roles}"
                note = "파라미터 바인딩 사용"
            else:
                message = "로그인 실패 - 일치하는 계정이 없습니다."
                note = "파라미터 바인딩 사용"
        except sqlite3.Error as e:
            message = f"SQL 오류 발생: {e}"
            note = "파라미터 바인딩 사용 중 오류"
        add_log(
            route_name="/login/safe",
            mode="safe",
            username=username,
            password=password,
            query_text=query_text,
            params=str(params),
            result=message,
            note=note,
        )

    return render_template_string(
        PAGE,
        title="안전한 로그인",
        body=render_template_string(
            FORM_BODY,
            title="안전한 로그인 페이지",
            description="플레이스홀더와 파라미터 바인딩을 사용하는 예제입니다.",
            mode="safe",
            message=message,
            success=success,
            query_text=query_text,
            params=params,
        ),
    )


@app.route("/query-log")
def query_log():
    table_rows = ""
    for item in QUERY_LOG:
        table_rows += f"""
        <tr>
          <td>{item['time']}</td>
          <td>{item['route_name']}</td>
          <td>{item['mode']}</td>
          <td><code>{item['username']}</code></td>
          <td><code>{item['password']}</code></td>
          <td><pre>{item['query_text']}</pre></td>
          <td><pre>{item['params']}</pre></td>
          <td>{item['result']}</td>
          <td>{item['note']}</td>
        </tr>
        """
    body = f"""
    <h1>쿼리 로그</h1>
    <div class="card">
      <p>실습에서 발생한 요청을 시간순으로 보여줍니다. 취약한 로그인과 안전한 로그인에서 SQL 문장이 어떻게 달라지는지 비교하세요.</p>
      <a class="button" href="{url_for('home')}">홈으로</a>
      <a class="button" href="{url_for('reset_db')}">DB 및 로그 초기화</a>
    </div>
    <table>
      <thead>
        <tr>
          <th>시간</th>
          <th>경로</th>
          <th>모드</th>
          <th>username</th>
          <th>password</th>
          <th>실행 SQL</th>
          <th>파라미터</th>
          <th>결과</th>
          <th>비고</th>
        </tr>
      </thead>
      <tbody>
        {table_rows if table_rows else '<tr><td colspan="9">아직 로그가 없습니다. 먼저 로그인 실습을 진행하세요.</td></tr>'}
      </tbody>
    </table>
    """
    return render_template_string(PAGE, title="쿼리 로그", body=body)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
