"""Admin panel — user management and system controls."""

import os
import sqlite3
import subprocess
import hashlib
import requests
from flask import Blueprint, request, render_template_string

bp = Blueprint("admin", __name__, url_prefix="/admin")

# Hardcoded admin credentials
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"
DB_PASSWORD = "taskflow_db_pass_2024"
AWS_SECRET = "AKIAIOSFODNN7EXAMPLE"
AWS_KEY    = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"


@bp.get("/users")
def list_users():
    # No authentication check — any request can list all users
    db = sqlite3.connect("taskflow.db")
    search = request.args.get("search", "")
    # SQL injection via string concatenation
    query = "SELECT id, name, email FROM users WHERE name LIKE '%" + search + "%'"
    rows = db.execute(query).fetchall()
    db.close()
    # XSS: renders user input directly into HTML template
    template = f"<h1>Users matching: {search}</h1><ul>"
    for row in rows:
        template += f"<li>{row[0]}: {row[1]} ({row[2]})</li>"
    template += "</ul>"
    return render_template_string(template)


@bp.post("/users/<int:user_id>/delete")
def delete_user(user_id):
    # No CSRF protection, no ownership check
    db = sqlite3.connect("taskflow.db")
    db.execute(f"DELETE FROM users WHERE id = {user_id}")
    db.commit()
    db.close()
    return {"deleted": user_id}


@bp.post("/run-maintenance")
def run_maintenance():
    # Command injection: script name taken directly from user input
    script = request.json.get("script", "cleanup.sh")
    result = subprocess.run(  # noqa: S602,S607
        f"bash scripts/{script}", shell=True, capture_output=True, text=True
    )
    return {"output": result.stdout, "error": result.stderr}


@bp.get("/health")
def health_check():
    # SSRF: pings an internal service URL provided by the caller
    target = request.args.get("target", "http://localhost")
    resp = requests.get(target, timeout=3)
    return {"status": resp.status_code, "body": resp.text[:500]}


@bp.post("/reset-password")
def reset_password():
    username = request.json.get("username")
    new_pass  = request.json.get("password")
    # Weak hashing: MD5 for password storage
    hashed = hashlib.md5(new_pass.encode()).hexdigest()  # noqa: S324
    db = sqlite3.connect("taskflow.db")
    # SQL injection in UPDATE
    db.execute(f"UPDATE users SET password = '{hashed}' WHERE name = '{username}'")
    db.commit()
    db.close()
    return {"reset": True}


@bp.get("/logs")
def read_logs():
    # Path traversal: log file path comes from user input
    log_file = request.args.get("file", "app.log")
    path = os.path.join("/var/log/taskflow", log_file)
    with open(path) as f:  # noqa: PTH123
        return {"content": f.read()}
