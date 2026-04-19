from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Optional

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "week4_board.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "week4-demo-secret-key")


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(_: Optional[BaseException]) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = get_db()
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        db.executescript(f.read())
    db.commit()


def current_user() -> Optional[sqlite3.Row]:
    user_id = session.get("user_id")
    if not user_id:
        return None
    db = get_db()
    return db.execute("SELECT id, username FROM users WHERE id = ?", (user_id,)).fetchone()


@app.before_request
def load_user() -> None:
    g.user = current_user()


@app.route("/")
def index():
    db = get_db()
    posts = db.execute(
        """
        SELECT posts.id, posts.title, posts.content, posts.created_at, users.username
        FROM posts
        JOIN users ON posts.author_id = users.id
        ORDER BY posts.id DESC
        """
    ).fetchall()
    return render_template("index.html", posts=posts)


@app.route("/init-db")
def init_db_route():
    init_db()
    flash("데이터베이스 초기화가 완료되었습니다.")
    return redirect(url_for("index"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("아이디와 비밀번호를 모두 입력하세요.")
            return render_template("register.html")

        db = get_db()
        existing_user = db.execute(
            "SELECT id FROM users WHERE username = ?", (username,)
        ).fetchone()
        if existing_user:
            flash("이미 존재하는 사용자입니다.")
            return render_template("register.html")

        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, generate_password_hash(password)),
        )
        db.commit()
        flash("회원가입이 완료되었습니다. 로그인해 주세요.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("로그인 정보가 올바르지 않습니다.")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        flash(f"{user['username']}님, 로그인되었습니다.")
        return redirect(url_for("index"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("로그아웃되었습니다.")
    return redirect(url_for("index"))


@app.route("/write", methods=["GET", "POST"])
def write_post():
    if g.user is None:
        flash("글 작성은 로그인 후 이용할 수 있습니다.")
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()

        if not title or not content:
            flash("제목과 내용을 모두 입력하세요.")
            return render_template("write.html")

        db = get_db()
        db.execute(
            "INSERT INTO posts (title, content, author_id) VALUES (?, ?, ?)",
            (title, content, g.user["id"]),
        )
        db.commit()
        flash("게시글이 등록되었습니다.")
        return redirect(url_for("index"))

    return render_template("write.html")


@app.route("/post/<int:post_id>")
def view_post(post_id: int):
    db = get_db()
    post = db.execute(
        """
        SELECT posts.id, posts.title, posts.content, posts.created_at, users.username
        FROM posts
        JOIN users ON posts.author_id = users.id
        WHERE posts.id = ?
        """,
        (post_id,),
    ).fetchone()

    if post is None:
        flash("존재하지 않는 게시글입니다.")
        return redirect(url_for("index"))

    return render_template("post.html", post=post)


if __name__ == "__main__":
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    app.run(debug=True)
