from pydantic import BaseModel, Field, ConfigDict, field_serializer
from typing import Optional, List
from datetime import datetime

class CreateCategoryRequest(BaseModel):
    """Schema for creating a new category"""
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Category name (required, 1-100 characters)"
    )
    description: str = Field(
        default="",
        max_length=500,
        description="Category description (optional, max 500 characters)"
    )
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "name": "Work",
            "description": "Office-related tasks"
        }
    })


class UpdateCategoryRequest(BaseModel):
    """Schema for updating a category"""
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="Updated category name"
    )
    description: Optional[str] = Field(
        None,
        max_length=500,
        description="Updated category description"
    )
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "name": "Personal",
            "description": "Personal tasks"
        }
    })



class CategoryResponse(BaseModel):
    """Schema for category response"""
    id: str = Field(alias="_id", description="Unique category ID")
    name: str = Field(description="Category name")
    description: str = Field(description="Category description")
    created_at: Optional[str] = Field(
        None,
        description="Category creation timestamp (ISO format)"
    )
    updated_at: Optional[str] = Field(
        None,
        description="Last update timestamp (ISO format)"
    )
    
    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: Optional[datetime], _info) -> Optional[str]:
        """Convert datetime objects to ISO format strings"""
        if value is None:
            return None
        if isinstance(value, datetime):
            return value.isoformat()
        return value
    
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "_id": "507f1f77bcf86cd799439011",
                "name": "Work",
                "description": "Office-related tasks",
                "created_at": "2025-11-13T08:03:29.207000",
                "updated_at": "2025-11-13T08:03:29.207000"
            }
        }
    )


class CategorySimple(BaseModel):
    """Simplified category response"""
    id: str = Field(alias="_id", description="Category ID")
    name: str = Field(description="Category name")
    
    model_config = ConfigDict(populate_by_name=True)


class CategoriesListResponse(BaseModel):
    """Response for listing all categories"""
    items: List[CategoryResponse] = Field(description="List of all categories")
    total: int = Field(description="Total count of categories")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "items": [
                {
                    "_id": "507f1f77bcf86cd799439011",
                    "name": "Work",
                    "description": "Office-related tasks",
                    "created_at": "2025-11-13T08:03:29.207000",
                    "updated_at": "2025-11-13T08:03:29.207000"
                }
            ],
            "total": 1
        }
    })



class SuccessResponse(BaseModel):
    """Generic success response"""
    success: bool = Field(True, description="Success flag")
    message: str = Field(description="Success message")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "success": True,
            "message": "Category created successfully"
        }
    })


class CategoryCreateResponse(BaseModel):
    """Response when creating a category"""
    id: str = Field(description="ID of the created category")
    message: str = Field(description="Success message")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "id": "507f1f77bcf86cd799439011",
            "message": "Category created successfully"
        }
    })
