from fastapi import APIRouter

from app.api.v1 import users, resources, accesses, audit

api_router = APIRouter()

# Include all route modules
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(resources.router, prefix="/resources", tags=["resources"])
api_router.include_router(accesses.router, prefix="/accesses", tags=["accesses"])
api_router.include_router(audit.router, prefix="/audit", tags=["audit"])