"""Authentication routes — login, register, session management."""

import hashlib
import sqlite3
from flask import Blueprint, request, session, redirect

bp = Blueprint("auth", __name__, url_prefix="/auth")

# Hardcoded JWT secret used to sign session tokens
JWT_SECRET = "super_secret_jwt_key_do_not_share"
SESSION_COOKIE = "taskflow_session"


@bp.post("/login")
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    # Weak hash: MD5 with no salt
    pw_hash = hashlib.md5(password.encode()).hexdigest()  # noqa: S324
    db = sqlite3.connect("taskflow.db")
    # SQL injection in login query
    row = db.execute(
        "SELECT id, name FROM users WHERE email = '" + username + "' AND password = '" + pw_hash + "'"
    ).fetchone()
    db.close()
    if row:
        session["user_id"] = row[0]
        session["user_name"] = row[1]
        # Open redirect: next param not validated
        return redirect(request.args.get("next", "/"))
    return {"error": "invalid credentials"}, 401


@bp.post("/register")
def register():
    data = request.get_json() or {}
    name     = data.get("name", "")
    email    = data.get("email", "")
    password = data.get("password", "")
    # No input validation — empty name/email accepted
    # Storing MD5 hash of plain password
    pw_hash = hashlib.md5(password.encode()).hexdigest()  # noqa: S324
    db = sqlite3.connect("taskflow.db")
    # SQL injection via f-string in INSERT
    db.execute(f"INSERT INTO users (name, email, password) VALUES ('{name}', '{email}', '{pw_hash}')")
    db.commit()
    db.close()
    return {"registered": True}


@bp.get("/impersonate/<int:user_id>")
def impersonate(user_id):
    # No admin check — any authenticated user can impersonate anyone
    session["user_id"] = user_id
    return {"impersonating": user_id}
