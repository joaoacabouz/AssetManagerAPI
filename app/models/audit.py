from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from .base import BaseSchema, AuditAction


class AuditLogBase(BaseModel):
    """Base audit log model"""
    action: AuditAction = Field(..., description="Action performed")
    entity_type: str = Field(..., description="Type of entity affected")
    entity_id: Optional[str] = Field(None, description="ID of entity affected")
    user_id: str = Field(..., description="User who performed the action")
    description: Optional[str] = Field(None, max_length=1000, description="Action description")
    ip_address: Optional[str] = Field(None, max_length=45, description="IP address of request")
    user_agent: Optional[str] = Field(None, max_length=500, description="User agent")
    old_values: Optional[Dict[str, Any]] = Field(None, description="Previous values")
    new_values: Optional[Dict[str, Any]] = Field(None, description="New values")


class AuditLogCreate(AuditLogBase):
    """Audit log creation model"""
    pass


class AuditLogInDB(AuditLogBase, BaseSchema):
    """Audit log model as stored in database"""
    pass


class AuditLog(AuditLogInDB):
    """Audit log response model"""
    pass


class AuditLogList(BaseModel):
    """Audit log list response model"""
    logs: List[AuditLog]
    total: int = Field(..., description="Total number of logs")
    page: int = Field(1, description="Current page number")
    size: int = Field(10, description="Page size")


class AuditLogFilter(BaseModel):
    """Audit log filter parameters"""
    action: Optional[AuditAction] = None
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    user_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    ip_address: Optional[str] = None
