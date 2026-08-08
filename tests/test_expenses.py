import pytest
from fastapi.testclient import TestClient

from src.main import app, expenses, next_id

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_storage():
    """Keep every test independent."""
    expenses.clear()

    import src.main as main

    main.next_id = 1
    yield
    expenses.clear()
    main.next_id = 1


def create_sample_expenses():
    responses = [
        client.post(
            "/expenses",
            json={
                "title": "Lunch",
                "amount": 250.50,
                "category": "Food",
                "date": "2026-08-01",
            },
        ),
        client.post(
            "/expenses",
            json={
                "title": "Bus ticket",
                "amount": 50,
                "category": "Travel",
                "date": "2026-08-02",
            },
        ),
        client.post(
            "/expenses",
            json={
                "title": "Dinner",
                "amount": 400,
                "category": "Food",
                "date": "2026-08-03",
            },
        ),
    ]
    return responses


def test_create_expense_generates_id():
    response = client.post(
        "/expenses",
        json={
            "title": "Coffee",
            "amount": 120,
            "category": "Food",
            "date": "2026-08-08",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Coffee"
    assert data["amount"] == 120
    assert data["category"] == "Food"


def test_create_expense_accepts_client_supplied_id():
    response = client.post(
        "/expenses",
        json={
            "id": 42,
            "title": "Keyboard",
            "amount": 1500,
            "category": "Office",
            "date": "2026-08-08",
        },
    )

    assert response.status_code == 201
    assert response.json()["id"] == 42


def test_duplicate_id_returns_conflict():
    payload = {
        "id": 10,
        "title": "Notebook",
        "amount": 100,
        "category": "Office",
        "date": "2026-08-08",
    }

    assert client.post("/expenses", json=payload).status_code == 201
    response = client.post("/expenses", json=payload)

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_list_all_expenses():
    create_sample_expenses()

    response = client.get("/expenses")

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_filter_expenses_by_category_case_insensitively():
    create_sample_expenses()

    response = client.get("/expenses?category=food")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(item["category"] == "Food" for item in data)


def test_overall_total():
    create_sample_expenses()

    response = client.get("/expenses/total")

    assert response.status_code == 200
    assert response.json() == {"total": 700.5}


def test_category_total():
    create_sample_expenses()

    response = client.get("/expenses/total?category=FOOD")

    assert response.status_code == 200
    assert response.json() == {"total": 650.5, "category": "FOOD"}


def test_delete_expense():
    create_sample_expenses()

    response = client.delete("/expenses/2")

    assert response.status_code == 204
    remaining = client.get("/expenses").json()
    assert len(remaining) == 2
    assert all(item["id"] != 2 for item in remaining)


def test_delete_missing_expense_returns_404():
    response = client.delete("/expenses/999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


@pytest.mark.parametrize(
    "payload",
    [
        {
            "title": "",
            "amount": 100,
            "category": "Food",
            "date": "2026-08-08",
        },
        {
            "title": "Invalid amount",
            "amount": 0,
            "category": "Food",
            "date": "2026-08-08",
        },
        {
            "title": "Negative amount",
            "amount": -50,
            "category": "Food",
            "date": "2026-08-08",
        },
        {
            "title": "Invalid date",
            "amount": 100,
            "category": "Food",
            "date": "not-a-date",
        },
    ],
)
def test_invalid_expense_is_rejected(payload):
    response = client.post("/expenses", json=payload)
    assert response.status_code == 422
