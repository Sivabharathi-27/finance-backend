# Finance Backend

A REST API for tracking and analysing personal financial transactions, built as a technical assessment to demonstrate backend design, API structure, and data handling.

---

## Tech Stack

| Tool | Role | Why |
|---|---|---|
| **FastAPI** | Web framework | Automatic validation, OpenAPI docs out of the box, and async-ready |
| **SQLAlchemy ORM** | Database layer | Clean model definitions and query building without writing raw SQL |
| **SQLite** | Database engine | Zero-configuration file-based storage — practical for assessment scope |
| **Pydantic** | Schema validation | Tight integration with FastAPI; handles request parsing and response shaping |

---

## Features

- Full CRUD — create, read, update, and delete transactions
- Filtering on list endpoint — by category, type, and date range
- Summary analytics — database-level aggregation for income, expense, balance, and category breakdown
- Recent activity endpoint — latest N transactions, sorted by date
- Role-based access control — three roles with different permission levels

---

## API Endpoints

| Method | Route | Role Required | Description |
|---|---|---|---|
| `GET` | `/` | — | Health check endpoint |
| `GET` | `/transactions` | viewer, analyst, admin | List all transactions (supports filters) |
| `GET` | `/transactions/recent` | viewer, analyst, admin | Most recent N transactions |
| `GET` | `/transactions/{id}` | viewer, analyst, admin | Fetch a single transaction by ID |
| `GET` | `/summary` | analyst, admin | Income/expense totals and category breakdown |
| `POST` | `/transactions` | admin | Create a new transaction |
| `PUT` | `/transactions/{id}` | admin | Overwrite an existing transaction |
| `DELETE` | `/transactions/{id}` | admin | Delete a transaction |

### Query Parameters — `GET /transactions`

| Parameter | Type | Description |
|---|---|---|
| `role` | string | Required. One of `viewer`, `analyst`, `admin` |
| `category` | string | Filter by category (e.g. `food`) |
| `transaction_type` | string | Filter by `income` or `expense` |
| `start_date` | date | From date, inclusive (format: `YYYY-MM-DD`) |
| `end_date` | date | To date, inclusive (format: `YYYY-MM-DD`) |

---

## Example Requests

### `POST /transactions`

```bash
curl -X POST "http://127.0.0.1:8000/transactions?role=admin" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Freelance payment",
    "amount": 1500.00,
    "category": "freelance",
    "type": "income"
  }'
```

**Response `201 Created`**

```json
{
  "id": 1,
  "title": "Freelance payment",
  "amount": 1500.0,
  "category": "freelance",
  "type": "income",
  "created_at": "2025-04-01T10:30:00"
}
```

---

### `GET /summary`

```bash
curl "http://127.0.0.1:8000/summary?role=analyst"
```

**Response `200 OK`**

```json
{
  "total_income": 2300.0,
  "total_expense": 940.5,
  "balance": 1359.5,
  "category_breakdown": {
    "freelance": 1500.0,
    "salary": 800.0,
    "food": 210.5,
    "rent": 650.0,
    "transport": 80.0
  }
}
```

---

## Role-Based Access Control

Roles are passed as a required query parameter (`?role=...`) on every request. This is intentional for assessment purposes — it keeps the API easy to test without an auth layer. It is not a production pattern.

| Role | Permissions |
|---|---|
| `viewer` | `GET /transactions`, `GET /transactions/recent`, `GET /transactions/{id}` |
| `analyst` | All viewer routes + `GET /summary` |
| `admin` | Full access — all GET routes plus POST, PUT, and DELETE |

Passing an unrecognised role returns `400`. Passing a valid role without sufficient permissions returns `403`.

---

## Setup


```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install fastapi uvicorn sqlalchemy pydantic

# 3. Start the server
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.
Interactive docs (Swagger UI) are at `http://127.0.0.1:8000/docs`.

---

## Database

- SQLite file (`finance.db`) is created automatically in the project root on first run
- All data persists across server restarts
- To reset the database, delete `finance.db` — it will be recreated on next startup
- No migrations are needed at this scale; `create_all()` handles table creation

---

## Sample Data

Copy-paste these requests to populate the database for testing. Run each with `?role=admin`.

```bash
# Income
curl -X POST "http://127.0.0.1:8000/transactions?role=admin" -H "Content-Type: application/json" \
  -d '{"title": "Salary", "amount": 800.00, "category": "salary", "type": "income"}'

curl -X POST "http://127.0.0.1:8000/transactions?role=admin" -H "Content-Type: application/json" \
  -d '{"title": "Freelance payment", "amount": 1500.00, "category": "freelance", "type": "income"}'

# Expenses
curl -X POST "http://127.0.0.1:8000/transactions?role=admin" -H "Content-Type: application/json" \
  -d '{"title": "Monthly rent", "amount": 650.00, "category": "rent", "type": "expense"}'

curl -X POST "http://127.0.0.1:8000/transactions?role=admin" -H "Content-Type: application/json" \
  -d '{"title": "Grocery run", "amount": 85.50, "category": "food", "type": "expense"}'

curl -X POST "http://127.0.0.1:8000/transactions?role=admin" -H "Content-Type: application/json" \
  -d '{"title": "Restaurant dinner", "amount": 125.00, "category": "food", "type": "expense"}'

curl -X POST "http://127.0.0.1:8000/transactions?role=admin" -H "Content-Type: application/json" \
  -d '{"title": "Bus pass", "amount": 80.00, "category": "transport", "type": "expense"}'
```

---

## Design Decisions

**FastAPI over Flask or Django REST** — Built-in request validation via Pydantic, automatic OpenAPI documentation, and no boilerplate for simple APIs make it the most practical choice for a project at this scope.

**SQLite over PostgreSQL** — No server setup, no connection credentials, no Docker required. The database is a single file, which is appropriate for an assessment and makes the project immediately runnable.

**Query-parameter RBAC over token authentication** — Adding JWT or session-based auth would obscure the actual backend logic being assessed. Passing `?role=admin` keeps every request self-contained and testable directly from the browser or Swagger UI.

**`func.sum()` with `group_by()` over Python aggregation** — Aggregation is pushed to the database rather than loading all rows into Python and summing them. This is the correct approach at any scale and keeps the summary endpoint efficient.

**`get_transaction_or_404()` helper** — The same fetch-or-404 pattern appears in three routes (GET by ID, PUT, DELETE). Centralising it in a single helper keeps the error message consistent and removes repeated logic from the route functions.

---

## Notes

- This project is intentionally kept simple and focused on backend fundamentals for assessment purposes.
- No authentication layer is implemented.