from typing import List, Optional, Dict, Any
from datetime import datetime

from app.models.resource import ResourceCreate, ResourceUpdate, Resource, ResourceList
from app.models.base import AuditAction
from app.services.database import db
from app.core.logging import get_logger

logger = get_logger(__name__)


class ResourceService:
    """Service for resource management operations"""
    
    @staticmethod
    async def create_resource(resource_data: ResourceCreate, created_by: str) -> Resource:
        """Create a new resource"""
        # Create resource
        resource_dict = resource_data.dict()
        resource = await db.create_resource(resource_dict)
        
        # Create audit log
        await db.create_audit_log({
            "action": AuditAction.CREATE,
            "entity_type": "resource",
            "entity_id": resource["id"],
            "user_id": created_by,
            "description": f"Resource '{resource_data.name}' created",
            "new_values": resource_dict
        })
        
        logger.info(f"Resource created successfully: {resource['id']}")
        return Resource(**resource)
    
    @staticmethod
    async def get_resource(resource_id: str) -> Optional[Resource]:
        """Get resource by ID"""
        resource = await db.get_resource(resource_id)
        if resource:
            return Resource(**resource)
        return None
    
    @staticmethod
    async def update_resource(resource_id: str, resource_data: ResourceUpdate, updated_by: str) -> Optional[Resource]:
        """Update resource"""
        # Get existing resource
        existing_resource = await db.get_resource(resource_id)
        if not existing_resource:
            return None
        
        # Prepare update data
        update_dict = resource_data.dict(exclude_unset=True)
        if not update_dict:
            return Resource(**existing_resource)
        
        # Update resource
        updated_resource = await db.update_resource(resource_id, update_dict)
        
        # Create audit log
        await db.create_audit_log({
            "action": AuditAction.UPDATE,
            "entity_type": "resource",
            "entity_id": resource_id,
            "user_id": updated_by,
            "description": f"Resource '{existing_resource['name']}' updated",
            "old_values": {k: existing_resource.get(k) for k in update_dict.keys()},
            "new_values": update_dict
        })
        
        logger.info(f"Resource updated successfully: {resource_id}")
        return Resource(**updated_resource)
    
    @staticmethod
    async def delete_resource(resource_id: str, deleted_by: str) -> bool:
        """Delete resource"""
        # Get existing resource
        existing_resource = await db.get_resource(resource_id)
        if not existing_resource:
            return False
        
        # Delete resource
        success = await db.delete_resource(resource_id)
        
        if success:
            # Create audit log
            await db.create_audit_log({
                "action": AuditAction.DELETE,
                "entity_type": "resource",
                "entity_id": resource_id,
                "user_id": deleted_by,
                "description": f"Resource '{existing_resource['name']}' deleted",
                "old_values": existing_resource
            })
            
            logger.info(f"Resource deleted successfully: {resource_id}")
        
        return success
    
    @staticmethod
    async def list_resources(page: int = 1, size: int = 10) -> ResourceList:
        """List resources with pagination"""
        resources = await db.list_resources(page, size)
        total = await db.count_resources()
        
        return ResourceList(
            resources=[Resource(**resource) for resource in resources],
            total=total,
            page=page,
            size=size
        )
    
    @staticmethod
    async def search_resources(query: str, page: int = 1, size: int = 10) -> ResourceList:
        """Search resources by name, description, or location"""
        all_resources = await db.list_resources(1, 1000)  # Get all resources for search
        
        # Filter resources
        filtered_resources = []
        query_lower = query.lower()
        
        for resource in all_resources:
            if (query_lower in resource.get("name", "").lower() or
                query_lower in resource.get("description", "").lower() or
                query_lower in resource.get("location", "").lower()):
                filtered_resources.append(resource)
        
        # Paginate results
        total = len(filtered_resources)
        start = (page - 1) * size
        end = start + size
        paginated_resources = filtered_resources[start:end]
        
        return ResourceList(
            resources=[Resource(**resource) for resource in paginated_resources],
            total=total,
            page=page,
            size=size
        )
    
    @staticmethod
    async def get_resources_by_type(resource_type: str, page: int = 1, size: int = 10) -> ResourceList:
        """Get resources by type"""
        all_resources = await db.list_resources(1, 1000)  # Get all resources
        
        # Filter by type
        filtered_resources = [
            resource for resource in all_resources 
            if resource.get("resource_type") == resource_type
        ]
        
        # Paginate results
        total = len(filtered_resources)
        start = (page - 1) * size
        end = start + size
        paginated_resources = filtered_resources[start:end]
        
        return ResourceList(
            resources=[Resource(**resource) for resource in paginated_resources],
            total=total,
            page=page,
            size=size
        )
