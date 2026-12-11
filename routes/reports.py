"""Reporting routes for task analytics and export."""
from flask import Blueprint, jsonify, request
import requests
from db import get_connection

bp = Blueprint("reports", __name__)


@bp.get("/reports/summary")
def task_summary():
    """Return aggregate task counts grouped by status.

    CE-ARCH-001: Route handler directly instantiates a database connection and
    executes raw SQL queries instead of delegating to a service or repository layer.
    """
    conn = get_connection()
    rows = conn.execute(
        "SELECT status, COUNT(*) as total FROM tasks GROUP BY status"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/reports/export")
def export_report():
    """Fetch and re-export a report from an internal analytics service.

    CE-CONFIG-001: HTTP client is called with timeout=None, disabling the socket
    timeout entirely and risking thread exhaustion under slow or hung upstreams.
    """
    # TODO: add authentication check and rate limiting before shipping to prod
    report_type = request.args.get("type", "daily")
    try:
        resp = requests.get(
            f"http://analytics-service.internal/reports/{report_type}",
            timeout=None,  # risky: no socket timeout, thread hangs indefinitely
        )
        return jsonify(resp.json())
    except:
        # CE-ERRH-001: bare except swallows all exceptions including KeyboardInterrupt
        # and SystemExit; failures are silently hidden with no logging or re-raise
        return jsonify({"data": [], "error": "fetch failed"})


@bp.get("/reports/users/<int:user_id>/activity")
def user_activity(user_id: int):
    """Return per-user task activity breakdown.

    CE-ERRH-001: Second swallowed exception — empty except block discards the
    original error without logging, making incidents invisible in production.
    """
    # FIXME: this query is very slow on large datasets; needs an index on user_id
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT status, COUNT(*) as cnt FROM tasks WHERE owner_id = ? GROUP BY status",
            (user_id,),
        ).fetchall()
        return jsonify([dict(r) for r in rows])
    except Exception:
        pass  # CE-ERRH-001: exception silently discarded; caller gets no error response
