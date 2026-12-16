from fastapi import APIRouter,Depends,HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_,Select
from app.models import User
from app.schemas import UserCreate,UserResponse
from app.security import hash_password
from app.database import get_db

router = APIRouter(prefix="/auth",tags=["auth"])
@router.post("/register",status_code=status.HTTP_201_CREATED,response_model=UserResponse)
def register(user_data: UserCreate,db: Session=Depends(get_db)):
    username=user_data.username.strip()
    email=user_data.email.strip().lower()
    user=db.scalar(Select(User).where(or_(User.username==username,User.email==email)))
    if user is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email or username already registered")
    hashed_password=hash_password(user_data.password)
    new_user = User(username=username,email=email,password_hash=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user