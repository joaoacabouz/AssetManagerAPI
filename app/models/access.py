from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from .base import BaseSchema, AccessLevel


class AccessBase(BaseModel):
    """Base access model"""
    user_id: str = Field(..., description="User ID")
    resource_id: str = Field(..., description="Resource ID")
    access_level: AccessLevel = Field(..., description="Access level")
    reason: Optional[str] = Field(None, max_length=500, description="Reason for access")
    expires_at: Optional[datetime] = Field(None, description="Access expiration time")
    is_active: bool = Field(True, description="Whether access is active")


class AccessCreate(AccessBase):
    """Access creation model"""
    pass


class AccessUpdate(BaseModel):
    """Access update model"""
    access_level: Optional[AccessLevel] = None
    reason: Optional[str] = Field(None, max_length=500)
    expires_at: Optional[datetime] = None
    is_active: Optional[bool] = None


class AccessInDB(AccessBase, BaseSchema):
    """Access model as stored in database"""
    granted_by: Optional[str] = Field(None, description="Who granted the access")
    revoked_by: Optional[str] = Field(None, description="Who revoked the access")


class Access(AccessInDB):
    """Access response model"""
    pass


class AccessList(BaseModel):
    """Access list response model"""
    accesses: List[Access]
    total: int = Field(..., description="Total number of accesses")
    page: int = Field(1, description="Current page number")
    size: int = Field(10, description="Page size")


class AccessSummary(BaseModel):
    """Access summary for a user or resource"""
    user_id: Optional[str] = None
    resource_id: Optional[str] = None
    total_accesses: int
    active_accesses: int
    expired_accesses: int
    access_levels: List[AccessLevel]
