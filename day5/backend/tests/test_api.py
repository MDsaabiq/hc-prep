from fastapi.testclient import TestClient

from main import create_app


def _login_headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    res = client.post("/login", json={"username": username, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['token']}"}


def test_same_api_contract_for_both_adapters(storage_adapter):
    client = TestClient(create_app(storage=storage_adapter))
    alice = _login_headers(client, "alice", "alice123")
    bob = _login_headers(client, "bob", "bob123")

    created = client.post(
        "/orders", json={"item": "SSD Drive", "amount": 120.5}, headers=alice
    )
    assert created.status_code == 201
    body = created.json()
    assert body["owner"] == "alice"
    assert body["customer_id"] == 991
    assert body["item"] == "SSD Drive"
    assert body["amount"] == 120.5

    alice_orders = client.get("/orders", headers=alice).json()
    bob_orders = client.get("/orders", headers=bob).json()
    assert len(alice_orders) == 1
    assert bob_orders == []


def test_api_rejects_bad_input_and_missing_auth(storage_adapter):
    client = TestClient(create_app(storage=storage_adapter))
    alice = _login_headers(client, "alice", "alice123")

    assert client.post("/orders", json={"item": "   ", "amount": 10}, headers=alice).status_code == 422
    assert client.post("/orders", json={"item": "Mouse", "amount": -5}, headers=alice).status_code == 422
    assert client.get("/orders").status_code == 401
