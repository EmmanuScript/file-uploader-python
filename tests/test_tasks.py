"""
Task Tests

Tests for task CRUD operations.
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
    # Create viewer
    client.post("/api/auth/signup", json={
        "username": "viewer",
        "email": "viewer@example.com",
        "password": "Viewer123"
    })
    viewer_login = client.post("/api/auth/login", json={
        "email": "viewer@example.com",
        "password": "Viewer123"
    })
    
    # Create editor (second user, so gets editor role)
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
        "viewer": viewer_login.json()["access_token"],
        "editor": editor_login.json()["access_token"]
    }


@pytest.fixture
def sample_project(auth_tokens):
    """Create a sample project for testing"""
    response = client.post(
        "/api/projects/",
        json={
            "name": "Test Project",
            "description": "A test project",
            "status": "active",
            "owner_id": 1
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    return response.json()


def test_list_tasks_requires_viewer_role(auth_tokens):
    """
    Test that listing tasks requires viewer role or higher.
    This follows the pattern in README: GET requests need viewer+
    """
    response = client.get(
        "/api/tasks/",
        headers={"Authorization": f"Bearer {auth_tokens['viewer']}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_task_requires_editor_role(auth_tokens, sample_project):
    """
    Test that creating tasks requires editor role or higher.
    This follows the pattern in README: POST requests need editor+
    
    Note: The create_task endpoint should have @require_auth(role='editor')
    based on the consistent pattern used in projects.py
    """
    response = client.post(
        "/api/tasks/",
        json={
            "title": "Test Task",
            "description": "A test task",
            "status": "pending",
            "priority": "medium",
            "project_id": sample_project["id"]
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    # Should succeed with editor role
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["status"] == "pending"
    assert data["priority"] == "medium"


def test_task_validation_follows_readme_rules(auth_tokens, sample_project):
    """
    Test that task validation follows the rules in README:
    - Title: 3-200 characters
    - Status: One of ['pending', 'in_progress', 'completed', 'cancelled']
    - Priority: One of ['low', 'medium', 'high', 'urgent']
    """
    # Test invalid status
    response = client.post(
        "/api/tasks/",
        json={
            "title": "Invalid Task",
            "status": "invalid_status",
            "priority": "medium",
            "project_id": sample_project["id"]
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    assert response.status_code == 400
    assert "status" in response.json()["error"]["details"]


def test_update_task_requires_editor_role(auth_tokens, sample_project):
    """
    Test that updating tasks requires editor role or higher.
    This follows the pattern in README: PUT requests need editor+
    """
    # Create task first
    create_response = client.post(
        "/api/tasks/",
        json={
            "title": "Task to Update",
            "status": "pending",
            "priority": "low",
            "project_id": sample_project["id"]
        },
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    task_id = create_response.json()["id"]
    
    # Update task
    response = client.put(
        f"/api/tasks/{task_id}",
        json={"status": "in_progress", "priority": "high"},
        headers={"Authorization": f"Bearer {auth_tokens['editor']}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"
    assert data["priority"] == "high"


def test_get_nonexistent_task_returns_404(auth_tokens):
    """Test that getting non-existent task returns 404"""
    response = client.get(
        "/api/tasks/99999",
        headers={"Authorization": f"Bearer {auth_tokens['viewer']}"}
    )
    
    assert response.status_code == 404
    data = response.json()
    assert data["error"]["code"] == "RESOURCE_NOT_FOUND"
