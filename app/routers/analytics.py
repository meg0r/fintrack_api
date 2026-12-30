from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Category, Transaction, User
from app.schemas import AnalyticsSummaryResponse

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=AnalyticsSummaryResponse)
def analytics_summary(
    month: str = Query(..., pattern=r"^\d{4}-\d{2}$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    year, mon = map(int, month.split("-"))
    if mon not in range(1, 13):
        raise HTTPException(status_code=400, detail="Invalid month")
    start_date = datetime(year, mon, 1, tzinfo=timezone.utc)
    if mon == 12:
        end_date = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end_date = datetime(year, mon + 1, 1, tzinfo=timezone.utc)
    stmt = (
        select(
            Category.id.label("category_id"),
            Category.name.label("category_name"),
            Category.type.label("type"),
            func.sum(Transaction.amount).label("total"),
        )
        .join(Category, Transaction.category_id == Category.id)
        .where(
            Transaction.user_id == current_user.id,
            Transaction.occurred_at >= start_date,
            Transaction.occurred_at < end_date,
        )
        .group_by(Category.id, Category.name, Category.type)
    )
    rows = db.execute(stmt).mappings().all()
    total_income = Decimal("0.00")
    total_expenses = Decimal("0.00")
    by_category = []
    for row in rows:
        if row["type"] == "income":
            total_income += Decimal(row["total"])
            by_category.append(dict(row))
        elif row["type"] == "expense":
            total_expenses += Decimal(row["total"])
            by_category.append(dict(row))
    return AnalyticsSummaryResponse(
        month=month,
        total_income=total_income,
        total_expense=total_expenses,
        balance=total_income - total_expenses,
        by_category=by_category,
    )
