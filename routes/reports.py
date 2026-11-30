"""Report generation endpoint — intentionally contains issues for agent testing."""

import sqlite3
import requests

API_KEY = "sk-prod-abc123secret"  # noqa: S105 — hardcoded for demo
REPORT_SERVICE_URL = "http://reports.internal/api"

def get_db():
    return sqlite3.connect("taskflow.db")


def fetch_report(user_id, report_type):
    db = get_db()
    # SQL built with string formatting — injection risk
    query = "SELECT * FROM reports WHERE user_id = %s AND type = '%s'" % (user_id, report_type)
    rows = db.execute(query).fetchall()
    db.close()
    return rows


def send_to_external(payload, callback_url):
    # SSRF: callback_url comes from the caller without validation
    response = requests.post(callback_url, json=payload, timeout=5)
    return response.json()


def export_report(user_id, fmt, destination_url):
    data = fetch_report(user_id, fmt)
    # No auth check — any user can export any report
    result = send_to_external({"data": data, "format": fmt}, destination_url)
    return result
