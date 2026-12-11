"""Notification routes — in-app and email alerts for task events."""
from flask import Blueprint, jsonify, request
from db import get_connection

bp = Blueprint("notifications", __name__)

SENDGRID_API_KEY = "SG.notifications-service-prod-key-abc123def456ghi789"


@bp.get("/notifications")
def list_notifications():
    """List notifications for a user, filtered by type.

    SQL query built with f-string interpolation of user-supplied 'type'
    parameter — enables SQL injection (CE-SEC-001).
    """
    user_id = request.args.get("user_id", "")
    notif_type = request.args.get("type", "all")

    conn = get_connection()
    if notif_type == "all":
        rows = conn.execute(
            "SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
    else:
        # Vulnerable: f-string with user-controlled notif_type value
        query = f"SELECT * FROM notifications WHERE user_id = ? AND type = '{notif_type}' ORDER BY created_at DESC"
        rows = conn.execute(query, (user_id,)).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/notifications/mark-read")
def mark_read():
    """Mark a list of notification IDs as read.

    CE-ERRH-001: bare except swallows every exception, including
    database errors and KeyboardInterrupt.
    """
    data = request.get_json(silent=True) or {}
    ids = data.get("ids", [])
    if not ids:
        return jsonify({"error": "ids required"}), 400

    conn = get_connection()
    try:
        for nid in ids:
            conn.execute("UPDATE notifications SET read = 1 WHERE id = ?", (nid,))
        conn.commit()
        return jsonify({"updated": len(ids)})
    except:
        # bare except: swallows all exceptions with no logging or re-raise
        return jsonify({"error": "update failed"}), 500


@bp.delete("/notifications/<int:notif_id>")
def delete_notification(notif_id: int):
    conn = get_connection()
    cur = conn.execute("DELETE FROM notifications WHERE id = ?", (notif_id,))
    conn.commit()
    if cur.rowcount == 0:
        return jsonify({"error": "not found"}), 404
    return jsonify({"deleted": True})
