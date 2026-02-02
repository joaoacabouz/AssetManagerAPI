from typing import List, Optional, Dict, Any
from datetime import datetime

from app.models.user import UserCreate, UserUpdate, User, UserList
from app.models.base import AuditAction
from app.services.database import db
from app.core.logging import get_logger

logger = get_logger(__name__)


class UserService:
    """Service for user management operations"""
    
    @staticmethod
    async def create_user(user_data: UserCreate, created_by: str) -> User:
        """Create a new user"""
        # Check if username already exists
        existing_user = await db.get_user_by_username(user_data.username)
        if existing_user:
            raise ValueError(f"Username '{user_data.username}' already exists")
        
        # Create user
        user_dict = user_data.dict()
        user = await db.create_user(user_dict)
        
        # Create audit log
        await db.create_audit_log({
            "action": AuditAction.CREATE,
            "entity_type": "user",
            "entity_id": user["id"],
            "user_id": created_by,
            "description": f"User '{user_data.username}' created",
            "new_values": user_dict
        })
        
        logger.info(f"User created successfully: {user['id']}")
        return User(**user)
    
    @staticmethod
    async def get_user(user_id: str) -> Optional[User]:
        """Get user by ID"""
        user = await db.get_user(user_id)
        if user:
            return User(**user)
        return None
    
    @staticmethod
    async def get_user_by_username(username: str) -> Optional[User]:
        """Get user by username"""
        user = await db.get_user_by_username(username)
        if user:
            return User(**user)
        return None
    
    @staticmethod
    async def update_user(user_id: str, user_data: UserUpdate, updated_by: str) -> Optional[User]:
        """Update user"""
        # Get existing user
        existing_user = await db.get_user(user_id)
        if not existing_user:
            return None
        
        # Prepare update data
        update_dict = user_data.dict(exclude_unset=True)
        if not update_dict:
            return User(**existing_user)
        
        # Update user
        updated_user = await db.update_user(user_id, update_dict)
        
        # Create audit log
        await db.create_audit_log({
            "action": AuditAction.UPDATE,
            "entity_type": "user",
            "entity_id": user_id,
            "user_id": updated_by,
            "description": f"User '{existing_user['username']}' updated",
            "old_values": {k: existing_user.get(k) for k in update_dict.keys()},
            "new_values": update_dict
        })
        
        logger.info(f"User updated successfully: {user_id}")
        return User(**updated_user)
    
    @staticmethod
    async def delete_user(user_id: str, deleted_by: str) -> bool:
        """Delete user"""
        # Get existing user
        existing_user = await db.get_user(user_id)
        if not existing_user:
            return False
        
        # Delete user
        success = await db.delete_user(user_id)
        
        if success:
            # Create audit log
            await db.create_audit_log({
                "action": AuditAction.DELETE,
                "entity_type": "user",
                "entity_id": user_id,
                "user_id": deleted_by,
                "description": f"User '{existing_user['username']}' deleted",
                "old_values": existing_user
            })
            
            logger.info(f"User deleted successfully: {user_id}")
        
        return success
    
    @staticmethod
    async def list_users(page: int = 1, size: int = 10) -> UserList:
        """List users with pagination"""
        users = await db.list_users(page, size)
        total = await db.count_users()
        
        return UserList(
            users=[User(**user) for user in users],
            total=total,
            page=page,
            size=size
        )
    
    @staticmethod
    async def search_users(query: str, page: int = 1, size: int = 10) -> UserList:
        """Search users by username, email, or full name"""
        all_users = await db.list_users(1, 1000)  # Get all users for search
        
        # Filter users
        filtered_users = []
        query_lower = query.lower()
        
        for user in all_users:
            if (query_lower in user.get("username", "").lower() or
                query_lower in user.get("email", "").lower() or
                query_lower in user.get("full_name", "").lower()):
                filtered_users.append(user)
        
        # Paginate results
        total = len(filtered_users)
        start = (page - 1) * size
        end = start + size
        paginated_users = filtered_users[start:end]
        
        return UserList(
            users=[User(**user) for user in paginated_users],
            total=total,
            page=page,
            size=size
        )
