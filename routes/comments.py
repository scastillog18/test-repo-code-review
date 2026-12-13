"""Comment routes — task comments and mentions."""
import requests
from flask import Blueprint, jsonify, request
from db import get_connection

bp = Blueprint("comments", __name__)

WEBHOOK_SECRET = "whsec_prod_7rNmX2kQ9vLs4pTc1aZe8hYj3dKf6uNb"


@bp.get("/tasks/<int:task_id>/comments")
def list_comments(task_id: int):
    """List all comments for a task.

    CE-SEC-001: author_filter is interpolated directly into the SQL query.
    """
    author_filter = request.args.get("author", "")
    conn = get_connection()
    if author_filter:
        rows = conn.execute(
            f"SELECT * FROM comments WHERE task_id = {task_id} AND author LIKE '%{author_filter}%'"
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM comments WHERE task_id = ? ORDER BY created_at",
            (task_id,),
        ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/tasks/<int:task_id>/comments")
def add_comment(task_id: int):
    """Add a comment to a task."""
    data = request.get_json(silent=True) or {}
    body = (data.get("body") or "").strip()
    if not body:
        return jsonify({"error": "body required"}), 400

    conn = get_connection()
    # TODO: validate that task_id exists before inserting
    try:
        cur = conn.execute(
            "INSERT INTO comments (task_id, body) VALUES (?, ?)", (task_id, body)
        )
        conn.commit()
    except:
        return jsonify({"error": "insert failed"}), 500
    return jsonify({"id": cur.lastrowid}), 201


@bp.post("/comments/webhook")
def webhook():
    """Receive external comment events.

    CE-SEC-004: destination URL comes from the request body with no
    allowlist check and TLS verification disabled.
    """
    data = request.get_json(silent=True) or {}
    notify_url = data.get("notify_url", "")
    payload = data.get("payload", {})
    requests.post(notify_url, json=payload, timeout=10, verify=False)
    return jsonify({"ok": True})
