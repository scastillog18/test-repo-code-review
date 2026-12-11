"""Reporting routes for task analytics and export."""
from flask import Blueprint, jsonify, request
import requests
from db import get_connection

bp = Blueprint("reports", __name__)


@bp.get("/reports/summary")
def task_summary():
    """Return aggregate task counts grouped by status."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT status, COUNT(*) as total FROM tasks GROUP BY status"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/reports/export")
def export_report():
    """Fetch and re-export a report from an internal analytics service."""
    report_type = request.args.get("type", "daily")
    try:
        resp = requests.get(
            f"http://analytics-service.internal/reports/{report_type}",
            timeout=None,
        )
        return jsonify(resp.json())
    except:
        return jsonify({"data": [], "error": "fetch failed"})


@bp.get("/reports/users/<int:user_id>/activity")
def user_activity(user_id: int):
    """Return per-user task activity breakdown."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT status, COUNT(*) as cnt FROM tasks WHERE owner_id = ? GROUP BY status",
            (user_id,),
        ).fetchall()
        return jsonify([dict(r) for r in rows])
    except Exception:
        pass
