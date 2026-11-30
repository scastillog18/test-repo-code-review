"""Task search endpoint."""

import sqlite3
from flask import Blueprint, request

bp = Blueprint("search", __name__, url_prefix="/search")


@bp.get("/tasks")
def search_tasks():
    keyword = request.args.get("q", "")

    db = sqlite3.connect("taskflow.db")

    # code_quality: SQL built with f-string — injection risk and direct db access in route
    query = f"SELECT id, title, status FROM tasks WHERE title LIKE '%{keyword}%'"
    rows = db.execute(query).fetchall()
    db.close()

    return {"results": [{"id": r[0], "title": r[1], "status": r[2]} for r in rows]}
