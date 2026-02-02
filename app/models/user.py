from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr
from .base import BaseSchema


class UserBase(BaseModel):
    """Base user model"""
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    email: EmailStr = Field(..., description="User email address")
    full_name: str = Field(..., min_length=1, max_length=100, description="Full name")
    department: Optional[str] = Field(None, max_length=100, description="Department")
    role: Optional[str] = Field(None, max_length=50, description="Role in organization")
    is_active: bool = Field(True, description="Whether user is active")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")


class UserCreate(UserBase):
    """User creation model"""
    pass


class UserUpdate(BaseModel):
    """User update model"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    role: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None
    phone: Optional[str] = Field(None, max_length=20)


class UserInDB(UserBase, BaseSchema):
    """User model as stored in database"""
    pass


class User(UserInDB):
    """User response model"""
    pass


class UserList(BaseModel):
    """User list response model"""
    users: List[User]
    total: int = Field(..., description="Total number of users")
    page: int = Field(1, description="Current page number")
    size: int = Field(10, description="Page size")
