from __future__ import annotations

import os
from typing import List, Optional

from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from auth import AuthService, User
from storage import MemoryOrderStorage, Order, OrderCreate, OrderRepository


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    token: str
    username: str


def build_storage_from_env() -> OrderRepository:
    """Control-plane config selector (Factory): decides which adapter to wire."""
    backend = os.getenv("STORAGE_BACKEND", "memory").lower()
    if backend == "postgres":
        from pg_storage import PostgresOrderStorage

        dsn = os.getenv(
            "DATABASE_URL", "postgresql://postgres:prep@127.0.0.1:5432/postgres"
        )
        return PostgresOrderStorage(dsn)
    return MemoryOrderStorage()


def get_storage(request: Request) -> OrderRepository:
    return request.app.state.storage


def create_app(storage: Optional[OrderRepository] = None) -> FastAPI:
    app = FastAPI(title="Orders API", version="2.0.0")
    app.state.storage = storage if storage is not None else build_storage_from_env()
    auth = AuthService()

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

    @app.post("/login", response_model=LoginResponse)
    def login(payload: LoginRequest) -> LoginResponse:
        token, user = auth.login(payload.username, payload.password)
        return LoginResponse(token=token, username=user.username)

    @app.post("/orders", response_model=Order, status_code=status.HTTP_201_CREATED)
    def create_order(
        payload: OrderCreate,
        current_user: User = Depends(auth.get_current_user),
        store: OrderRepository = Depends(get_storage),
    ) -> Order:
        return store.add_order(
            customer_id=current_user.customer_id,
            owner=current_user.username,
            item=payload.item,
            amount=payload.amount,
        )

    @app.get("/orders", response_model=List[Order])
    def list_orders(
        current_user: User = Depends(auth.get_current_user),
        store: OrderRepository = Depends(get_storage),
    ) -> List[Order]:
        return store.list_orders(
            customer_id=current_user.customer_id,
            owner=current_user.username,
        )

    return app


app = create_app()
