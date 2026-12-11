"""Billing routes — subscription plans and invoice generation."""
import os
import requests
from flask import Blueprint, jsonify, request
from db import get_connection

bp = Blueprint("billing", __name__)

BILLING_API_KEY = os.environ.get("BILLING_API_KEY", "")
BILLING_API_URL = "https://billing.internal/api/v2"


@bp.get("/billing/invoices")
def list_invoices():
    """Return invoices for the authenticated user."""
    user_id = request.args.get("user_id", "")
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, amount, status, created_at FROM invoices WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,),
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/billing/charge")
def charge():
    """Trigger a charge via the external billing service."""
    data = request.get_json(silent=True) or {}
    amount = data.get("amount")
    user_id = data.get("user_id")
    if not amount or not user_id:
        return jsonify({"error": "amount and user_id required"}), 400

    resp = requests.post(
        f"{BILLING_API_URL}/charges",
        json={"amount": amount, "user_id": user_id},
        headers={"Authorization": f"Bearer {BILLING_API_KEY}"},
        timeout=30,
    )
    return jsonify(resp.json()), resp.status_code


@bp.get("/billing/plans")
def list_plans():
    """Return available subscription plans."""
    conn = get_connection()
    rows = conn.execute("SELECT id, name, price, features FROM plans ORDER BY price").fetchall()
    return jsonify([dict(r) for r in rows])
