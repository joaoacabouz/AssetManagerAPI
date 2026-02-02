import time
from typing import Dict, Optional
from collections import defaultdict
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class InMemoryRateLimiter:
    """In-memory rate limiter using sliding window algorithm"""
    
    def __init__(self, requests: int, window: int):
        self.requests = requests
        self.window = window
        self.clients: Dict[str, list] = defaultdict(list)
    
    def is_allowed(self, client_id: str) -> bool:
        """Check if client is allowed to make a request"""
        now = time.time()
        
        # Clean old requests
        self.clients[client_id] = [
            req_time for req_time in self.clients[client_id]
            if now - req_time < self.window
        ]
        
        # Check if under limit
        if len(self.clients[client_id]) >= self.requests:
            return False
        
        # Add current request
        self.clients[client_id].append(now)
        return True
    
    def get_reset_time(self, client_id: str) -> int:
        """Get time when rate limit resets"""
        if not self.clients[client_id]:
            return 0
        
        oldest_request = min(self.clients[client_id])
        return int(oldest_request + self.window)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware"""
    
    def __init__(self, app):
        super().__init__(app)
        self.settings = get_settings()
        self.rate_limiter = InMemoryRateLimiter(
            requests=self.settings.RATE_LIMIT_REQUESTS,
            window=self.settings.RATE_LIMIT_WINDOW
        )
    
    async def dispatch(self, request: Request, call_next):
        """Process request through rate limiting"""
        # Get client identifier
        client_id = self._get_client_id(request)
        
        # Check rate limit
        if not self.rate_limiter.is_allowed(client_id):
            reset_time = self.rate_limiter.get_reset_time(client_id)
            
            logger.warning(
                f"Rate limit exceeded for client: {client_id}",
                extra={
                    "client_id": client_id,
                    "path": str(request.url),
                    "method": request.method,
                    "reset_time": reset_time
                }
            )
            
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
                headers={
                    "Retry-After": str(reset_time),
                    "X-RateLimit-Limit": str(self.settings.RATE_LIMIT_REQUESTS),
                    "X-RateLimit-Window": str(self.settings.RATE_LIMIT_WINDOW),
                    "X-RateLimit-Reset": str(reset_time)
                }
            )
        
        # Add rate limit headers to response
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(self.settings.RATE_LIMIT_REQUESTS)
        response.headers["X-RateLimit-Window"] = str(self.settings.RATE_LIMIT_WINDOW)
        
        logger.debug(
            f"Request allowed for client: {client_id}",
            extra={
                "client_id": client_id,
                "path": str(request.url),
                "method": request.method
            }
        )
        
        return response
    
    def _get_client_id(self, request: Request) -> str:
        """Get client identifier for rate limiting"""
        # Try to get API key from Authorization header
        auth_header = request.headers.get("Authorization")
        if auth_header:
            # Extract the actual key (handle both "Bearer key" and "key" formats)
            if auth_header.startswith("Bearer "):
                return f"api_key:{auth_header[7:]}"
            else:
                return f"api_key:{auth_header}"
        
        # Fallback to IP address
        client_ip = request.client.host if request.client else "unknown"
        return f"ip:{client_ip}"
