"""
Task Routes

Handles CRUD operations for tasks.
Follows the role-based access pattern documented in README:
- GET requests: viewer role or higher
- POST/PUT requests: editor role or higher
- DELETE requests: admin role or higher

TODO: Add task filtering by status, priority, and assignee
TODO: Implement task search with full-text search
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from src.models.task import TaskCreate, TaskUpdate, TaskResponse
from src.utils.database import db
from src.utils.validators import validate_task
from src.middleware.auth import require_auth

router = APIRouter()


@router.get("/", response_model=List[TaskResponse])
@require_auth(role="viewer")
async def list_tasks(current_user: dict):
    """
    List all tasks.
    
    - Requires viewer role or higher (read-only access)
    - Returns all tasks in the system
    - TODO: Add filtering by status, priority, assignee (see README Known Issues)
    
    Returns:
        List of all tasks
    """
    tasks = db.execute_query(
        """
        SELECT id, title, description, status, priority, due_date, 
               project_id, assigned_to, created_by, created_at, updated_at 
        FROM tasks 
        ORDER BY created_at DESC
        """
    )
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
@require_auth(role="viewer")
async def get_task(task_id: int, current_user: dict):
    """
    Get a specific task by ID.
    
    - Requires viewer role or higher (read-only access)
    - Returns 404 if task not found
    
    Args:
        task_id: ID of the task to retrieve
    
    Returns:
        Task details
    """
    tasks = db.execute_query(
        """
        SELECT id, title, description, status, priority, due_date, 
               project_id, assigned_to, created_by, created_at, updated_at 
        FROM tasks 
        WHERE id = ?
        """,
        (task_id,)
    )
    
    if not tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": f"Task with ID {task_id} not found"
                }
            }
        )
    
    return tasks[0]


# TODO: This endpoint is missing the proper role-based access control decorator
# Based on README patterns, POST requests should require 'editor' role or higher
async def create_task(task: TaskCreate, current_user: dict):
    """
    Create a new task.
    
    - Validates task data against business rules defined in README
    - Project ID must reference an existing project
    - Assigned user (if provided) must exist
    - Created by current authenticated user
    
    Args:
        task: Task creation data
    
    Returns:
        Created task details
    """
    # Validate task data using validators from utils
    errors = validate_task(task.dict())
    if errors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Task validation failed",
                    "details": errors
                }
            }
        )
    
    # Verify project exists
    project = db.execute_query(
        "SELECT id FROM projects WHERE id = ?",
        (task.project_id,)
    )
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": f"Project with ID {task.project_id} not found"
                }
            }
        )
    
    # Verify assigned user exists (if provided)
    if task.assigned_to:
        assigned_user = db.execute_query(
            "SELECT id FROM users WHERE id = ?",
            (task.assigned_to,)
        )
        if not assigned_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "error": {
                        "code": "RESOURCE_NOT_FOUND",
                        "message": f"User with ID {task.assigned_to} not found"
                    }
                }
            )
    
    # Insert task
    task_id = db.execute_write(
        """
        INSERT INTO tasks (title, description, status, priority, due_date, 
                          project_id, assigned_to, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            task.title, task.description, task.status, task.priority,
            task.due_date, task.project_id, task.assigned_to, current_user['id']
        )
    )
    
    # Return created task
    created_task = db.execute_query(
        """
        SELECT id, title, description, status, priority, due_date, 
               project_id, assigned_to, created_by, created_at, updated_at 
        FROM tasks 
        WHERE id = ?
        """,
        (task_id,)
    )[0]
    
    return created_task


@router.put("/{task_id}", response_model=TaskResponse)
@require_auth(role="editor")
async def update_task(task_id: int, task_update: TaskUpdate, current_user: dict):
    """
    Update an existing task.
    
    - Requires editor role or higher (as per README: all write operations need editor+)
    - Only provided fields are updated
    - Returns 404 if task not found
    
    Args:
        task_id: ID of the task to update
        task_update: Fields to update
    
    Returns:
        Updated task details
    """
    # Check if task exists
    existing = db.execute_query(
        "SELECT id FROM tasks WHERE id = ?",
        (task_id,)
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": f"Task with ID {task_id} not found"
                }
            }
        )
    
    # Build update query dynamically based on provided fields
    update_fields = []
    params = []
    
    update_data = task_update.dict(exclude_unset=True)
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
    params.append(task_id)
    
    # Execute update
    query = f"UPDATE tasks SET {', '.join(update_fields)} WHERE id = ?"
    db.execute_write(query, tuple(params))
    
    # Return updated task
    updated_task = db.execute_query(
        """
        SELECT id, title, description, status, priority, due_date, 
               project_id, assigned_to, created_by, created_at, updated_at 
        FROM tasks 
        WHERE id = ?
        """,
        (task_id,)
    )[0]
    
    return updated_task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
@require_auth(role="admin")
async def delete_task(task_id: int, current_user: dict):
    """
    Delete a task.
    
    - Requires admin role or higher (as per README: DELETE operations need admin+)
    - Returns 404 if task not found
    
    Args:
        task_id: ID of the task to delete
    """
    # Check if task exists
    existing = db.execute_query(
        "SELECT id FROM tasks WHERE id = ?",
        (task_id,)
    )
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": {
                    "code": "RESOURCE_NOT_FOUND",
                    "message": f"Task with ID {task_id} not found"
                }
            }
        )
    
    # Delete task
    db.execute_write(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )
    
    return None


# Register the route with proper decorator
router.add_api_route(
    "/",
    create_task,
    methods=["POST"],
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
