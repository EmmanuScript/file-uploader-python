"""
Authentication Tests

Tests for signup, login, and authentication flows.
These tests demonstrate expected behavior and usage patterns.
"""
import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.utils.database import db

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Initialize database before each test"""
    db.init_db()
    yield
    # Cleanup after test if needed


def test_signup_creates_user_with_editor_role():
    """
    Test that new user signup automatically assigns 'editor' role.
    This is documented in README under "Default Roles".
    """
    response = client.post("/api/auth/signup", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test123456"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert data["role"] == "editor"  # Default role as per README
    assert "id" in data


def test_first_user_becomes_superuser():
    """
    Test that the first user created becomes a superuser.
    This is documented in README under "Default Roles".
    """
    response = client.post("/api/auth/signup", json={
        "username": "firstuser",
        "email": "first@example.com",
        "password": "First123456"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["role"] == "superuser"  # First user gets superuser


def test_login_returns_jwt_token():
    """Test that login returns a valid JWT token"""
    # Create user first
    client.post("/api/auth/signup", json={
        "username": "logintest",
        "email": "login@example.com",
        "password": "Login123456"
    })
    
    # Login
    response = client.post("/api/auth/login", json={
        "email": "login@example.com",
        "password": "Login123456"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "user" in data
    assert data["user"]["email"] == "login@example.com"


def test_duplicate_email_returns_409():
    """Test that duplicate email returns 409 Conflict"""
    # Create first user
    client.post("/api/auth/signup", json={
        "username": "user1",
        "email": "duplicate@example.com",
        "password": "Test123456"
    })
    
    # Try to create second user with same email
    response = client.post("/api/auth/signup", json={
        "username": "user2",
        "email": "duplicate@example.com",
        "password": "Test123456"
    })
    
    assert response.status_code == 409
    data = response.json()
    assert data["error"]["code"] == "DUPLICATE_RESOURCE"


def test_invalid_password_returns_401():
    """Test that invalid password returns 401 Unauthorized"""
    # Create user
    client.post("/api/auth/signup", json={
        "username": "user",
        "email": "user@example.com",
        "password": "Correct123456"
    })
    
    # Try to login with wrong password
    response = client.post("/api/auth/login", json={
        "email": "user@example.com",
        "password": "Wrong123456"
    })
    
    assert response.status_code == 401
    data = response.json()
    assert data["error"]["code"] == "INVALID_CREDENTIALS"


def test_get_current_user_requires_authentication():
    """Test that /me endpoint requires authentication"""
    response = client.get("/api/auth/me")
    
    assert response.status_code == 401
    data = response.json()
    assert data["error"]["code"] == "AUTHENTICATION_REQUIRED"


def test_get_current_user_with_valid_token():
    """Test that /me endpoint returns user data with valid token"""
    # Create and login user
    client.post("/api/auth/signup", json={
        "username": "metest",
        "email": "me@example.com",
        "password": "Me123456"
    })
    
    login_response = client.post("/api/auth/login", json={
        "email": "me@example.com",
        "password": "Me123456"
    })
    
    token = login_response.json()["access_token"]
    
    # Get current user
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "me@example.com"
    assert data["username"] == "metest"
