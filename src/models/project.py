"""
Project Model

Defines the Project data structure and validation schemas.
Projects contain tasks and are owned by users.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class ProjectBase(BaseModel):
    """Base project schema with common fields"""
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    status: str = Field(default="planning")
    
    @validator('status')
    def validate_status(cls, v):
        """Status must be one of the allowed values"""
        allowed_statuses = ['active', 'archived', 'planning']
        if v not in allowed_statuses:
            raise ValueError(f'Status must be one of: {", ".join(allowed_statuses)}')
        return v


class ProjectCreate(ProjectBase):
    """Schema for creating a new project"""
    owner_id: int


class ProjectUpdate(BaseModel):
    """Schema for updating a project (all fields optional)"""
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[str] = None
    
    @validator('status')
    def validate_status(cls, v):
        """Status must be one of the allowed values"""
        if v is not None:
            allowed_statuses = ['active', 'archived', 'planning']
            if v not in allowed_statuses:
                raise ValueError(f'Status must be one of: {", ".join(allowed_statuses)}')
        return v


class ProjectResponse(ProjectBase):
    """Schema for project response"""
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True
