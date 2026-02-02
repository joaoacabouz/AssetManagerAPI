from typing import List, Optional, Dict, Any
from datetime import datetime

from app.models.access import AccessCreate, AccessUpdate, Access, AccessList, AccessSummary
from app.models.base import AuditAction, AccessLevel
from app.services.database import db
from app.core.logging import get_logger

logger = get_logger(__name__)


class AccessService:
    """Service for access management operations"""
    
    @staticmethod
    async def grant_access(access_data: AccessCreate, granted_by: str) -> Access:
        """Grant access to a user for a resource"""
        # Validate user exists
        user = await db.get_user(access_data.user_id)
        if not user:
            raise ValueError(f"User with ID '{access_data.user_id}' not found")
        
        # Validate resource exists
        resource = await db.get_resource(access_data.resource_id)
        if not resource:
            raise ValueError(f"Resource with ID '{access_data.resource_id}' not found")
        
        # Check if access already exists
        existing_accesses = await db.get_user_accesses(access_data.user_id)
        for access in existing_accesses:
            if (access.get("resource_id") == access_data.resource_id and 
                access.get("is_active", True)):
                raise ValueError(f"User already has active access to this resource")
        
        # Create access
        access_dict = access_data.dict()
        access_dict["granted_by"] = granted_by
        access = await db.create_access(access_dict)
        
        # Create audit log
        await db.create_audit_log({
            "action": AuditAction.ACCESS_GRANTED,
            "entity_type": "access",
            "entity_id": access["id"],
            "user_id": granted_by,
            "description": f"Access granted to user '{user['username']}' for resource '{resource['name']}'",
            "new_values": access_dict
        })
        
        logger.info(f"Access granted successfully: {access['id']}")
        return Access(**access)
    
    @staticmethod
    async def get_access(access_id: str) -> Optional[Access]:
        """Get access by ID"""
        access = await db.get_access(access_id)
        if access:
            return Access(**access)
        return None
    
    @staticmethod
    async def update_access(access_id: str, access_data: AccessUpdate, updated_by: str) -> Optional[Access]:
        """Update access"""
        # Get existing access
        existing_access = await db.get_access(access_id)
        if not existing_access:
            return None
        
        # Prepare update data
        update_dict = access_data.dict(exclude_unset=True)
        if not update_dict:
            return Access(**existing_access)
        
        # Update access
        updated_access = await db.update_access(access_id, update_dict)
        
        # Create audit log
        await db.create_audit_log({
            "action": AuditAction.UPDATE,
            "entity_type": "access",
            "entity_id": access_id,
            "user_id": updated_by,
            "description": f"Access '{access_id}' updated",
            "old_values": {k: existing_access.get(k) for k in update_dict.keys()},
            "new_values": update_dict
        })
        
        logger.info(f"Access updated successfully: {access_id}")
        return Access(**updated_access)
    
    @staticmethod
    async def revoke_access(access_id: str, revoked_by: str) -> Optional[Access]:
        """Revoke access"""
        # Get existing access
        existing_access = await db.get_access(access_id)
        if not existing_access:
            return None
        
        # Revoke access
        revoked_access = await db.revoke_access(access_id, revoked_by)
        
        if revoked_access:
            # Get user and resource for audit log
            user = await db.get_user(existing_access["user_id"])
            resource = await db.get_resource(existing_access["resource_id"])
            
            # Create audit log
            await db.create_audit_log({
                "action": AuditAction.ACCESS_REVOKED,
                "entity_type": "access",
                "entity_id": access_id,
                "user_id": revoked_by,
                "description": f"Access revoked for user '{user['username']}' to resource '{resource['name']}'",
                "old_values": existing_access
            })
            
            logger.info(f"Access revoked successfully: {access_id}")
            return Access(**revoked_access)
        
        return None
    
    @staticmethod
    async def list_accesses(page: int = 1, size: int = 10) -> AccessList:
        """List all accesses with pagination"""
        accesses = await db.list_accesses(page, size)
        total = await db.count_accesses()
        
        return AccessList(
            accesses=[Access(**access) for access in accesses],
            total=total,
            page=page,
            size=size
        )
    
    @staticmethod
    async def get_user_accesses(user_id: str, page: int = 1, size: int = 10) -> AccessList:
        """Get all accesses for a user"""
        accesses = await db.get_user_accesses(user_id)
        
        # Sort by created_at descending
        accesses.sort(key=lambda x: x.get("created_at", datetime.min), reverse=True)
        
        # Paginate
        total = len(accesses)
        start = (page - 1) * size
        end = start + size
        paginated_accesses = accesses[start:end]
        
        return AccessList(
            accesses=[Access(**access) for access in paginated_accesses],
            total=total,
            page=page,
            size=size
        )
    
    @staticmethod
    async def get_resource_accesses(resource_id: str, page: int = 1, size: int = 10) -> AccessList:
        """Get all accesses for a resource"""
        accesses = await db.get_resource_accesses(resource_id)
        
        # Sort by created_at descending
        accesses.sort(key=lambda x: x.get("created_at", datetime.min), reverse=True)
        
        # Paginate
        total = len(accesses)
        start = (page - 1) * size
        end = start + size
        paginated_accesses = accesses[start:end]
        
        return AccessList(
            accesses=[Access(**access) for access in paginated_accesses],
            total=total,
            page=page,
            size=size
        )
    
    @staticmethod
    async def get_user_access_summary(user_id: str) -> AccessSummary:
        """Get access summary for a user"""
        accesses = await db.get_user_accesses(user_id)
        
        total_accesses = len(accesses)
        active_accesses = len([a for a in accesses if a.get("is_active", True)])
        expired_accesses = total_accesses - active_accesses
        
        # Get unique access levels
        access_levels = list(set(
            AccessLevel(a.get("access_level")) 
            for a in accesses 
            if a.get("access_level")
        ))
        
        return AccessSummary(
            user_id=user_id,
            total_accesses=total_accesses,
            active_accesses=active_accesses,
            expired_accesses=expired_accesses,
            access_levels=access_levels
        )
    
    @staticmethod
    async def get_resource_access_summary(resource_id: str) -> AccessSummary:
        """Get access summary for a resource"""
        accesses = await db.get_resource_accesses(resource_id)
        
        total_accesses = len(accesses)
        active_accesses = len([a for a in accesses if a.get("is_active", True)])
        expired_accesses = total_accesses - active_accesses
        
        # Get unique access levels
        access_levels = list(set(
            AccessLevel(a.get("access_level")) 
            for a in accesses 
            if a.get("access_level")
        ))
        
        return AccessSummary(
            resource_id=resource_id,
            total_accesses=total_accesses,
            active_accesses=active_accesses,
            expired_accesses=expired_accesses,
            access_levels=access_levels
        )
    
    @staticmethod
    async def check_user_access(user_id: str, resource_id: str, required_level: AccessLevel) -> bool:
        """Check if user has access to resource with required level"""
        accesses = await db.get_user_accesses(user_id)
        
        # Define access level hierarchy
        level_hierarchy = {
            AccessLevel.READ: 1,
            AccessLevel.WRITE: 2,
            AccessLevel.ADMIN: 3,
            AccessLevel.FULL: 4
        }
        
        required_level_value = level_hierarchy.get(required_level, 0)
        
        for access in accesses:
            if (access.get("resource_id") == resource_id and 
                access.get("is_active", True)):
                
                access_level = AccessLevel(access.get("access_level"))
                access_level_value = level_hierarchy.get(access_level, 0)
                
                # Check if access has expired
                expires_at = access.get("expires_at")
                if expires_at and expires_at < datetime.utcnow():
                    continue
                
                if access_level_value >= required_level_value:
                    return True
        
        return False
