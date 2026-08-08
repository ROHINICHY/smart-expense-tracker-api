# AI Notes

## 1. How AI was used

I used ChatGPT as a development assistant while building this assignment.

AI assistance was used for:

- Planning the REST API structure and endpoint design.
- Suggesting a clean FastAPI project structure.
- Drafting initial Pydantic request/response models.
- Suggesting validation rules and HTTP status codes.
- Drafting pytest test cases for the required functionality.
- Reviewing the README structure and API documentation.
- Suggesting OpenAPI/Swagger documentation as the single optional bonus.

The final implementation was reviewed and adapted rather than being treated as unverified generated code.

## 2. What I validated, tested, and changed

I reviewed the generated implementation against the assignment requirements:

- Add an expense with `id`, `title`, `amount`, `category`, and `date`.
- List all expenses.
- Filter expenses by category.
- Calculate an overall total.
- Calculate a category-specific total.
- Delete an expense.

I also added and verified:

- Automatic ID generation when the client does not provide an ID.
- Support for client-supplied IDs because the assignment lists `id` as part of an expense.
- Duplicate-ID protection with HTTP `409 Conflict`.
- Validation for positive amounts.
- Validation for non-empty title and category values.
- ISO date validation.
- Case-insensitive category filtering.
- HTTP `404 Not Found` when deleting an unknown expense.
- Automated tests covering both normal and invalid requests.
- Swagger/OpenAPI documentation through FastAPI.

I ran the complete test suite locally and confirmed that all 13 tests passed successfully.

The test run currently reports one Starlette deprecation warning related to the TestClient/httpx integration, but it does not cause any test failures.

One important design choice was to keep storage in memory. The assignment explicitly allows in-memory storage, so adding a database would have increased complexity without being necessary for the requested scope.

## 3. AI suggestions I did not use

I intentionally kept the implementation small and did not add features that were outside the assignment scope, such as:

- A database such as PostgreSQL or SQLite.
- Authentication and user accounts.
- A frontend application.
- External APIs.
- Docker support.

The assignment allows one optional bonus, so I selected OpenAPI/Swagger documentation instead of implementing multiple bonus features.

I also avoided adding unnecessary abstractions or a large framework structure because the assignment is intended to be completed as a short take-home API project.

## 4. Verification approach

The test suite was designed to verify the core API behavior independently:

- Successful expense creation.
- Generated and supplied IDs.
- Duplicate ID rejection.
- Listing.
- Category filtering.
- Overall and category totals.
- Successful deletion.
- Missing-resource handling.
- Invalid input handling.

I verified the application locally using:

```text
python -m pytest -q