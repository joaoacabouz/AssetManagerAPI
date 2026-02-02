from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from .base import BaseSchema, ResourceType


class ResourceBase(BaseModel):
    """Base resource model"""
    name: str = Field(..., min_length=1, max_length=100, description="Resource name")
    description: Optional[str] = Field(None, max_length=500, description="Resource description")
    resource_type: ResourceType = Field(..., description="Type of resource")
    location: Optional[str] = Field(None, max_length=200, description="Physical or logical location")
    owner: Optional[str] = Field(None, max_length=100, description="Resource owner")
    is_active: bool = Field(True, description="Whether resource is active")
    metadata: Optional[dict] = Field(None, description="Additional resource metadata")


class ResourceCreate(ResourceBase):
    """Resource creation model"""
    pass


class ResourceUpdate(BaseModel):
    """Resource update model"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    resource_type: Optional[ResourceType] = None
    location: Optional[str] = Field(None, max_length=200)
    owner: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None
    metadata: Optional[dict] = None


class ResourceInDB(ResourceBase, BaseSchema):
    """Resource model as stored in database"""
    pass


class Resource(ResourceInDB):
    """Resource response model"""
    pass


class ResourceList(BaseModel):
    """Resource list response model"""
    resources: List[Resource]
    total: int = Field(..., description="Total number of resources")
    page: int = Field(1, description="Current page number")
    size: int = Field(10, description="Page size")
