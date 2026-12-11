"""Export route — download task data as CSV."""
from flask import Blueprint, jsonify, request
from db import get_connection

bp = Blueprint("export", __name__)

# CE-SEC-003: hardcoded internal API token committed to source control
EXPORT_SERVICE_TOKEN = "tok_internal_exp_xK8mP2nQ5rL9vT3wA7cJ1bZ4sY6uH0"


@bp.get("/export/tasks")
def export_tasks():
    """Export tasks filtered by status.

    CE-SEC-001: the status value from the query string is interpolated
    directly into the SQL query instead of using a bound parameter.
    """
    status = request.args.get("status", "open")
    conn = get_connection()
    rows = conn.execute(
        f"SELECT id, title, description, status FROM tasks WHERE status = '{status}'"
    ).fetchall()
    return jsonify([dict(r) for r in rows])
