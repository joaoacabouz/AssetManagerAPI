from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse

from app.models.access import Access, AccessCreate, AccessUpdate, AccessList, AccessSummary, AccessLevel
from app.services.access_service import AccessService
from app.core.security import get_current_api_key
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/", response_model=Access, status_code=status.HTTP_201_CREATED)
async def grant_access(
    access_data: AccessCreate,
    api_key: str = Depends(get_current_api_key)
):
    """Grant access to a user for a resource"""
    try:
        access = await AccessService.grant_access(access_data, api_key)
        logger.info(f"Access granted via API: {access.id}")
        return access
    except ValueError as e:
        logger.warning(f"Access grant failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error granting access: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/{access_id}", response_model=Access)
async def get_access(
    access_id: str,
    api_key: str = Depends(get_current_api_key)
):
    """Get access by ID"""
    access = await AccessService.get_access(access_id)
    if not access:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Access not found"
        )
    return access


@router.put("/{access_id}", response_model=Access)
async def update_access(
    access_id: str,
    access_data: AccessUpdate,
    api_key: str = Depends(get_current_api_key)
):
    """Update access"""
    try:
        access = await AccessService.update_access(access_id, access_data, api_key)
        if not access:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Access not found"
            )
        logger.info(f"Access updated via API: {access_id}")
        return access
    except Exception as e:
        logger.error(f"Unexpected error updating access: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/{access_id}/revoke", response_model=Access)
async def revoke_access(
    access_id: str,
    api_key: str = Depends(get_current_api_key)
):
    """Revoke access"""
    try:
        access = await AccessService.revoke_access(access_id, api_key)
        if not access:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Access not found"
            )
        logger.info(f"Access revoked via API: {access_id}")
        return access
    except Exception as e:
        logger.error(f"Unexpected error revoking access: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/", response_model=AccessList)
async def list_accesses(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    api_key: str = Depends(get_current_api_key)
):
    """List all accesses with pagination"""
    try:
        return await AccessService.list_accesses(page, size)
    except Exception as e:
        logger.error(f"Unexpected error listing accesses: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/user/{user_id}", response_model=AccessList)
async def get_user_accesses(
    user_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    api_key: str = Depends(get_current_api_key)
):
    """Get all accesses for a user"""
    try:
        return await AccessService.get_user_accesses(user_id, page, size)
    except Exception as e:
        logger.error(f"Unexpected error getting user accesses: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/resource/{resource_id}", response_model=AccessList)
async def get_resource_accesses(
    resource_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    api_key: str = Depends(get_current_api_key)
):
    """Get all accesses for a resource"""
    try:
        return await AccessService.get_resource_accesses(resource_id, page, size)
    except Exception as e:
        logger.error(f"Unexpected error getting resource accesses: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/user/{user_id}/summary", response_model=AccessSummary)
async def get_user_access_summary(
    user_id: str,
    api_key: str = Depends(get_current_api_key)
):
    """Get access summary for a user"""
    try:
        return await AccessService.get_user_access_summary(user_id)
    except Exception as e:
        logger.error(f"Unexpected error getting user access summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/resource/{resource_id}/summary", response_model=AccessSummary)
async def get_resource_access_summary(
    resource_id: str,
    api_key: str = Depends(get_current_api_key)
):
    """Get access summary for a resource"""
    try:
        return await AccessService.get_resource_access_summary(resource_id)
    except Exception as e:
        logger.error(f"Unexpected error getting resource access summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/check/{user_id}/{resource_id}")
async def check_user_access(
    user_id: str,
    resource_id: str,
    required_level: AccessLevel = Query(..., description="Required access level"),
    api_key: str = Depends(get_current_api_key)
):
    """Check if user has access to resource with required level"""
    try:
        has_access = await AccessService.check_user_access(user_id, resource_id, required_level)
        return {"has_access": has_access, "required_level": required_level}
    except Exception as e:
        logger.error(f"Unexpected error checking user access: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
