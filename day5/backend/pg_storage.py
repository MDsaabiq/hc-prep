from __future__ import annotations

from typing import List

import psycopg

from rules import validate_order_input
from storage import Order


class PostgresOrderStorage:
    """PostgreSQL adapter implementing OrderRepository with bound parameters."""

    def __init__(self, dsn: str) -> None:
        self._dsn = dsn

    def add_order(
        self, customer_id: int, owner: str, item: str, amount: float
    ) -> Order:
        cleaned_item, rounded_amount = validate_order_input(item, amount)
        sql = """
            INSERT INTO orders (customer_id, created_at, status, amount, item)
            VALUES (%s, now(), 'open', %s, %s)
            RETURNING id, customer_id, item, amount, created_at
        """
        with psycopg.connect(self._dsn) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (customer_id, rounded_amount, cleaned_item))
                row = cur.fetchone()
            conn.commit()
        return Order(
            id=int(row[0]),
            owner=owner,
            customer_id=int(row[1]),
            item=str(row[2]),
            amount=float(row[3]),
            created_at=row[4].isoformat(),
        )

    def list_orders(self, customer_id: int, owner: str) -> List[Order]:
        sql = """
            SELECT id, customer_id, item, amount, created_at
            FROM orders
            WHERE customer_id = %s
            ORDER BY id ASC
        """
        with psycopg.connect(self._dsn) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (customer_id,))
                rows = cur.fetchall()
        return [
            Order(
                id=int(row[0]),
                owner=owner,
                customer_id=int(row[1]),
                item=str(row[2]),
                amount=float(row[3]),
                created_at=row[4].isoformat(),
            )
            for row in rows
        ]
