from __future__ import annotations

import hmac
import secrets
from dataclasses import dataclass
from typing import Dict, Optional

from fastapi import Header, HTTPException, status


@dataclass(frozen=True)
class User:
    username: str
    customer_id: int


TEST_USERS: Dict[str, tuple[str, int]] = {
    "alice": ("alice123", 991),
    "bob": ("bob123", 992),
}


class AuthService:
    def __init__(self) -> None:
        self._tokens: Dict[str, User] = {}

    def login(self, username: str, password: str) -> tuple[str, User]:
        record = TEST_USERS.get(username)
        if record is None or not hmac.compare_digest(password, record[0]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            )
        user = User(username=username, customer_id=record[1])
        token = secrets.token_urlsafe(24)
        self._tokens[token] = user
        return token, user

    def get_current_user(
        self, authorization: Optional[str] = Header(default=None)
    ) -> User:
        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing authorization token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header format. Expected 'Bearer <token>'",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user = self._tokens.get(token)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user
