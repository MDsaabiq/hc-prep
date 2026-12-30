from __future__ import annotations

from datetime import datetime, timezone
from threading import Lock
from typing import List, Protocol

from pydantic import BaseModel, field_validator

from rules import validate_order_input


class Order(BaseModel):
    id: int
    owner: str
    customer_id: int
    item: str
    amount: float
    created_at: str


class OrderCreate(BaseModel):
    item: str
    amount: float

    @field_validator("item")
    @classmethod
    def check_item(cls, value: str) -> str:
        cleaned, _ = validate_order_input(value, 1.0)
        return cleaned

    @field_validator("amount")
    @classmethod
    def check_amount(cls, value: float) -> float:
        _, rounded = validate_order_input("valid", value)
        return rounded


class OrderRepository(Protocol):
    def add_order(self, customer_id: int, owner: str, item: str, amount: float) -> Order: ...
    def list_orders(self, customer_id: int, owner: str) -> List[Order]: ...


class MemoryOrderStorage:
    def __init__(self) -> None:
        self._orders: List[Order] = []
        self._next_id: int = 1
        self._lock = Lock()

    def add_order(self, customer_id: int, owner: str, item: str, amount: float) -> Order:
        cleaned_item, rounded_amount = validate_order_input(item, amount)
        with self._lock:
            order = Order(
                id=self._next_id,
                owner=owner,
                customer_id=customer_id,
                item=cleaned_item,
                amount=rounded_amount,
                created_at=datetime.now(timezone.utc).isoformat(),
            )
            self._next_id += 1
            self._orders.append(order)
            return order

    def list_orders(self, customer_id: int, owner: str) -> List[Order]:
        with self._lock:
            return [o for o in self._orders if o.customer_id == customer_id]
