from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Category, Transaction, User
from app.schemas import TransactionCreate, TransactionResponse, TransactionUpdate

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post(
    "/", status_code=status.HTTP_201_CREATED, response_model=TransactionResponse
)
def create_transaction(
    tx_data: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    category = db.scalar(
        select(Category).where(
            Category.user_id == current_user.id, Category.id == tx_data.category_id
        )
    )
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    new_transaction = Transaction(
        amount=tx_data.amount,
        category_id=tx_data.category_id,
        user_id=current_user.id,
        description=tx_data.description,
    )
    if tx_data.occurred_at is not None:
        new_transaction.occurred_at = tx_data.occurred_at
    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)
    return new_transaction


@router.get("/", response_model=List[TransactionResponse])
def get_transactions(
    category_id: Optional[int] = None,
    type: Optional[Literal["income", "expense"]] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(Transaction).where(Transaction.user_id == current_user.id)
    if category_id is not None:
        stmt = stmt.where(Transaction.category_id == category_id)
    if type is not None:
        stmt = stmt.join(Category).where(Category.type == type)
    stmt = stmt.order_by(Transaction.occurred_at.desc()).limit(limit).offset(offset)
    return db.scalars(stmt).all()


@router.patch("/{tx_id}", response_model=TransactionResponse)
def update_transaction(
    tx_id: int,
    update_data: TransactionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    transaction = db.scalar(
        select(Transaction).where(
            Transaction.id == tx_id, Transaction.user_id == current_user.id
        )
    )
    if transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    update_data = update_data.model_dump(exclude_unset=True)
    if "category_id" in update_data and update_data["category_id"] is not None:
        check = db.scalar(
            select(Category).where(
                Category.id == update_data["category_id"],
                Category.user_id == current_user.id,
            )
        )
        if check is None:
            raise HTTPException(status_code=404, detail="Category not found")
    for key, value in update_data.items():
        setattr(transaction, key, value)
    db.commit()
    db.refresh(transaction)
    return transaction


@router.delete("/{tx_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    tx_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    tx = db.scalar(
        select(Transaction).where(
            Transaction.id == tx_id, Transaction.user_id == current_user.id
        )
    )
    if tx is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(tx)
    db.commit()
