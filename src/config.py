"""
Application Configuration

This module centralizes all configuration settings for the Task Management API.
Configuration is loaded from environment variables with sensible defaults.
"""
import os
from typing import List
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = os.getenv("APP_NAME", "Task Management API")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./task_api.db")
    
    # Security - JWT Token Configuration
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRATION_HOURS: int = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = os.getenv(
        "CORS_ORIGINS", 
        "http://localhost:3000,http://localhost:8080"
    ).split(",")
    
    # Role Hierarchy Definition
    # Higher number = more permissions
    ROLE_HIERARCHY = {
        "viewer": 1,
        "editor": 2,
        "admin": 3,
        "superuser": 4
    }
    
    # Default role assigned to new users during signup
    DEFAULT_USER_ROLE = "editor"
    
    @classmethod
    def validate_role(cls, role: str) -> bool:
        """Check if a role is valid"""
        return role in cls.ROLE_HIERARCHY
    
    @classmethod
    def has_permission(cls, user_role: str, required_role: str) -> bool:
        """
        Check if user_role has sufficient permissions for required_role.
        Returns True if user_role >= required_role in hierarchy.
        """
        user_level = cls.ROLE_HIERARCHY.get(user_role, 0)
        required_level = cls.ROLE_HIERARCHY.get(required_role, 0)
        return user_level >= required_level


settings = Settings()
