"""
Unit tests for the JWT session AuthService.
"""
import pytest
from fastapi import HTTPException

from skillconnect.auth import AuthService


@pytest.fixture(scope="session", autouse=True)
def clean_test_db():
    yield  # no-op override: pure unit tests


def test_mint_verify_roundtrip():
    auth = AuthService(secret="s3cret", ttl_minutes=60)
    token = auth.mint("user-123")
    assert auth.verify(token) == "user-123"


def test_expired_token_rejected():
    auth = AuthService(secret="s3cret", ttl_minutes=-1)  # already expired
    token = auth.mint("user-123")
    with pytest.raises(HTTPException) as exc:
        auth.verify(token)
    assert exc.value.status_code == 401


def test_token_signed_with_other_secret_rejected():
    token = AuthService(secret="other-secret").mint("user-123")
    with pytest.raises(HTTPException) as exc:
        AuthService(secret="s3cret").verify(token)
    assert exc.value.status_code == 401


def test_garbage_token_rejected():
    with pytest.raises(HTTPException) as exc:
        AuthService(secret="s3cret").verify("not.a.jwt")
    assert exc.value.status_code == 401


def test_ephemeral_secret_when_unset():
    """Two services without explicit secrets must not trust each other's tokens."""
    a, b = AuthService(), AuthService()
    token = a.mint("user-123")
    assert a.verify(token) == "user-123"
    with pytest.raises(HTTPException):
        b.verify(token)
