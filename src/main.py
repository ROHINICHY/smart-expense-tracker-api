from datetime import date
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A simple REST API for managing personal expenses.",
    version="1.0.0",
)


class ExpenseCreate(BaseModel):
    """Request model for creating an expense."""

    id: Optional[int] = Field(
        default=None,
        ge=1,
        description="Optional client-supplied ID. If omitted, the API generates one.",
    )
    title: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., gt=0)
    category: str = Field(..., min_length=1, max_length=50)
    date: date

    @field_validator("title", "category")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class Expense(BaseModel):
    """Response model for an expense."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., ge=1)
    title: str
    amount: float = Field(..., gt=0)
    category: str
    date: date


# In-memory storage. This is intentional because the assignment does not require
# a database or persistent storage.
expenses: dict[int, Expense] = {}
next_id = 1


def get_next_id() -> int:
    global next_id
    while next_id in expenses:
        next_id += 1
    expense_id = next_id
    next_id += 1
    return expense_id


@app.get("/", tags=["Health"])
def root():
    return {"message": "Smart Expense Tracker API is running"}


@app.post(
    "/expenses",
    response_model=Expense,
    status_code=status.HTTP_201_CREATED,
    tags=["Expenses"],
)
def create_expense(expense: ExpenseCreate):
    """Create a new expense."""
    global next_id

    if expense.id is not None:
        if expense.id in expenses:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Expense with id {expense.id} already exists",
            )
        expense_id = expense.id
        if expense_id >= next_id:
            next_id = expense_id + 1
    else:
        expense_id = get_next_id()

    created = Expense(
        id=expense_id,
        title=expense.title,
        amount=round(expense.amount, 2),
        category=expense.category,
        date=expense.date,
    )
    expenses[expense_id] = created
    return created


@app.get("/expenses", response_model=list[Expense], tags=["Expenses"])
def list_expenses(
    category: Optional[str] = Query(
        default=None,
        min_length=1,
        description="Filter by category, case-insensitively.",
    )
):
    """Return all expenses, optionally filtered by category."""
    if category is None:
        return list(expenses.values())

    normalized = category.strip().casefold()
    return [
        expense
        for expense in expenses.values()
        if expense.category.casefold() == normalized
    ]


@app.get("/expenses/total", tags=["Expenses"])
def total_expenses(
    category: Optional[str] = Query(
        default=None,
        min_length=1,
        description="Calculate the total for one category.",
    )
):
    """Calculate the overall expense total or a category total."""
    selected = list(expenses.values())

    if category is not None:
        normalized = category.strip().casefold()
        selected = [
            expense
            for expense in selected
            if expense.category.casefold() == normalized
        ]

    total = round(sum(expense.amount for expense in selected), 2)

    result = {"total": total}
    if category is not None:
        result["category"] = category.strip()
    return result


@app.delete(
    "/expenses/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Expenses"],
)
def delete_expense(expense_id: int):
    """Delete an expense by ID."""
    if expense_id not in expenses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id {expense_id} not found",
        )

    del expenses[expense_id]
    return None
