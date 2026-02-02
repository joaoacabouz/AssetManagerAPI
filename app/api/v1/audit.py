from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse

from app.models.audit import AuditLog, AuditLogList, AuditLogFilter, AuditAction
from app.services.audit_service import AuditService
from app.core.security import get_current_api_key
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/", response_model=AuditLogList)
async def get_audit_logs(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    action: Optional[AuditAction] = Query(None, description="Filter by action"),
    entity_type: Optional[str] = Query(None, description="Filter by entity type"),
    entity_id: Optional[str] = Query(None, description="Filter by entity ID"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    start_date: Optional[datetime] = Query(None, description="Filter by start date"),
    end_date: Optional[datetime] = Query(None, description="Filter by end date"),
    api_key: str = Depends(get_current_api_key)
):
    """Get audit logs with pagination and filters"""
    try:
        filters = AuditLogFilter(
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        return await AuditService.get_audit_logs(page, size, filters)
    except Exception as e:
        logger.error(f"Unexpected error getting audit logs: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/entity/{entity_type}/{entity_id}", response_model=AuditLogList)
async def get_entity_history(
    entity_type: str,
    entity_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    api_key: str = Depends(get_current_api_key)
):
    """Get audit history for a specific entity"""
    try:
        return await AuditService.get_entity_history(entity_type, entity_id, page, size)
    except Exception as e:
        logger.error(f"Unexpected error getting entity history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/user/{user_id}", response_model=AuditLogList)
async def get_user_activity(
    user_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    api_key: str = Depends(get_current_api_key)
):
    """Get activity logs for a specific user"""
    try:
        return await AuditService.get_user_activity(user_id, page, size)
    except Exception as e:
        logger.error(f"Unexpected error getting user activity: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/recent", response_model=AuditLogList)
async def get_recent_activity(
    limit: int = Query(50, ge=1, le=100, description="Number of recent activities to return"),
    api_key: str = Depends(get_current_api_key)
):
    """Get recent activity"""
    try:
        return await AuditService.get_recent_activity(limit)
    except Exception as e:
        logger.error(f"Unexpected error getting recent activity: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/statistics")
async def get_audit_statistics(
    api_key: str = Depends(get_current_api_key)
):
    """Get audit statistics"""
    try:
        return await AuditService.get_audit_statistics()
    except Exception as e:
        logger.error(f"Unexpected error getting audit statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/date-range", response_model=AuditLogList)
async def get_activity_by_date_range(
    start_date: datetime = Query(..., description="Start date"),
    end_date: datetime = Query(..., description="End date"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    api_key: str = Depends(get_current_api_key)
):
    """Get activity logs within a date range"""
    try:
        if start_date >= end_date:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Start date must be before end date"
            )
        
        return await AuditService.get_activity_by_date_range(start_date, end_date, page, size)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting activity by date range: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
