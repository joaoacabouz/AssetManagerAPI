from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse

from app.models.user import User, UserCreate, UserUpdate, UserList
from app.services.user_service import UserService
from app.core.security import get_current_api_key
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    api_key: str = Depends(get_current_api_key)
):
    """Create a new user"""
    try:
        user = await UserService.create_user(user_data, api_key)
        logger.info(f"User created via API: {user.id}")
        return user
    except ValueError as e:
        logger.warning(f"User creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error creating user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/{user_id}", response_model=User)
async def get_user(
    user_id: str,
    api_key: str = Depends(get_current_api_key)
):
    """Get user by ID"""
    user = await UserService.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.get("/username/{username}", response_model=User)
async def get_user_by_username(
    username: str,
    api_key: str = Depends(get_current_api_key)
):
    """Get user by username"""
    user = await UserService.get_user_by_username(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.put("/{user_id}", response_model=User)
async def update_user(
    user_id: str,
    user_data: UserUpdate,
    api_key: str = Depends(get_current_api_key)
):
    """Update user"""
    try:
        user = await UserService.update_user(user_id, user_data, api_key)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        logger.info(f"User updated via API: {user_id}")
        return user
    except Exception as e:
        logger.error(f"Unexpected error updating user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    api_key: str = Depends(get_current_api_key)
):
    """Delete user"""
    success = await UserService.delete_user(user_id, api_key)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    logger.info(f"User deleted via API: {user_id}")
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/", response_model=UserList)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    search: Optional[str] = Query(None, description="Search query"),
    api_key: str = Depends(get_current_api_key)
):
    """List users with pagination and optional search"""
    try:
        if search:
            return await UserService.search_users(search, page, size)
        else:
            return await UserService.list_users(page, size)
    except Exception as e:
        logger.error(f"Unexpected error listing users: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
