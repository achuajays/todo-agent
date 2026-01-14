"""Pydantic schemas for the To-Do Agent application."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


class PriorityEnum(str, Enum):
    """Priority levels for todo items."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class StatusEnum(str, Enum):
    """Status options for todo items."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TodoCreate(BaseModel):
    """Schema for creating a new todo item."""
    title: str = Field(..., min_length=1, max_length=255, description="Title of the todo item")
    description: Optional[str] = Field(None, max_length=1000, description="Detailed description")
    due_date: Optional[datetime] = Field(None, description="Due date and time")
    priority: PriorityEnum = Field(default=PriorityEnum.MEDIUM, description="Priority level")
    status: StatusEnum = Field(default=StatusEnum.PENDING, description="Current status")


class TodoResponse(BaseModel):
    """Schema for todo item response."""
    id: int
    title: str
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: PriorityEnum
    status: StatusEnum
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ChatInput(BaseModel):
    """Schema for agent chat input - the two user inputs."""
    title: str = Field(..., description="Title or subject of the task")
    details: str = Field(..., description="Details including time, description, etc.")


class ChatResponse(BaseModel):
    """Schema for agent chat response."""
    message: str
    todo: Optional[TodoResponse] = None
