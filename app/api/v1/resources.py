from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse

from app.models.resource import Resource, ResourceCreate, ResourceUpdate, ResourceList, ResourceType
from app.services.resource_service import ResourceService
from app.core.security import get_current_api_key
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/", response_model=Resource, status_code=status.HTTP_201_CREATED)
async def create_resource(
    resource_data: ResourceCreate,
    api_key: str = Depends(get_current_api_key)
):
    """Create a new resource"""
    try:
        resource = await ResourceService.create_resource(resource_data, api_key)
        logger.info(f"Resource created via API: {resource.id}")
        return resource
    except Exception as e:
        logger.error(f"Unexpected error creating resource: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/{resource_id}", response_model=Resource)
async def get_resource(
    resource_id: str,
    api_key: str = Depends(get_current_api_key)
):
    """Get resource by ID"""
    resource = await ResourceService.get_resource(resource_id)
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )
    return resource


@router.put("/{resource_id}", response_model=Resource)
async def update_resource(
    resource_id: str,
    resource_data: ResourceUpdate,
    api_key: str = Depends(get_current_api_key)
):
    """Update resource"""
    try:
        resource = await ResourceService.update_resource(resource_id, resource_data, api_key)
        if not resource:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resource not found"
            )
        logger.info(f"Resource updated via API: {resource_id}")
        return resource
    except Exception as e:
        logger.error(f"Unexpected error updating resource: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.delete("/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resource(
    resource_id: str,
    api_key: str = Depends(get_current_api_key)
):
    """Delete resource"""
    success = await ResourceService.delete_resource(resource_id, api_key)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found"
        )
    logger.info(f"Resource deleted via API: {resource_id}")
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=ResourceList)
async def list_resources(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    search: Optional[str] = Query(None, description="Search query"),
    resource_type: Optional[ResourceType] = Query(None, description="Filter by resource type"),
    api_key: str = Depends(get_current_api_key)
):
    """List resources with pagination, optional search and type filter"""
    try:
        if search:
            return await ResourceService.search_resources(search, page, size)
        elif resource_type:
            return await ResourceService.get_resources_by_type(resource_type.value, page, size)
        else:
            return await ResourceService.list_resources(page, size)
    except Exception as e:
        logger.error(f"Unexpected error listing resources: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
