from __future__ import annotations

import html
import secrets
from typing import Any

from flask import Flask, abort, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = "week6-demo-secret-key"  # local demo only

FAKE_DB: dict[str, dict[str, str]] = {
    "student": {"email": "student@example.com"}
}
REQUEST_LOGS: list[dict[str, Any]] = []


def get_current_user() -> str | None:
    return session.get("user")


def require_login() -> str:
    user = get_current_user()
    if not user:
        abort(401, "먼저 /login 에서 로그인하세요.")
    return user


def ensure_user_record(user: str) -> None:
    FAKE_DB.setdefault(user, {"email": f"{user}@example.com"})


def add_log(endpoint: str, result: str, token_check: str) -> None:
    REQUEST_LOGS.insert(
        0,
        {
            "endpoint": endpoint,
            "method": request.method,
            "form": dict(request.form),
            "cookies_present": bool(request.cookies),
            "session_user": session.get("user", "없음"),
            "token_present": "csrf_token" in request.form,
            "token_check": token_check,
            "result": result,
        },
    )
    del REQUEST_LOGS[20:]


@app.route("/")
def index() -> str:
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))
    ensure_user_record(user)
    return render_template(
        "dashboard.html",
        user=user,
        email=FAKE_DB[user]["email"],
        csrf_token=session.get("csrf_token", "없음"),
    )


@app.route("/login", methods=["GET", "POST"])
def login() -> str:
    if request.method == "POST":
        user = request.form.get("username", "student").strip() or "student"
        ensure_user_record(user)
        session["user"] = user
        session["csrf_token"] = secrets.token_hex(16)
        return redirect(url_for("index"))
    return render_template("login.html")


@app.route("/logout")
def logout() -> str:
    session.clear()
    return redirect(url_for("login"))


@app.route("/reset")
def reset() -> str:
    user = require_login()
    FAKE_DB[user]["email"] = f"{user}@example.com"
    session["csrf_token"] = secrets.token_hex(16)
    add_log("/reset", "상태 초기화 완료", "해당 없음")
    return redirect(url_for("index"))


@app.route("/change-email/unsafe", methods=["GET", "POST"])
def change_email_unsafe() -> str:
    user = require_login()
    ensure_user_record(user)

    if request.method == "POST":
        new_email = request.form.get("new_email", "").strip()
        if not new_email:
            add_log("/change-email/unsafe", "변경 실패: 이메일 누락", "검사 안 함")
            abort(400, "new_email 값이 필요합니다.")
        FAKE_DB[user]["email"] = new_email
        add_log("/change-email/unsafe", f"이메일 변경 성공 → {new_email}", "검사 안 함")
        return render_template(
            "result.html",
            title="토큰 없는 요청 처리 결과",
            message=f"토큰 검증 없이 이메일이 {html.escape(new_email)} 로 변경되었습니다.",
            back_url=url_for("index"),
        )

    return render_template(
        "unsafe_form.html",
        user=user,
        email=FAKE_DB[user]["email"],
    )


@app.route("/change-email/safe", methods=["GET", "POST"])
def change_email_safe() -> str:
    user = require_login()
    ensure_user_record(user)

    if request.method == "POST":
        new_email = request.form.get("new_email", "").strip()
        token_from_form = request.form.get("csrf_token", "")
        token_from_session = session.get("csrf_token", "")

        if token_from_form != token_from_session or not token_from_form:
            add_log("/change-email/safe", "차단됨: CSRF 토큰 불일치", "실패")
            abort(403, "CSRF 토큰 검증 실패")

        if not new_email:
            add_log("/change-email/safe", "변경 실패: 이메일 누락", "성공")
            abort(400, "new_email 값이 필요합니다.")

        FAKE_DB[user]["email"] = new_email
        add_log("/change-email/safe", f"이메일 변경 성공 → {new_email}", "성공")
        return render_template(
            "result.html",
            title="토큰 있는 요청 처리 결과",
            message=f"유효한 CSRF 토큰을 확인한 뒤 이메일이 {html.escape(new_email)} 로 변경되었습니다.",
            back_url=url_for("index"),
        )

    return render_template(
        "safe_form.html",
        user=user,
        email=FAKE_DB[user]["email"],
        csrf_token=session.get("csrf_token", ""),
    )


@app.route("/attacker-demo/unsafe")
def attacker_demo_unsafe() -> str:
    return render_template(
        "attacker_demo.html",
        title="토큰 없는 요청 자동 전송 (취약한 엔드포인트 대상)",
        action_url=url_for("change_email_unsafe"),
        include_token=False,
        fake_email="attacker-unsafe@example.com",
    )


@app.route("/attacker-demo/safe")
def attacker_demo_safe() -> str:
    return render_template(
        "attacker_demo.html",
        title="토큰 없는 요청 자동 전송 (토큰 검증 엔드포인트 대상)",
        action_url=url_for("change_email_safe"),
        include_token=False,
        fake_email="attacker-safe@example.com",
    )


@app.route("/request-log")
def request_log() -> str:
    return render_template("request_log.html", logs=REQUEST_LOGS)


if __name__ == "__main__":
    app.run(debug=True)
