from pydantic import BaseModel, Field, ConfigDict, field_serializer
from typing import Optional, List
from datetime import datetime


class CreateTaskRequest(BaseModel):
    
    title: str = Field(
        ..., 
        min_length=1, 
        max_length=255,
        description="Task title (required, 1-255 characters)"
    )
    description: str = Field(
        ..., 
        min_length=1,
        description="Task description (required, at least 1 character)"
    )
    due_date: Optional[str] = Field(
        None,
        description="Task due date in ISO format (e.g., 2025-12-31)"
    )
    category_ids: List[str] = Field(
        default_factory=list,
        description="List of category IDs to associate with the task"
    )
    tag_ids: List[str] = Field(
        default_factory=list,
        description="List of tag IDs to associate with the task"
    )
    
    model_config = ConfigDict(populate_by_name=True)


class UpdateTaskStatusRequest(BaseModel):
    
    status: str = Field(
        ...,
        pattern="^(pending|in_progress|completed|cancelled)$",
        description="Task status: pending, in_progress, completed, or cancelled"
    )
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "status": "in_progress"
        }
    })


class CategoryItem(BaseModel):
    
    id: str = Field(alias="_id", description="Category ID")
    name: str = Field(description="Category name")
    
    model_config = ConfigDict(populate_by_name=True)


class TagItem(BaseModel):
    
    id: str = Field(alias="_id", description="Tag ID")
    name: str = Field(description="Tag name")
    
    model_config = ConfigDict(populate_by_name=True)


class TaskResponse(BaseModel):
    
    id: str = Field(alias="_id", description="Task ID")
    title: str = Field(description="Task title")
    description: str = Field(description="Task description")
    due_date: Optional[str] = Field(None, description="Due date")
    status: str = Field(description="Current status of the task")
    deleted: bool = Field(description="Whether the task is soft-deleted")
    categories: List[CategoryItem] = Field(
        default_factory=list,
        description="Categories associated with this task"
    )
    tags: List[TagItem] = Field(
        default_factory=list,
        description="Tags associated with this task"
    )
    created_at: str = Field(description="Task creation timestamp")
    updated_at: str = Field(description="Last update timestamp")
    
    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: datetime, _info) -> str:
        
        if isinstance(value, datetime):
            return value.isoformat()
        return value
    
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "_id": "507f1f77bcf86cd799439011",
                "title": "Complete Project Report",
                "description": "Finish the quarterly financial report",
                "due_date": "2025-12-31",
                "status": "in_progress",
                "deleted": False,
                "categories": [
                    {
                        "_id": "507f1f77bcf86cd799439012",
                        "name": "Work"
                    }
                ],
                "tags": [
                    {
                        "_id": "507f1f77bcf86cd799439013",
                        "name": "urgent"
                    }
                ],
                "created_at": "2025-11-13T08:03:29.207000",
                "updated_at": "2025-11-13T08:03:29.207000"
            }
        }
    )


class TaskResponseSimple(BaseModel):
    
    id: str = Field(alias="_id", description="Task ID")
    title: str = Field(description="Task title")
    description: str = Field(description="Task description")
    due_date: Optional[str] = None
    status: str = Field(description="Task status")
    deleted: bool = Field(description="Deleted flag")
    created_at: str = Field(description="Created timestamp")
    updated_at: str = Field(description="Updated timestamp")
    
    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: datetime, _info) -> str:
        
        if isinstance(value, datetime):
            return value.isoformat()
        return value
    
    model_config = ConfigDict(populate_by_name=True)


class PaginatedTasksResponse(BaseModel):
    
    items: List[TaskResponse] = Field(description="List of tasks")
    next_cursor: Optional[str] = Field(
        None,
        description="Cursor for fetching next page. Use as 'cursor' parameter in next request"
    )
    previous_cursor: Optional[str] = Field(
        None,
        description="Cursor for fetching previous page"
    )
    total: int = Field(description="Total count of active tasks")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "items": [],
            "next_cursor": "eyJfaWQiOiAiNTA3ZjFmNzdiY2Y4NmNkNzk5NDM5MDExIn0=",
            "previous_cursor": None,
            "total": 42
        }
    })
