from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


class BaseSchema(BaseModel):
    """Base schema with common fields"""
    id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True


class AuditAction(str, Enum):
    """Audit action types"""
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    ACCESS_GRANTED = "ACCESS_GRANTED"
    ACCESS_REVOKED = "ACCESS_REVOKED"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"


class ResourceType(str, Enum):
    """Resource types"""
    SYSTEM = "SYSTEM"
    SERVICE = "SERVICE"
    SERVER = "SERVER"
    APPLICATION = "APPLICATION"
    DATABASE = "DATABASE"
    API = "API"
    OTHER = "OTHER"


class AccessLevel(str, Enum):
    """Access levels"""
    READ = "READ"
    WRITE = "WRITE"
    ADMIN = "ADMIN"
    FULL = "FULL"
