import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid

from app.core.logging import get_logger

logger = get_logger(__name__)


class InMemoryDatabase:
    """In-memory database simulation for demonstration"""
    
    def __init__(self):
        self.users: Dict[str, Dict[str, Any]] = {}
        self.resources: Dict[str, Dict[str, Any]] = {}
        self.accesses: Dict[str, Dict[str, Any]] = {}
        self.audit_logs: List[Dict[str, Any]] = []
    
    def generate_id(self) -> str:
        """Generate a unique ID"""
        return str(uuid.uuid4())
    
    def get_timestamp(self) -> datetime:
        """Get current timestamp"""
        return datetime.utcnow()
    
    # User operations
    async def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user"""
        user_id = self.generate_id()
        now = self.get_timestamp()
        
        user = {
            "id": user_id,
            **user_data,
            "created_at": now,
            "updated_at": now
        }
        
        self.users[user_id] = user
        logger.info(f"User created: {user_id}")
        return user
    
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    async def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        for user in self.users.values():
            if user.get("username") == username:
                return user
        return None
    
    async def update_user(self, user_id: str, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update user"""
        if user_id not in self.users:
            return None
        
        user = self.users[user_id]
        user.update(user_data)
        user["updated_at"] = self.get_timestamp()
        
        logger.info(f"User updated: {user_id}")
        return user
    
    async def delete_user(self, user_id: str) -> bool:
        """Delete user"""
        if user_id not in self.users:
            return False
        
        del self.users[user_id]
        logger.info(f"User deleted: {user_id}")
        return True
    
    async def list_users(self, page: int = 1, size: int = 10) -> List[Dict[str, Any]]:
        """List users with pagination"""
        start = (page - 1) * size
        end = start + size
        return list(self.users.values())[start:end]
    
    async def count_users(self) -> int:
        """Count total users"""
        return len(self.users)
    
    # Resource operations
    async def create_resource(self, resource_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new resource"""
        resource_id = self.generate_id()
        now = self.get_timestamp()
        
        resource = {
            "id": resource_id,
            **resource_data,
            "created_at": now,
            "updated_at": now
        }
        
        self.resources[resource_id] = resource
        logger.info(f"Resource created: {resource_id}")
        return resource
    
    async def get_resource(self, resource_id: str) -> Optional[Dict[str, Any]]:
        """Get resource by ID"""
        return self.resources.get(resource_id)
    
    async def update_resource(self, resource_id: str, resource_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update resource"""
        if resource_id not in self.resources:
            return None
        
        resource = self.resources[resource_id]
        resource.update(resource_data)
        resource["updated_at"] = self.get_timestamp()
        
        logger.info(f"Resource updated: {resource_id}")
        return resource
    
    async def delete_resource(self, resource_id: str) -> bool:
        """Delete resource"""
        if resource_id not in self.resources:
            return False
        
        del self.resources[resource_id]
        logger.info(f"Resource deleted: {resource_id}")
        return True
    
    async def list_resources(self, page: int = 1, size: int = 10) -> List[Dict[str, Any]]:
        """List resources with pagination"""
        start = (page - 1) * size
        end = start + size
        return list(self.resources.values())[start:end]
    
    async def count_resources(self) -> int:
        """Count total resources"""
        return len(self.resources)
    
    # Access operations
    async def create_access(self, access_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new access"""
        access_id = self.generate_id()
        now = self.get_timestamp()
        
        access = {
            "id": access_id,
            **access_data,
            "created_at": now,
            "updated_at": now
        }
        
        self.accesses[access_id] = access
        logger.info(f"Access created: {access_id}")
        return access
    
    async def get_access(self, access_id: str) -> Optional[Dict[str, Any]]:
        """Get access by ID"""
        return self.accesses.get(access_id)
    
    async def get_user_accesses(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all accesses for a user"""
        return [access for access in self.accesses.values() if access.get("user_id") == user_id]
    
    async def get_resource_accesses(self, resource_id: str) -> List[Dict[str, Any]]:
        """Get all accesses for a resource"""
        return [access for access in self.accesses.values() if access.get("resource_id") == resource_id]
    
    async def update_access(self, access_id: str, access_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update access"""
        if access_id not in self.accesses:
            return None
        
        access = self.accesses[access_id]
        access.update(access_data)
        access["updated_at"] = self.get_timestamp()
        
        logger.info(f"Access updated: {access_id}")
        return access
    
    async def revoke_access(self, access_id: str, revoked_by: str) -> Optional[Dict[str, Any]]:
        """Revoke access"""
        if access_id not in self.accesses:
            return None
        
        access = self.accesses[access_id]
        access["is_active"] = False
        access["revoked_by"] = revoked_by
        access["updated_at"] = self.get_timestamp()
        
        logger.info(f"Access revoked: {access_id}")
        return access
    
    async def list_accesses(self, page: int = 1, size: int = 10) -> List[Dict[str, Any]]:
        """List accesses with pagination"""
        start = (page - 1) * size
        end = start + size
        return list(self.accesses.values())[start:end]
    
    async def count_accesses(self) -> int:
        """Count total accesses"""
        return len(self.accesses)
    
    # Audit operations
    async def create_audit_log(self, audit_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create audit log entry"""
        audit_id = self.generate_id()
        now = self.get_timestamp()
        
        audit_log = {
            "id": audit_id,
            **audit_data,
            "created_at": now,
            "updated_at": now
        }
        
        self.audit_logs.append(audit_log)
        logger.info(f"Audit log created: {audit_id}")
        return audit_log
    
    async def list_audit_logs(self, page: int = 1, size: int = 10, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List audit logs with pagination and filters"""
        logs = self.audit_logs
        
        if filters:
            if filters.get("action"):
                logs = [log for log in logs if log.get("action") == filters["action"]]
            if filters.get("entity_type"):
                logs = [log for log in logs if log.get("entity_type") == filters["entity_type"]]
            if filters.get("entity_id"):
                logs = [log for log in logs if log.get("entity_id") == filters["entity_id"]]
            if filters.get("user_id"):
                logs = [log for log in logs if log.get("user_id") == filters["user_id"]]
            if filters.get("start_date"):
                logs = [log for log in logs if log.get("created_at") >= filters["start_date"]]
            if filters.get("end_date"):
                logs = [log for log in logs if log.get("created_at") <= filters["end_date"]]
        
        # Sort by created_at descending
        logs.sort(key=lambda x: x.get("created_at", datetime.min), reverse=True)
        
        start = (page - 1) * size
        end = start + size
        return logs[start:end]
    
    async def count_audit_logs(self, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count audit logs with filters"""
        logs = self.audit_logs
        
        if filters:
            if filters.get("action"):
                logs = [log for log in logs if log.get("action") == filters["action"]]
            if filters.get("entity_type"):
                logs = [log for log in logs if log.get("entity_type") == filters["entity_type"]]
            if filters.get("entity_id"):
                logs = [log for log in logs if log.get("entity_id") == filters["entity_id"]]
            if filters.get("user_id"):
                logs = [log for log in logs if log.get("user_id") == filters["user_id"]]
            if filters.get("start_date"):
                logs = [log for log in logs if log.get("created_at") >= filters["start_date"]]
            if filters.get("end_date"):
                logs = [log for log in logs if log.get("created_at") <= filters["end_date"]]
        
        return len(logs)


# Global database instance
db = InMemoryDatabase()
