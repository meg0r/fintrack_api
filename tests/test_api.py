def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_register_and_duplicate(client):
    res = client.post(
        "/auth/register",
        json={"username": "john", "email": "john@mail.ru", "password": "123456"},
    )
    assert res.status_code == 201
    res = client.post(
        "/auth/register",
        json={"username": "john", "email": "john@mail.ru", "password": "123456"},
    )
    assert res.status_code == 400


def test_login_and_me(client):
    res = client.post(
        "/auth/register",
        json={"username": "john", "email": "john@mail.ru", "password": "123456"},
    )
    assert res.status_code == 201
    res = client.post("/auth/login", data={"username": "john", "password": "123456"})
    assert res.status_code == 200
    token = res.json()["access_token"]
    res = client.get("/auth/me")
    assert res.status_code == 401
    res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.json()["username"] == "john"


def test_idor_protection(client):
    res = client.post(
        "/auth/register",
        json={"username": "john", "email": "john@mail.ru", "password": "123456"},
    )
    assert res.status_code == 201
    res = client.post("/auth/login", data={"username": "john", "password": "123456"})
    assert res.status_code == 200
    token_john = res.json()["access_token"]
    headers_john = {"Authorization": f"Bearer {token_john}"}
    res = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@mail.ru", "password": "123456"},
    )
    assert res.status_code == 201
    res = client.post("/auth/login", data={"username": "bob", "password": "123456"})
    assert res.status_code == 200
    token_bob = res.json()["access_token"]
    headers_bob = {"Authorization": f"Bearer {token_bob}"}
    res = client.post(
        "/categories", json={"name": "Food", "type": "expense"}, headers=headers_bob
    )
    assert res.status_code == 201
    cat_id = res.json()["id"]
    res = client.post(
        "/transactions",
        json={"amount": 100, "category_id": cat_id},
        headers=headers_bob,
    )
    assert res.status_code == 201
    tx_id = res.json()["id"]
    res = client.post(
        "/transactions",
        json={"amount": 123, "category_id": cat_id},
        headers=headers_john,
    )
    assert res.status_code == 404
    res = client.delete(f"/transactions/{tx_id}", headers=headers_john)
    assert res.status_code == 404
    res = client.delete(f"/categories/{cat_id}", headers=headers_john)
    assert res.status_code == 404
    res = client.patch(
        f"/transactions/{tx_id}", json={"amount": 999}, headers=headers_john
    )
    assert res.status_code == 404
    res = client.get("/transactions/", headers=headers_john)
    assert res.status_code == 200 and res.json() == []
    res = client.get("/categories/", headers=headers_john)
    assert res.status_code == 200 and res.json() == []


def test_transactions_and_analytics(client):
    res = client.post(
        "/auth/register",
        json={"username": "john", "email": "john@mail.ru", "password": "123456"},
    )
    assert res.status_code == 201
    res = client.post("/auth/login", data={"username": "john", "password": "123456"})
    assert res.status_code == 200
    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post(
        "/categories/", json={"name": "Salary", "type": "income"}, headers=headers
    )
    assert res.status_code == 201
    income_cat_id = res.json()["id"]

    res = client.post(
        "/categories/", json={"name": "Food", "type": "expense"}, headers=headers
    )
    assert res.status_code == 201
    expense_cat_id = res.json()["id"]

    res = client.post(
        "/transactions/",
        json={
            "amount": 1000,
            "category_id": income_cat_id,
            "occurred_at": "2025-03-15T12:00:00Z",
        },
        headers=headers,
    )
    assert res.status_code == 201

    res = client.post(
        "/transactions/",
        json={
            "amount": 250,
            "category_id": expense_cat_id,
            "occurred_at": "2025-03-15T12:00:00Z",
        },
        headers=headers,
    )
    assert res.status_code == 201
    tx_id = res.json()["id"]

    res = client.get("/transactions/?type=expense", headers=headers)
    assert res.status_code == 200
    assert len(res.json()) == 1

    res = client.patch(f"/transactions/{tx_id}", json={"amount": 300}, headers=headers)
    assert res.status_code == 200

    res = client.get("/analytics/summary?month=2025-03", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["month"] == "2025-03"
    assert float(data["total_income"]) == 1000.0
    assert float(data["total_expense"]) == 300.0
    assert float(data["balance"]) == 700.0
    assert len(data["by_category"]) == 2

    res = client.delete(f"/transactions/{tx_id}", headers=headers)
    assert res.status_code == 204

    res = client.get(f"/transactions/?category_id={expense_cat_id}", headers=headers)
    assert res.status_code == 200
    assert res.json() == []
