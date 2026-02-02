from typing import List, Optional, Dict, Any
from datetime import datetime

from app.models.audit import AuditLogCreate, AuditLog, AuditLogList, AuditLogFilter
from app.services.database import db
from app.core.logging import get_logger

logger = get_logger(__name__)


class AuditService:
    """Service for audit log operations"""
    
    @staticmethod
    async def create_audit_log(audit_data: AuditLogCreate) -> AuditLog:
        """Create an audit log entry"""
        audit_dict = audit_data.dict()
        audit = await db.create_audit_log(audit_dict)
        
        logger.info(f"Audit log created: {audit['id']}")
        return AuditLog(**audit)
    
    @staticmethod
    async def get_audit_logs(page: int = 1, size: int = 10, filters: Optional[AuditLogFilter] = None) -> AuditLogList:
        """Get audit logs with pagination and filters"""
        filter_dict = filters.dict(exclude_unset=True) if filters else None
        logs = await db.list_audit_logs(page, size, filter_dict)
        total = await db.count_audit_logs(filter_dict)
        
        return AuditLogList(
            logs=[AuditLog(**log) for log in logs],
            total=total,
            page=page,
            size=size
        )
    
    @staticmethod
    async def get_entity_history(entity_type: str, entity_id: str, page: int = 1, size: int = 10) -> AuditLogList:
        """Get audit history for a specific entity"""
        filters = AuditLogFilter(
            entity_type=entity_type,
            entity_id=entity_id
        )
        
        return await AuditService.get_audit_logs(page, size, filters)
    
    @staticmethod
    async def get_user_activity(user_id: str, page: int = 1, size: int = 10) -> AuditLogList:
        """Get activity logs for a specific user"""
        filters = AuditLogFilter(user_id=user_id)
        
        return await AuditService.get_audit_logs(page, size, filters)
    
    @staticmethod
    async def get_activity_by_date_range(start_date: datetime, end_date: datetime, page: int = 1, size: int = 10) -> AuditLogList:
        """Get activity logs within a date range"""
        filters = AuditLogFilter(
            start_date=start_date,
            end_date=end_date
        )
        
        return await AuditService.get_audit_logs(page, size, filters)
    
    @staticmethod
    async def get_recent_activity(limit: int = 50) -> AuditLogList:
        """Get recent activity"""
        logs = await db.list_audit_logs(1, limit)
        
        return AuditLogList(
            logs=[AuditLog(**log) for log in logs],
            total=len(logs),
            page=1,
            size=limit
        )
    
    @staticmethod
    async def get_audit_statistics() -> Dict[str, Any]:
        """Get audit statistics"""
        all_logs = await db.list_audit_logs(1, 10000)  # Get all logs for statistics
        
        # Count by action
        action_counts = {}
        for log in all_logs:
            action = log.get("action", "UNKNOWN")
            action_counts[action] = action_counts.get(action, 0) + 1
        
        # Count by entity type
        entity_counts = {}
        for log in all_logs:
            entity_type = log.get("entity_type", "unknown")
            entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1
        
        # Count by user
        user_counts = {}
        for log in all_logs:
            user_id = log.get("user_id", "unknown")
            user_counts[user_id] = user_counts.get(user_id, 0) + 1
        
        # Recent activity (last 24 hours)
        now = datetime.utcnow()
        yesterday = now.replace(hour=0, minute=0, second=0, microsecond=0)
        recent_logs = [
            log for log in all_logs 
            if log.get("created_at") and log["created_at"] >= yesterday
        ]
        
        return {
            "total_logs": len(all_logs),
            "recent_activity_24h": len(recent_logs),
            "action_distribution": action_counts,
            "entity_type_distribution": entity_counts,
            "top_active_users": dict(sorted(user_counts.items(), key=lambda x: x[1], reverse=True)[:10])
        }
