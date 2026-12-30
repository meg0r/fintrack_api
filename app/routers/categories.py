from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Category, User
from app.schemas import CategoryCreate, CategoryResponse

router = APIRouter(tags=["categories"], prefix="/categories")


@router.get("/", response_model=List[CategoryResponse])
def get_categories(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    categories = db.scalars(
        select(Category).where(Category.user_id == current_user.id)
    ).all()
    return categories


@router.post("/", status_code=201, response_model=CategoryResponse)
def post_categories(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_category = Category(
        name=category_data.name.strip(),
        type=category_data.type,
        user_id=current_user.id,
    )
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category


@router.delete("/{category_id}", status_code=204)
def delete_categories(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    category = db.scalars(
        select(Category).where(
            Category.id == category_id, Category.user_id == current_user.id
        )
    ).first()
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    db.delete(category)
    db.commit()
    return
