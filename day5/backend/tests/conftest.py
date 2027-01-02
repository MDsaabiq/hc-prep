import os
import psycopg
import pytest

from pg_storage import PostgresOrderStorage
from storage import MemoryOrderStorage

DEFAULT_DSN = "postgresql://postgres:prep@127.0.0.1:5432/postgres"


@pytest.fixture(scope="session")
def pg_dsn() -> str:
    return os.getenv("DATABASE_URL", DEFAULT_DSN)


def _clean_test_orders(dsn: str) -> None:
    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM orders WHERE customer_id IN (991, 992)")
        conn.commit()


@pytest.fixture
def pg_store(pg_dsn: str) -> PostgresOrderStorage:
    _clean_test_orders(pg_dsn)
    store = PostgresOrderStorage(pg_dsn)
    yield store
    _clean_test_orders(pg_dsn)


@pytest.fixture(params=["memory", "postgres"])
def storage_adapter(request: pytest.FixtureRequest, pg_dsn: str):
    """Runs every API contract test twice: once on Memory, once on PostgreSQL."""
    if request.param == "memory":
        yield MemoryOrderStorage()
    else:
        _clean_test_orders(pg_dsn)
        yield PostgresOrderStorage(pg_dsn)
        _clean_test_orders(pg_dsn)
