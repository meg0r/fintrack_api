from datetime import datetime
from pydantic import EmailStr, Field, BaseModel, ConfigDict
from typing import Literal

class UserCreate(BaseModel):
    username: str = Field(...,min_length=3,max_length=50)
    email: EmailStr
    password: str = Field(...,min_length=6,max_length=100)

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class CategoryCreate(BaseModel):
    name: str = Field(...,min_length=1,max_length=100)
    type: Literal["income","expense"]

class CategoryResponse(BaseModel):
    id: int
    name: str
    type: str
    model_config = ConfigDict(from_attributes=True)