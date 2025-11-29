"""
Authentication Middleware

Provides JWT-based authentication and role-based access control decorators.
All protected endpoints use the @require_auth decorator with a minimum role.
"""
from functools import wraps
from fastapi import HTTPException, Header, status
from typing import Optional, Callable
import jwt
from datetime import datetime, timedelta

from src.config import settings


def create_access_token(user_id: int, email: str, role: str) -> str:
    """
    Create a JWT access token for authenticated users.
    
    Token includes:
    - user_id: User's database ID
    - email: User's email
    - role: User's role for RBAC
    - exp: Token expiration timestamp
    """
    expire = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    
    payload = {
        "user_id": user_id,
        "email": email,
        "role": role,
        "exp": expire
    }
    
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token


def decode_token(token: str) -> dict:
    """
    Decode and validate a JWT token.
    
    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": {
                    "code": "TOKEN_EXPIRED",
                    "message": "Authentication token has expired"
                }
            }
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": {
                    "code": "INVALID_TOKEN",
                    "message": "Invalid authentication token"
                }
            }
        )


def require_auth(role: str = "viewer"):
    """
    Decorator for protecting endpoints with role-based access control.
    
    Usage:
        @require_auth(role='editor')
        async def create_resource():
            # Only users with 'editor' role or higher can access
            pass
    
    Args:
        role: Minimum role required (viewer, editor, admin, superuser)
    
    Returns:
        Decorated function that enforces authentication and authorization
    
    Raises:
        HTTPException: 401 if not authenticated, 403 if insufficient permissions
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, authorization: Optional[str] = Header(None), **kwargs):
            # Check if authorization header is present
            if not authorization:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail={
                        "error": {
                            "code": "AUTHENTICATION_REQUIRED",
                            "message": "Authentication token is required"
                        }
                    }
                )
            
            # Extract token from "Bearer <token>" format
            try:
                scheme, token = authorization.split()
                if scheme.lower() != "bearer":
                    raise ValueError("Invalid authentication scheme")
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail={
                        "error": {
                            "code": "INVALID_TOKEN_FORMAT",
                            "message": "Token must be in 'Bearer <token>' format"
                        }
                    }
                )
            
            # Decode and validate token
            payload = decode_token(token)
            user_role = payload.get("role")
            
            # Check if user has sufficient permissions
            if not settings.has_permission(user_role, role):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={
                        "error": {
                            "code": "INSUFFICIENT_PERMISSIONS",
                            "message": f"This operation requires '{role}' role or higher. Your role: '{user_role}'"
                        }
                    }
                )
            
            # Add user info to kwargs for use in the endpoint
            kwargs['current_user'] = {
                "id": payload.get("user_id"),
                "email": payload.get("email"),
                "role": user_role
            }
            
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator
