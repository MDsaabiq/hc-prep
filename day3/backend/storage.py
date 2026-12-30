from __future__ import annotations

from datetime import datetime, timezone
from threading import Lock
from typing import List

from pydantic import BaseModel, Field


class Order(BaseModel):
    id: int
    owner: str
    item: str
    amount: float
    created_at: str


class OrderCreate(BaseModel):
    item: str = Field(..., min_length=1, max_length=120)
    amount: float = Field(..., gt=0, allow_inf_nan=False)


class OrderStorage:
    """In-memory order store scoped by owner username."""

    def __init__(self) -> None:
        self._orders: List[Order] = []
        self._next_id: int = 1
        self._lock = Lock()

    def add_order(self, owner: str, item: str, amount: float) -> Order:
        cleaned_item = item.strip()
        if not cleaned_item:
            raise ValueError("Item must not be blank.")
        with self._lock:
            order = Order(
                id=self._next_id,
                owner=owner,
                item=cleaned_item,
                amount=round(amount, 2),
                created_at=datetime.now(timezone.utc).isoformat(),
            )
            self._next_id += 1
            self._orders.append(order)
            return order

    def list_orders(self, owner: str) -> List[Order]:
        with self._lock:
            return [order for order in self._orders if order.owner == owner]
