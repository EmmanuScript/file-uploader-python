"""
Task Model

Defines the Task data structure and validation schemas.
Tasks belong to projects and can be assigned to users.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
import re


class TaskBase(BaseModel):
    """Base task schema with common fields"""
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: str = Field(default="pending")
    priority: str = Field(default="medium")
    due_date: Optional[datetime] = None
    project_id: int
    assigned_to: Optional[int] = None
    
    @validator('title')
    def validate_title(cls, v):
        """Title must be alphanumeric with spaces and basic punctuation"""
        if not re.match(r'^[a-zA-Z0-9\s\.,!?-]+$', v):
            raise ValueError('Title contains invalid characters')
        return v
    
    @validator('status')
    def validate_status(cls, v):
        """Status must be one of the allowed values"""
        allowed_statuses = ['pending', 'in_progress', 'completed', 'cancelled']
        if v not in allowed_statuses:
            raise ValueError(f'Status must be one of: {", ".join(allowed_statuses)}')
        return v
    
    @validator('priority')
    def validate_priority(cls, v):
        """Priority must be one of the allowed values"""
        allowed_priorities = ['low', 'medium', 'high', 'urgent']
        if v not in allowed_priorities:
            raise ValueError(f'Priority must be one of: {", ".join(allowed_priorities)}')
        return v
    
    @validator('due_date')
    def validate_due_date(cls, v):
        """Due date must be in the future"""
        if v is not None and v < datetime.now():
            raise ValueError('Due date must be in the future')
        return v


class TaskCreate(TaskBase):
    """Schema for creating a new task"""
    pass


class TaskUpdate(BaseModel):
    """Schema for updating a task (all fields optional)"""
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    assigned_to: Optional[int] = None
    
    @validator('title')
    def validate_title(cls, v):
        """Title must be alphanumeric with spaces and basic punctuation"""
        if v is not None and not re.match(r'^[a-zA-Z0-9\s\.,!?-]+$', v):
            raise ValueError('Title contains invalid characters')
        return v
    
    @validator('status')
    def validate_status(cls, v):
        """Status must be one of the allowed values"""
        if v is not None:
            allowed_statuses = ['pending', 'in_progress', 'completed', 'cancelled']
            if v not in allowed_statuses:
                raise ValueError(f'Status must be one of: {", ".join(allowed_statuses)}')
        return v
    
    @validator('priority')
    def validate_priority(cls, v):
        """Priority must be one of the allowed values"""
        if v is not None:
            allowed_priorities = ['low', 'medium', 'high', 'urgent']
            if v not in allowed_priorities:
                raise ValueError(f'Priority must be one of: {", ".join(allowed_priorities)}')
        return v
    
    @validator('due_date')
    def validate_due_date(cls, v):
        """Due date must be in the future"""
        if v is not None and v < datetime.now():
            raise ValueError('Due date must be in the future')
        return v


class TaskResponse(TaskBase):
    """Schema for task response"""
    id: int
    created_by: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True
