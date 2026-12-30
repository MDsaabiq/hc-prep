from __future__ import annotations

import hmac
import secrets
from typing import Dict, List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from storage import Order, OrderCreate, OrderStorage

app = FastAPI(title="Orders API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory test users and active session tokens
TEST_USERS: Dict[str, str] = {
    "alice": "alice123",
    "bob": "bob123",
}
TOKENS: Dict[str, str] = {}

storage = OrderStorage()


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    token: str
    username: str


class ValidatedOrderCreate(OrderCreate):
    @field_validator("item")
    @classmethod
    def item_not_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Item name must not be blank.")
        return stripped


def get_current_user(authorization: Optional[str] = Header(default=None)) -> str:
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

    username = TOKENS.get(token)
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return username


@app.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    expected_password = TEST_USERS.get(payload.username)
    if expected_password is None or not hmac.compare_digest(
        payload.password, expected_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = secrets.token_urlsafe(24)
    TOKENS[token] = payload.username
    return LoginResponse(token=token, username=payload.username)


@app.post("/orders", response_model=Order, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: ValidatedOrderCreate,
    current_user: str = Depends(get_current_user),
) -> Order:
    return storage.add_order(
        owner=current_user,
        item=payload.item,
        amount=payload.amount,
    )


@app.get("/orders", response_model=List[Order])
def list_orders(current_user: str = Depends(get_current_user)) -> List[Order]:
    return storage.list_orders(owner=current_user)
