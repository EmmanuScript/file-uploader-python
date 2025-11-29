"""
Input Validators

Provides validation utilities for user input.
These validators complement the Pydantic model validators.
"""
from typing import Dict, Any, Optional, List
import re
from datetime import datetime


def validate_email(email: str) -> Optional[str]:
    """
    Validate email format.
    
    Returns:
        Error message if invalid, None if valid
    """
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        return "Invalid email format"
    return None


def validate_password(password: str) -> Optional[str]:
    """
    Validate password strength.
    
    Requirements:
    - At least 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one number
    
    Returns:
        Error message if invalid, None if valid
    """
    if len(password) < 8:
        return "Password must be at least 8 characters"
    if not re.search(r'[A-Z]', password):
        return "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return "Password must contain at least one lowercase letter"
    if not re.search(r'\d', password):
        return "Password must contain at least one number"
    return None


def validate_task(task_data: Dict[str, Any]) -> Dict[str, str]:
    """
    Validate task data according to business rules defined in README.
    
    This validator checks:
    - Title: 3-200 characters, alphanumeric with spaces and punctuation
    - Description: Up to 2000 characters
    - Status: One of ['pending', 'in_progress', 'completed', 'cancelled']
    - Priority: One of ['low', 'medium', 'high', 'urgent']
    - Due date: Must be future date if provided
    - Project ID: Must be provided
    
    Args:
        task_data: Dictionary containing task fields
    
    Returns:
        Dictionary of field_name: error_message for any validation failures
    """
    errors = {}
    
    # Validate title
    title = task_data.get('title', '')
    if not title:
        errors['title'] = "Title is required"
    elif len(title) < 3 or len(title) > 200:
        errors['title'] = "Title must be between 3 and 200 characters"
    elif not re.match(r'^[a-zA-Z0-9\s\.,!?-]+$', title):
        errors['title'] = "Title contains invalid characters"
    
    # Validate description
    description = task_data.get('description')
    if description and len(description) > 2000:
        errors['description'] = "Description must not exceed 2000 characters"
    
    # Validate status
    status = task_data.get('status', 'pending')
    allowed_statuses = ['pending', 'in_progress', 'completed', 'cancelled']
    if status not in allowed_statuses:
        errors['status'] = f"Status must be one of: {', '.join(allowed_statuses)}"
    
    # Validate priority
    priority = task_data.get('priority', 'medium')
    allowed_priorities = ['low', 'medium', 'high', 'urgent']
    if priority not in allowed_priorities:
        errors['priority'] = f"Priority must be one of: {', '.join(allowed_priorities)}"
    
    # Validate due_date
    due_date = task_data.get('due_date')
    if due_date:
        if isinstance(due_date, str):
            try:
                due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
            except ValueError:
                errors['due_date'] = "Due date must be in ISO 8601 format"
        if isinstance(due_date, datetime) and due_date < datetime.now():
            errors['due_date'] = "Due date must be in the future"
    
    # Validate project_id
    if 'project_id' not in task_data:
        errors['project_id'] = "Project ID is required"
    
    return errors


def validate_project(project_data: Dict[str, Any]) -> Dict[str, str]:
    """
    Validate project data according to business rules defined in README.
    
    This validator checks:
    - Name: 3-100 characters, required
    - Description: Up to 1000 characters
    - Status: One of ['active', 'archived', 'planning']
    - Owner ID: Must be provided
    
    Args:
        project_data: Dictionary containing project fields
    
    Returns:
        Dictionary of field_name: error_message for any validation failures
    """
    errors = {}
    
    # Validate name
    name = project_data.get('name', '')
    if not name:
        errors['name'] = "Project name is required"
    elif len(name) < 3 or len(name) > 100:
        errors['name'] = "Project name must be between 3 and 100 characters"
    
    # Validate description
    description = project_data.get('description')
    if description and len(description) > 1000:
        errors['description'] = "Description must not exceed 1000 characters"
    
    # Validate status
    status = project_data.get('status', 'planning')
    allowed_statuses = ['active', 'archived', 'planning']
    if status not in allowed_statuses:
        errors['status'] = f"Status must be one of: {', '.join(allowed_statuses)}"
    
    # Validate owner_id
    if 'owner_id' not in project_data:
        errors['owner_id'] = "Owner ID is required"
    
    return errors


def sanitize_input(text: str, max_length: int = 1000) -> str:
    """
    Sanitize user input by removing potentially harmful characters.
    
    Args:
        text: Input text to sanitize
        max_length: Maximum allowed length
    
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Remove null bytes and control characters
    text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')
    
    # Truncate to max length
    text = text[:max_length]
    
    return text.strip()
