"""
FastAPI router for user profile read and role-toggle.

Endpoints
---------
GET  /api/v1/users/{userId}       — fetch user record (role, auth_method)
PATCH /api/v1/users/{userId}/role — flip role between seller / buyer
"""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from skillconnect.auth import current_user, require_owner
from skillconnect.onboarding.user_repo import User, UserRepo

_VALID_ROLES = {"seller", "buyer"}


def _user_response(user: User) -> dict:
    return {
        "user_id": user.id,
        "role": user.role,
        "auth_method": user.auth_method,
        "profile_type": user.role,
    }


class _RolePatchBody(BaseModel):
    role: Literal["seller", "buyer"]


def build_users_router(user_repo: UserRepo) -> APIRouter:
    """
    Build and return the users router with *user_repo* captured in its closure.
    """
    router = APIRouter(prefix="/api/v1/users", tags=["users"])

    @router.get("/{user_id}")
    def get_user(user_id: str, caller: str = Depends(current_user)):
        require_owner(caller, user_id, "account")
        user = user_repo.get_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found.")
        return _user_response(user)

    @router.patch("/{user_id}/role")
    def patch_user_role(user_id: str, body: _RolePatchBody, caller: str = Depends(current_user)):
        require_owner(caller, user_id, "account")
        user = user_repo.update_role(user_id, body.role)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found.")
        return _user_response(user)

    return router
