from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def login_headers(username: str, password: str) -> dict[str, str]:
    res = client.post("/login", json={"username": username, "password": password})
    assert res.status_code == 200
    token = res.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_user_can_create_and_list_own_orders_only():
    alice_headers = login_headers("alice", "alice123")
    bob_headers = login_headers("bob", "bob123")

    create_res = client.post(
        "/orders",
        json={"item": "Keyboard", "amount": 49.99},
        headers=alice_headers,
    )
    assert create_res.status_code == 201
    assert create_res.json()["item"] == "Keyboard"

    alice_orders = client.get("/orders", headers=alice_headers).json()
    bob_orders = client.get("/orders", headers=bob_headers).json()

    assert any(o["item"] == "Keyboard" for o in alice_orders)
    assert all(o["item"] != "Keyboard" for o in bob_orders)


def test_rejects_blank_item_and_negative_amount():
    headers = login_headers("alice", "alice123")
    assert client.post("/orders", json={"item": "   ", "amount": 10}, headers=headers).status_code == 422
    assert client.post("/orders", json={"item": "Mouse", "amount": -5}, headers=headers).status_code == 422


def test_rejects_missing_token():
    assert client.get("/orders").status_code == 401
