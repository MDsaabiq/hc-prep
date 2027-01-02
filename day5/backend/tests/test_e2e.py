import os
import subprocess
import sys
import time

import httpx
import psycopg


def test_black_box_http_to_postgres(pg_dsn: str):
    env = os.environ.copy()
    env["STORAGE_BACKEND"] = "postgres"
    env["DATABASE_URL"] = pg_dsn

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8015"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base_url = "http://127.0.0.1:8015"
    try:
        with httpx.Client(trust_env=False, timeout=2.0) as client:
            ready = False
            for _ in range(30):
                try:
                    res = client.get(f"{base_url}/docs")
                    if res.status_code == 200:
                        ready = True
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(0.2)
            assert ready, "Server did not become ready on port 8015"

            login = client.post(
                f"{base_url}/login", json={"username": "alice", "password": "alice123"}
            )
            assert login.status_code == 200
            headers = {"Authorization": f"Bearer {login.json()['token']}"}

            created = client.post(
                f"{base_url}/orders",
                json={"item": "E2E Laptop Stand", "amount": 79.95},
                headers=headers,
            )
            assert created.status_code == 201
            order_id = created.json()["id"]

        with psycopg.connect(pg_dsn) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT customer_id, item, amount FROM orders WHERE id = %s",
                    (order_id,),
                )
                row = cur.fetchone()
        assert row is not None
        assert row[0] == 991
        assert row[1] == "E2E Laptop Stand"
        assert float(row[2]) == 79.95
    finally:
        proc.terminate()
        proc.wait(timeout=5)
        with psycopg.connect(pg_dsn) as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM orders WHERE customer_id IN (991, 992)")
            conn.commit()
