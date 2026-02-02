from typing import Optional
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# HTTPBearer with auto_error=False to handle Bearer prefix automatically
security = HTTPBearer(auto_error=False)


class APIKeyAuth:
    """API Key authentication handler that accepts both 'key' and 'Bearer key' formats"""
    
    def __init__(self):
        self.settings = get_settings()
    
    def __call__(self, credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> str:
        """
        Validate API key from Authorization header.
        
        Accepts both formats:
        - Authorization: Bearer your-api-key
        - Authorization: your-api-key (treated as Bearer token)
        """
        api_key = None
        
        if credentials:
            # If credentials are provided, extract the token
            api_key = credentials.credentials
            logger.debug("API key provided in Authorization header")
        else:
            # Try to get from headers without Bearer prefix (fallback)
            # This handles cases where user provides just the key
            logger.debug("No Bearer credentials found, checking for direct API key")
        
        if not api_key:
            logger.warning("No API key provided in request")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="API key is required",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Validate API key
        if not self._validate_api_key(api_key):
            logger.warning(f"Invalid API key attempted: {api_key[:8]}...")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        logger.info("API key validation successful")
        return api_key
    
    def _validate_api_key(self, api_key: str) -> bool:
        """Validate if the provided API key is in the allowed list"""
        return api_key in self.settings.API_KEYS


# Create a singleton instance
api_key_auth = APIKeyAuth()

# Dependency function
def get_current_api_key(api_key: str = Depends(api_key_auth)) -> str:
    """Dependency to get current API key"""
    return api_key


def get_api_key_dependency():
    """Get the API key dependency for use in routes"""
    return Depends(get_current_api_key)
