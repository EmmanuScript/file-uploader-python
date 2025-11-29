"""
Project Routes

Handles CRUD operations for projects.
Follows the role-based access pattern documented in README:
- GET requests: viewer role or higher
- POST/PUT requests: editor role or higher
- DELETE requests: admin role or higher
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from src.models.project import ProjectCreate, ProjectUpdate, ProjectResponse
from src.utils.database import db
from src.utils.validators import validate_project
from src.middleware.auth import require_auth

router = APIRouter()


@router.get("/", response_model=List[ProjectResponse])
@require_auth(role="viewer")
async def list_projects(current_user: dict):
    """
    List all projects.
    
    - Requires viewer role or higher (read-only access)
    - Returns all projects in the system
    
    Returns:
        List of all projects
    """
    projects = db.execute_query(
        """
        SELECT id, name, description, status, owner_id, created_at, updated_at 
        FROM projects 
        ORDER BY created_at DESC
        """
    )
    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
@require_auth(role="viewer")
async def get_project(project_id: int, current_user: dict):
    """
    Get a specific project by ID.
    
    - Requires viewer role or higher (read-only access)
    - Returns 404 if project not found
    
    Args:
        project_id: ID of the project to retrieve
    
    Returns:
        Project details
    """
    projects = db.execute_query(
        """
        SELECT id, name, description, status, owner_id, created_at, updated_at 
        FROM projects 
        WHERE id = ?
        """,
        (project_id,)
    )
    
    if not projects:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": f"Project with ID {project_id} not found"
                }
            }
        )
    
    return projects[0]


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
@require_auth(role="editor")
async def create_project(project: ProjectCreate, current_user: dict):
    """
    Create a new project.
    
    - Requires editor role or higher (as per README: all write operations need editor+)
    - Validates project data against business rules
    - Owner ID must reference an existing user
    
    Args:
        project: Project creation data
    
    Returns:
        Created project details
    """
    # Validate project data using validators from utils
    errors = validate_project(project.dict())
    if errors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Project validation failed",
                    "details": errors
                }
            }
        )
    
    # Verify owner exists
    owner = db.execute_query(
        "SELECT id FROM users WHERE id = ?",
        (project.owner_id,)
    )
    if not owner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": f"User with ID {project.owner_id} not found"
                }
            }
        )
    
    # Check for duplicate project name
    existing = db.execute_query(
        "SELECT id FROM projects WHERE name = ?",
        (project.name,)
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": {
                    "code": "DUPLICATE_RESOURCE",
                    "message": f"Project with name '{project.name}' already exists"
                }
            }
        )
    
    # Insert project
    project_id = db.execute_write(
        """
        INSERT INTO projects (name, description, status, owner_id)
        VALUES (?, ?, ?, ?)
        """,
        (project.name, project.description, project.status, project.owner_id)
    )
    
    # Return created project
    created_project = db.execute_query(
        """
        SELECT id, name, description, status, owner_id, created_at, updated_at 
        FROM projects 
        WHERE id = ?
        """,
        (project_id,)
    )[0]
    
    return created_project


@router.put("/{project_id}", response_model=ProjectResponse)
@require_auth(role="editor")
async def update_project(project_id: int, project_update: ProjectUpdate, current_user: dict):
    """
    Update an existing project.
    
    - Requires editor role or higher (as per README: all write operations need editor+)
    - Only provided fields are updated
    - Returns 404 if project not found
    
    Args:
        project_id: ID of the project to update
        project_update: Fields to update
    
    Returns:
        Updated project details
    """
    # Check if project exists
    existing = db.execute_query(
        "SELECT id FROM projects WHERE id = ?",
        (project_id,)
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": f"Project with ID {project_id} not found"
                }
            }
        )
    
    # Build update query dynamically based on provided fields
    update_fields = []
    params = []
    
    update_data = project_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        update_fields.append(f"{field} = ?")
        params.append(value)
    
    if not update_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "No fields provided for update"
                }
            }
        )
    
    # Add updated_at timestamp
    update_fields.append("updated_at = CURRENT_TIMESTAMP")
    params.append(project_id)
    
    # Execute update
    query = f"UPDATE projects SET {', '.join(update_fields)} WHERE id = ?"
    db.execute_write(query, tuple(params))
    
    # Return updated project
    updated_project = db.execute_query(
        """
        SELECT id, name, description, status, owner_id, created_at, updated_at 
        FROM projects 
        WHERE id = ?
        """,
        (project_id,)
    )[0]
    
    return updated_project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
@require_auth(role="admin")
async def delete_project(project_id: int, current_user: dict):
    """
    Delete a project.
    
    - Requires admin role or higher (as per README: DELETE operations need admin+)
    - Returns 404 if project not found
    - Note: This will also delete all associated tasks (cascading delete)
    
    Args:
        project_id: ID of the project to delete
    """
    # Check if project exists
    existing = db.execute_query(
        "SELECT id FROM projects WHERE id = ?",
        (project_id,)
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": f"Project with ID {project_id} not found"
                }
            }
        )
    
    # Delete associated tasks first
    db.execute_write(
        "DELETE FROM tasks WHERE project_id = ?",
        (project_id,)
    )
    
    # Delete project
    db.execute_write(
        "DELETE FROM projects WHERE id = ?",
        (project_id,)
    )
    
    return None
