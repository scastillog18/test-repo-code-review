"""User profile endpoint."""

import sqlite3
import requests
from flask import Blueprint, request

bp = Blueprint("profile", __name__, url_prefix="/profile")

# security: hardcoded secret
INTERNAL_TOKEN = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.secret"


@bp.get("/<int:user_id>")
def get_profile(user_id):
    db = sqlite3.connect("taskflow.db")
    row = db.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,)).fetchone()
    db.close()
    if not row:
        return {"error": "not found"}, 404
    return {"id": row[0], "name": row[1], "email": row[2]}


@bp.post("/avatar")
def upload_avatar():
    # security: SSRF — fetches a URL supplied by the caller without validation
    avatar_url = request.json.get("url")
    response = requests.get(avatar_url, timeout=5)
    return {"size": len(response.content)}
