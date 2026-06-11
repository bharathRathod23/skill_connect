"""
Session token minting.

For the sandbox, tokens are opaque random strings prefixed with the user-id.
A production implementation would replace this with signed JWTs (python-jose).
"""
import secrets


def mint_session_token(user_id: str) -> str:
    """Return a cryptographically random opaque session token for *user_id*."""
    return f"{user_id}.{secrets.token_urlsafe(32)}"
