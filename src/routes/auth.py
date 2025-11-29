"""
Authentication Routes

Handles user authentication including signup, login, and token management.
New users are automatically assigned the 'editor' role as per README.
"""
from fastapi import APIRouter, HTTPException, status
from src.models.user import UserCreate, UserLogin, UserResponse
from src.utils.database import db, hash_password, verify_password
from src.middleware.auth import create_access_token, require_auth
from src.config import settings

router = APIRouter()


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(user: UserCreate):
    """
    Create a new user account.
    
    - Public endpoint (no authentication required)
    - Automatically assigns 'editor' role to new users (as documented in README)
    - First user created becomes 'superuser'
    - Validates email uniqueness and password strength
    
    Returns:
        Created user information (excluding password)
    """
    # Check if email already exists
    existing_user = db.execute_query(
        "SELECT id FROM users WHERE email = ?",
        (user.email,)
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": {
                    "code": "DUPLICATE_RESOURCE",
                    "message": "Email already registered"
                }
            }
        )
    
    # Check if username already exists
    existing_username = db.execute_query(
        "SELECT id FROM users WHERE username = ?",
        (user.username,)
    )
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": {
                    "code": "DUPLICATE_RESOURCE",
                    "message": "Username already taken"
                }
            }
        )
    
    # Hash password
    password_hash = hash_password(user.password)
    
    # Check if this is the first user (becomes superuser)
    user_count = db.execute_query("SELECT COUNT(*) as count FROM users")[0]['count']
    role = "superuser" if user_count == 0 else settings.DEFAULT_USER_ROLE
    
    # Insert new user
    user_id = db.execute_write(
        """
        INSERT INTO users (username, email, password_hash, role)
        VALUES (?, ?, ?, ?)
        """,
        (user.username, user.email, password_hash, role)
    )
    
    # Fetch and return created user
    created_user = db.execute_query(
        "SELECT id, username, email, role, created_at, updated_at FROM users WHERE id = ?",
        (user_id,)
    )[0]
    
    return created_user


@router.post("/login")
async def login(credentials: UserLogin):
    """
    Authenticate user and return JWT token.
    
    - Public endpoint (no authentication required)
    - Returns JWT token valid for 24 hours (configurable via JWT_EXPIRATION_HOURS)
    - Token includes user_id, email, and role for RBAC
    
    Returns:
        access_token: JWT token for authentication
        token_type: Always "bearer"
        user: User information
    """
    # Find user by email
    users = db.execute_query(
        "SELECT id, username, email, password_hash, role, created_at, updated_at FROM users WHERE email = ?",
        (credentials.email,)
    )
    
    if not users:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": {
                    "code": "INVALID_CREDENTIALS",
                    "message": "Invalid email or password"
                }
            }
        )
    
    user = users[0]
    
    # Verify password
    if not verify_password(credentials.password, user['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "error": {
                    "code": "INVALID_CREDENTIALS",
                    "message": "Invalid email or password"
                }
            }
        )
    
    # Create access token
    access_token = create_access_token(
        user_id=user['id'],
        email=user['email'],
        role=user['role']
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user['id'],
            "username": user['username'],
            "email": user['email'],
            "role": user['role']
        }
    }


@router.get("/me", response_model=UserResponse)
@require_auth(role="viewer")
async def get_current_user(current_user: dict):
    """
    Get current authenticated user information.
    
    - Requires authentication (viewer role or higher)
    - Returns user profile data
    
    Returns:
        Current user information
    """
    user = db.execute_query(
        "SELECT id, username, email, role, created_at, updated_at FROM users WHERE id = ?",
        (current_user['id'],)
    )[0]
    
    return user


@router.post("/logout")
@require_auth(role="viewer")
async def logout(current_user: dict):
    """
    Logout current user.
    
    - Requires authentication (viewer role or higher)
    - Note: JWT tokens remain valid until expiration (stateless)
    - Client should discard the token
    
    Returns:
        Success message
    """
    return {
        "message": "Successfully logged out",
        "note": "Token will remain valid until expiration. Please discard the token on client side."
    }
