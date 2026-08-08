# Smart Expense Tracker API

A small REST API for managing personal expenses, built with **Python, FastAPI, Pydantic, and pytest**.

The project uses in-memory storage because the assignment explicitly allows it and does not require a database.

## Features

- Add an expense
- Automatically generate an expense ID when one is not supplied
- Accept a client-supplied ID when provided
- View all expenses
- Filter expenses by category
- Calculate the overall expense total
- Calculate the total for a specific category
- Delete an expense
- Input validation and useful HTTP error responses
- Automatic OpenAPI/Swagger documentation
- Automated tests with pytest

## Project Structure

```text
smart-expense-tracker/
├── README.md
├── AI_NOTES.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── __init__.py
│   └── main.py
└── tests/
    └── test_expenses.py
```

## Requirements

- Python 3.10 or newer
- pip

## Installation

From the repository root:

### Windows

```bash
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Start the Server

After activating the virtual environment:

```bash
uvicorn src.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

OpenAPI JSON:

```text
http://127.0.0.1:8000/openapi.json
```

## Run Tests

From the repository root:

```bash
pytest -q
```

The test suite covers:

- Creating expenses
- Automatic and client-supplied IDs
- Duplicate ID handling
- Listing expenses
- Category filtering
- Overall totals
- Category totals
- Successful deletion
- Deleting a missing expense
- Validation of invalid input

## API Endpoints

### 1. Add an Expense

**POST** `/expenses`

Request:

```json
{
  "title": "Lunch",
  "amount": 250.50,
  "category": "Food",
  "date": "2026-08-08"
}
```

The `id` field is optional. If omitted, the server generates it.

Response:

```json
{
  "id": 1,
  "title": "Lunch",
  "amount": 250.5,
  "category": "Food",
  "date": "2026-08-08"
}
```

### 2. View All Expenses

**GET** `/expenses`

### 3. Filter by Category

**GET** `/expenses?category=Food`

Category matching is case-insensitive.

### 4. Calculate Overall Total

**GET** `/expenses/total`

Response:

```json
{
  "total": 700.5
}
```

### 5. Calculate Category Total

**GET** `/expenses/total?category=Food`

Response:

```json
{
  "total": 650.5,
  "category": "Food"
}
```

### 6. Delete an Expense

**DELETE** `/expenses/{id}`

Example:

```text
DELETE /expenses/1
```

A successful deletion returns HTTP `204 No Content`.

## Validation and Error Handling

The API rejects:

- Empty titles
- Empty categories
- Amounts less than or equal to zero
- Invalid dates
- Duplicate IDs
- Deletion of a non-existent expense

Typical responses:

- `201 Created` — expense created
- `200 OK` — successful read/total operation
- `204 No Content` — expense deleted
- `404 Not Found` — expense does not exist
- `409 Conflict` — supplied ID already exists
- `422 Unprocessable Entity` — request validation failed

## Design Decisions

### In-memory storage

A Python dictionary is used for storage. This keeps the implementation simple and matches the assignment requirement. Data is reset whenever the server restarts.

### FastAPI

FastAPI provides:

- Request validation through Pydantic
- Clear REST endpoint definitions
- Automatic OpenAPI documentation
- Good support for automated testing

### Optional bonus

I selected **OpenAPI/Swagger documentation** as the one optional bonus. FastAPI generates the documentation automatically at `/docs` and `/openapi.json`.

## Clean Checkout Verification

The intended verification sequence is:

```bash
python -m venv .venv
```

Activate the environment using the platform-specific command above, then:

```bash
python -m pip install -r requirements.txt
pytest -q
uvicorn src.main:app --reload
```

No database, external service, environment variable, or API key is required.
