"""
Shared helpers for API tests under session-token auth.
"""
SANDBOX_OTP = "654321"


def onboard(client, phone: str, role: str) -> tuple[str, dict]:
    """OTP-onboard a user; return (user_id, auth headers)."""
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": SANDBOX_OTP, "role": role},
    )
    assert resp.status_code in (200, 201), resp.text
    data = resp.json()
    return data["user_id"], {"Authorization": f"Bearer {data['session_token']}"}
