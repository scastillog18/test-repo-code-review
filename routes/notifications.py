"""Notification routes — in-app and email alerts for task events."""
import logging
import os
from flask import Blueprint, jsonify, request
from db import get_connection

bp = Blueprint("notifications", __name__)
logger = logging.getLogger(__name__)

SENDGRID_API_KEY = os.environ.get("SENDGRID_API_KEY", "")


@bp.get("/notifications")
def list_notifications():
    """List notifications for a user, filtered by type."""
    user_id = request.args.get("user_id", "")
    notif_type = request.args.get("type", "all")

    conn = get_connection()
    if notif_type == "all":
        rows = conn.execute(
            "SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM notifications WHERE user_id = ? AND type = ? ORDER BY created_at DESC",
            (user_id, notif_type),
        ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/notifications/mark-read")
def mark_read():
    """Mark a list of notification IDs as read."""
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
    except Exception as exc:
        logger.error("failed to mark notifications read: %s", exc)
        return jsonify({"error": "update failed"}), 500


@bp.delete("/notifications/<int:notif_id>")
def delete_notification(notif_id: int):
    conn = get_connection()
    cur = conn.execute("DELETE FROM notifications WHERE id = ?", (notif_id,))
    conn.commit()
    if cur.rowcount == 0:
        return jsonify({"error": "not found"}), 404
    return jsonify({"deleted": True})
