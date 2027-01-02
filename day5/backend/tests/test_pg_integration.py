def test_postgres_adapter_persists_and_isolates_customers(pg_store):
    saved = pg_store.add_order(
        customer_id=991, owner="alice", item="PG Book", amount=45.5
    )
    assert saved.id > 200000

    alice_rows = pg_store.list_orders(customer_id=991, owner="alice")
    bob_rows = pg_store.list_orders(customer_id=992, owner="bob")

    assert len(alice_rows) == 1
    assert alice_rows[0].item == "PG Book"
    assert alice_rows[0].amount == 45.5
    assert bob_rows == []


def test_bound_parameters_treat_sql_injection_as_plain_text(pg_store):
    payload = "Monitor'); DROP TABLE orders; --"
    pg_store.add_order(customer_id=991, owner="alice", item=payload, amount=99.0)

    rows = pg_store.list_orders(customer_id=991, owner="alice")
    assert len(rows) == 1
    assert rows[0].item == payload
