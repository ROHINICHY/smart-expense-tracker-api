import src.main as main
from fastapi.testclient import TestClient


client = TestClient(main.app)


def reset_expenses():
    main.expenses.clear()
    main.next_id = 1


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Smart Expense Tracker API is running"
    }


def test_create_expense():
    reset_expenses()

    payload = {
        "title": "Lunch",
        "amount": 250.50,
        "category": "Food",
        "date": "2026-08-08",
    }

    response = client.post("/expenses", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["title"] == "Lunch"
    assert data["amount"] == 250.50
    assert data["category"] == "Food"
    assert data["date"] == "2026-08-08"


def test_create_expense_with_custom_id():
    reset_expenses()

    payload = {
        "id": 100,
        "title": "Electricity Bill",
        "amount": 1500,
        "category": "Bills",
        "date": "2026-08-01",
    }

    response = client.post("/expenses", json=payload)

    assert response.status_code == 201
    assert response.json()["id"] == 100


def test_duplicate_expense_id():
    reset_expenses()

    payload = {
        "id": 10,
        "title": "Internet",
        "amount": 999,
        "category": "Bills",
        "date": "2026-08-02",
    }

    first_response = client.post("/expenses", json=payload)
    second_response = client.post("/expenses", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_get_all_expenses():
    reset_expenses()

    client.post(
        "/expenses",
        json={
            "title": "Lunch",
            "amount": 200,
            "category": "Food",
            "date": "2026-08-01",
        },
    )

    client.post(
        "/expenses",
        json={
            "title": "Bus",
            "amount": 50,
            "category": "Transport",
            "date": "2026-08-02",
        },
    )

    response = client.get("/expenses")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["title"] == "Lunch"
    assert data[1]["title"] == "Bus"


def test_filter_expenses_by_category():
    reset_expenses()

    client.post(
        "/expenses",
        json={
            "title": "Lunch",
            "amount": 200,
            "category": "Food",
            "date": "2026-08-01",
        },
    )

    client.post(
        "/expenses",
        json={
            "title": "Bus",
            "amount": 50,
            "category": "Transport",
            "date": "2026-08-02",
        },
    )

    client.post(
        "/expenses",
        json={
            "title": "Dinner",
            "amount": 300,
            "category": "Food",
            "date": "2026-08-03",
        },
    )

    response = client.get("/expenses?category=Food")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert all(item["category"] == "Food" for item in data)


def test_category_filter_is_case_insensitive():
    reset_expenses()

    client.post(
        "/expenses",
        json={
            "title": "Lunch",
            "amount": 200,
            "category": "Food",
            "date": "2026-08-01",
        },
    )

    response = client.get("/expenses?category=food")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_total_expenses():
    reset_expenses()

    client.post(
        "/expenses",
        json={
            "title": "Lunch",
            "amount": 200,
            "category": "Food",
            "date": "2026-08-01",
        },
    )

    client.post(
        "/expenses",
        json={
            "title": "Bus",
            "amount": 50,
            "category": "Transport",
            "date": "2026-08-02",
        },
    )

    client.post(
        "/expenses",
        json={
            "title": "Dinner",
            "amount": 300,
            "category": "Food",
            "date": "2026-08-03",
        },
    )

    response = client.get("/expenses/total")

    assert response.status_code == 200
    assert response.json()["total"] == 550


def test_total_expenses_by_category():
    reset_expenses()

    client.post(
        "/expenses",
        json={
            "title": "Lunch",
            "amount": 200,
            "category": "Food",
            "date": "2026-08-01",
        },
    )

    client.post(
        "/expenses",
        json={
            "title": "Dinner",
            "amount": 300,
            "category": "Food",
            "date": "2026-08-03",
        },
    )

    client.post(
        "/expenses",
        json={
            "title": "Bus",
            "amount": 50,
            "category": "Transport",
            "date": "2026-08-02",
        },
    )

    response = client.get("/expenses/total?category=Food")

    assert response.status_code == 200
    assert response.json()["total"] == 500
    assert response.json()["category"] == "Food"


def test_delete_expense():
    reset_expenses()

    create_response = client.post(
        "/expenses",
        json={
            "title": "Movie",
            "amount": 400,
            "category": "Entertainment",
            "date": "2026-08-04",
        },
    )

    expense_id = create_response.json()["id"]

    response = client.delete(f"/expenses/{expense_id}")

    assert response.status_code == 204

    get_response = client.get("/expenses")

    assert get_response.status_code == 200
    assert get_response.json() == []


def test_delete_missing_expense():
    reset_expenses()

    response = client.delete("/expenses/999")

    assert response.status_code == 404


def test_invalid_amount():
    reset_expenses()

    payload = {
        "title": "Invalid Expense",
        "amount": -100,
        "category": "Food",
        "date": "2026-08-08",
    }

    response = client.post("/expenses", json=payload)

    assert response.status_code == 422


def test_invalid_date():
    reset_expenses()

    payload = {
        "title": "Invalid Date",
        "amount": 100,
        "category": "Food",
        "date": "not-a-date",
    }

    response = client.post("/expenses", json=payload)

    assert response.status_code == 422