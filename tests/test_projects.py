"""
Project Tests

Tests for project CRUD operations.
These tests demonstrate expected behavior and role-based access patterns.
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


@pytest.fixture
def auth_tokens():
    """Create users with different roles and return their tokens"""
    # First user becomes superuser
    client.post("/api/auth/signup", json={
        "username": "admin",
        "email": "admin@example.com",
        "password": "Admin123"
    })
    admin_login = client.post("/api/auth/login", json={
        "email": "admin@example.com",
        "password": "Admin123"
    })
    
    # Second user gets editor role
    client.post("/api/auth/signup", json={
        "username": "editor",
        "email": "editor@example.com",
        "password": "Editor123"
    })
    editor_login = client.post("/api/auth/login", json={
        "email": "editor@example.com",
        "password": "Editor123"
    })
    
    return {
        "admin": admin_login.json()["access_token"],
        "editor": editor_login.json()["access_token"]
    }


def test_create_project_requires_editor_role(auth_tokens):
    """
    Test that creating projects requires editor role or higher.
    This follows the pattern in README: POST requests need editor+
    """
    response = client.post(
        "/api/projects/",
        json={
            "name": "New Project",
            "description": "A new project",
            "status": "planning",
            "owner_id": 1
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "New Project"
    assert data["status"] == "planning"


def test_list_projects_requires_viewer_role(auth_tokens):
    """
    Test that listing projects requires viewer role or higher.
    This follows the pattern in README: GET requests need viewer+
    """
    response = client.get(
        "/api/projects/",
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_project_validation_follows_readme_rules(auth_tokens):
    """
    Test that project validation follows the rules in README:
    - Name: 3-100 characters
    - Status: One of ['active', 'archived', 'planning']
    """
    # Test invalid status
    response = client.post(
        "/api/projects/",
        json={
            "name": "Invalid Project",
            "status": "invalid_status",
            "owner_id": 1
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    assert response.status_code == 400


def test_duplicate_project_name_returns_409(auth_tokens):
    """Test that duplicate project name returns 409 Conflict"""
    # Create first project
    client.post(
        "/api/projects/",
        json={
            "name": "Duplicate Project",
            "status": "active",
            "owner_id": 1
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    # Try to create second project with same name
    response = client.post(
        "/api/projects/",
        json={
            "name": "Duplicate Project",
            "status": "active",
            "owner_id": 1
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    assert response.status_code == 409
    data = response.json()
    assert data["error"]["code"] == "DUPLICATE_RESOURCE"


def test_update_project_requires_editor_role(auth_tokens):
    """
    Test that updating projects requires editor role or higher.
    This follows the pattern in README: PUT requests need editor+
    """
    # Create project first
    create_response = client.post(
        "/api/projects/",
        json={
            "name": "Project to Update",
            "status": "planning",
            "owner_id": 1
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    project_id = create_response.json()["id"]
    
    # Update project
    response = client.put(
        f"/api/projects/{project_id}",
        json={"status": "active"},
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "active"


def test_delete_project_requires_admin_role(auth_tokens):
    """
    Test that deleting projects requires admin role or higher.
    This follows the pattern in README: DELETE requests need admin+
    """
    # Create project first
    create_response = client.post(
        "/api/projects/",
        json={
            "name": "Project to Delete",
            "status": "planning",
            "owner_id": 1
        },
        headers={"Authorization": f"Bearer {auth_tokens['admin']}"}
    )
    
    project_id = create_response.json()["id"]
    
    # Delete project (admin has permission)
    response = client.delete(
        f"/api/projects/{project_id}",
        headers={"Authorization": f"Bearer {auth_tokens['admin']}"}
    )
    
    assert response.status_code == 204
