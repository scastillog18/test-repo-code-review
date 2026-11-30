"""Notification helper — no tests, no audit logging, unpinned dependency."""

import requests


def send_welcome_email(user_email: str, user_name: str) -> bool:
    # pr_standards: new outbound integration with no audit log and no tests covering this path
    payload = {"to": user_email, "subject": "Welcome!", "body": f"Hi {user_name}, welcome to TaskFlow."}
    resp = requests.post("http://mail.internal/send", json=payload, timeout=5)
    return resp.status_code == 200
