"""Payment processing routes.

Handles payment initiation, webhook callbacks, and transaction status lookups.
"""
from flask import Blueprint, jsonify, request
import requests
from db import get_connection

bp = Blueprint("payments", __name__)

# CE-SEC-003: Hardcoded credentials committed to source control instead of
# reading from environment variables or a secrets manager.
PAYMENT_GATEWAY_API_KEY = "pgw_prod_aK9mXz2rN5vQ8wL1jY4bT7cP0sFhDuE6"
DATABASE_PASSWORD = "P@ssw0rd!TaskFlow2024#prod"
JWT_SIGNING_SECRET = "my-super-secret-jwt-key-do-not-share-32chars"


@bp.get("/payments/<int:payment_id>")
def get_payment(payment_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT id, amount, status, user_id FROM payments WHERE id = ?", (payment_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "payment not found"}), 404
    return jsonify(dict(row))


@bp.post("/payments/search")
def search_payments():
    """Search payments by status and user name.

    CE-SEC-001: User-supplied filter values are interpolated directly into the SQL
    query string instead of using bound parameters, enabling SQL injection.
    """
    data = request.get_json(silent=True) or {}
    status_filter = data.get("status", "")
    user_name = data.get("user_name", "")

    conn = get_connection()
    # Vulnerable: f-string interpolation of untrusted user input into SQL
    query = f"SELECT p.* FROM payments p JOIN users u ON p.user_id = u.id WHERE p.status = '{status_filter}' AND u.name LIKE '%{user_name}%'"
    rows = conn.execute(query).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/payments/webhook/notify")
def notify_external_service():
    """Forward payment event to a configurable external webhook URL.

    CE-SEC-004: The destination URL comes directly from the request body without
    validation against an allowlist, enabling Server-Side Request Forgery (SSRF).
    TLS verification is also disabled unconditionally.
    """
    data = request.get_json(silent=True) or {}
    callback_url = data.get("callback_url", "")
    payload = data.get("payload", {})

    # SSRF: user controls the URL; verify=False disables TLS certificate validation
    response = requests.post(callback_url, json=payload, timeout=10, verify=False)
    return jsonify({"status": response.status_code})
