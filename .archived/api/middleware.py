"""
Enterprise middleware for user management system

Includes:
- Rate limiting (DoS protection)
- Request logging
- CORS configuration
- Security headers
- Request ID tracking
"""

from fastapi import Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import time
import logging
from typing import Callable
import secrets

# Configure logging
logger = logging.getLogger("orchestrium.middleware")


# Rate limiter configuration
limiter = Limiter(key_func=get_remote_address)


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add unique request ID to each request.
    
    The request ID is:
    - Generated for each request
    - Added to response headers
    - Available in request.state.request_id
    """
    
    async def dispatch(self, request: Request, call_next: Callable):
        request_id = secrets.token_hex(16)
        request.state.request_id = request_id
        
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to log all incoming requests and responses.
    
    Logs:
    - Request method, path, and client IP
    - Response status code
    - Request processing time
    """
    
    async def dispatch(self, request: Request, call_next: Callable):
        start_time = time.time()
        
        # Log request
        request_id = getattr(request.state, "request_id", "unknown")
        client_ip = request.client.host if request.client else "unknown"
        
        logger.info(
            f"Request started: {request.method} {request.url.path} "
            f"from {client_ip} [ID: {request_id}]"
        )
        
        # Process request
        response = await call_next(request)
        
        # Log response
        process_time = (time.time() - start_time) * 1000  # ms
        logger.info(
            f"Request completed: {request.method} {request.url.path} "
            f"status={response.status_code} time={process_time:.2f}ms [ID: {request_id}]"
        )
        
        # Add processing time header
        response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
        
        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add security headers to all responses.
    
    Adds:
    - X-Content-Type-Options: nosniff
    - X-Frame-Options: DENY
    - X-XSS-Protection: 1; mode=block
    - Strict-Transport-Security (HSTS)
    - Content-Security-Policy
    """
    
    async def dispatch(self, request: Request, call_next: Callable):
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        
        return response


def configure_cors(app):
    """
    Configure CORS middleware for the application.
    
    In production, replace '*' with specific allowed origins.
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Replace with specific origins in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time"]
    )


def configure_rate_limiting(app):
    """
    Configure rate limiting for the application.
    
    Default limits:
    - General endpoints: 100 requests per minute
    - Auth endpoints: 5 requests per minute
    - Protected endpoints: 60 requests per minute
    """
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


def configure_middleware(app):
    """
    Configure all middleware for the application.
    
    Usage:
        from src.api.middleware import configure_middleware
        
        app = FastAPI()
        configure_middleware(app)
    """
    # Add middleware in reverse order (last added is executed first)
    
    # 1. CORS (should be first)
    configure_cors(app)
    
    # 2. Security headers
    app.add_middleware(SecurityHeadersMiddleware)
    
    # 3. Request logging
    app.add_middleware(RequestLoggingMiddleware)
    
    # 4. Request ID
    app.add_middleware(RequestIDMiddleware)
    
    # 5. Rate limiting
    configure_rate_limiting(app)
    
    logger.info("All middleware configured successfully")


# Rate limit decorators for different endpoint types
def rate_limit_general():
    """Rate limit for general endpoints: 100 requests per minute"""
    return limiter.limit("100/minute")


def rate_limit_auth():
    """Rate limit for authentication endpoints: 5 requests per minute"""
    return limiter.limit("5/minute")


def rate_limit_protected():
    """Rate limit for protected endpoints: 60 requests per minute"""
    return limiter.limit("60/minute")


def rate_limit_strict():
    """Rate limit for sensitive operations: 10 requests per minute"""
    return limiter.limit("10/minute")
