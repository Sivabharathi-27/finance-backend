from datetime import date
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

import database
import models
from schemas import DeleteResponse, SummaryResponse, TransactionCreate, TransactionResponse

# --- App setup ---

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Finance Backend")

VALID_ROLES = {"viewer", "analyst", "admin"}


# --- Helpers ---

def check_role(role: str, required: set):
    if role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Unknown role '{role}'. Valid roles: {VALID_ROLES}")
    if role not in required:
        raise HTTPException(status_code=403, detail=f"Role '{role}' is not permitted to perform this action.")


def get_transaction_or_404(transaction_id: int, db: Session) -> models.Transaction:
    txn = db.query(models.Transaction).filter(models.Transaction.id == transaction_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail=f"Transaction {transaction_id} not found.")
    return txn


# --- Endpoints ---

@app.get("/")
def root():
    return {"message": "Finance API is running"}


@app.get("/transactions", response_model=List[TransactionResponse])
def get_transactions(
    role:             str           = Query(...,        description="viewer, analyst, or admin"),
    category:         Optional[str] = Query(default=None, description="Filter by category"),
    transaction_type: Optional[str] = Query(default=None, description="Filter by type: income or expense"),
    start_date:       Optional[date] = Query(default=None, description="From date (YYYY-MM-DD)"),
    end_date:         Optional[date] = Query(default=None, description="To date (YYYY-MM-DD)"),
    db:               Session       = Depends(database.get_db),
):
    check_role(role, required={"viewer", "analyst", "admin"})

    query = db.query(models.Transaction)

    if category:
        query = query.filter(models.Transaction.category == category)
    if transaction_type:
        query = query.filter(models.Transaction.type == transaction_type)
    if start_date:
        query = query.filter(models.Transaction.created_at >= start_date)
    if end_date:
        query = query.filter(models.Transaction.created_at <= end_date)

    return query.all()


@app.get("/transactions/recent", response_model=List[TransactionResponse])
def get_recent_transactions(
    role:  str     = Query(...,       description="viewer, analyst, or admin"),
    limit: int     = Query(default=3, ge=1, le=100, description="Number of results to return"),
    db:    Session = Depends(database.get_db),
):
    check_role(role, required={"viewer", "analyst", "admin"})

    return (
        db.query(models.Transaction)
        .order_by(models.Transaction.created_at.desc())
        .limit(limit)
        .all()
    )


@app.get("/transactions/{transaction_id}", response_model=TransactionResponse)
def get_transaction(
    transaction_id: int,
    role: str     = Query(..., description="viewer, analyst, or admin"),
    db:   Session = Depends(database.get_db),
):
    check_role(role, required={"viewer", "analyst", "admin"})
    return get_transaction_or_404(transaction_id, db)


@app.get("/summary", response_model=SummaryResponse)
def get_summary(
    role: str     = Query(..., description="viewer, analyst, or admin"),
    db:   Session = Depends(database.get_db),
):
    check_role(role, required={"analyst", "admin"})

    total_income = (
        db.query(func.sum(models.Transaction.amount))
        .filter(models.Transaction.type == "income")
        .scalar() or 0.0
    )
    total_expense = (
        db.query(func.sum(models.Transaction.amount))
        .filter(models.Transaction.type == "expense")
        .scalar() or 0.0
    )
    category_rows = (
        db.query(models.Transaction.category, func.sum(models.Transaction.amount).label("total"))
        .group_by(models.Transaction.category)
        .all()
    )

    return SummaryResponse(
        total_income=total_income,
        total_expense=total_expense,
        balance=total_income - total_expense,
        category_breakdown={row.category: row.total for row in category_rows},
    )


@app.post("/transactions", response_model=TransactionResponse, status_code=201)
def create_transaction(
    transaction: TransactionCreate,
    role: str     = Query(..., description="viewer, analyst, or admin"),
    db:   Session = Depends(database.get_db),
):
    check_role(role, required={"admin"})

    txn = models.Transaction(
        title=transaction.title,
        amount=transaction.amount,
        category=transaction.category,
        type=transaction.type,
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


@app.put("/transactions/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: int,
    transaction:    TransactionCreate,
    role: str     = Query(..., description="viewer, analyst, or admin"),
    db:   Session = Depends(database.get_db),
):
    check_role(role, required={"admin"})

    txn = get_transaction_or_404(transaction_id, db)

    txn.title    = transaction.title
    txn.amount   = transaction.amount
    txn.category = transaction.category
    txn.type     = transaction.type

    db.commit()
    db.refresh(txn)
    return txn


@app.delete("/transactions/{transaction_id}", response_model=DeleteResponse)
def delete_transaction(
    transaction_id: int,
    role: str     = Query(..., description="viewer, analyst, or admin"),
    db:   Session = Depends(database.get_db),
):
    check_role(role, required={"admin"})

    txn = get_transaction_or_404(transaction_id, db)
    db.delete(txn)
    db.commit()

    return DeleteResponse(message="Transaction deleted successfully.", id=transaction_id)
