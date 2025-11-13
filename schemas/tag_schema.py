from pydantic import BaseModel, Field, ConfigDict, field_serializer
from typing import Optional, List
from datetime import datetime


class CreateTagRequest(BaseModel):
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Tag name (required, 1-50 characters)"
    )
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "name": "urgent"
        }
    })


class UpdateTagRequest(BaseModel):
   
    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Updated tag name"
    )
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "name": "high-priority"
        }
    })



class TagResponse(BaseModel):
    
    id: str = Field(alias="_id", description="Unique tag ID")
    name: str = Field(description="Tag name")
    created_at: Optional[str] = Field(
        None,
        description="Tag creation timestamp (ISO format)"
    )
    updated_at: Optional[str] = Field(
        None,
        description="Last update timestamp (ISO format)"
    )
    
    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: Optional[datetime], _info) -> Optional[str]:
        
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
                "name": "urgent",
                "created_at": "2025-11-13T08:03:29.207000",
                "updated_at": "2025-11-13T08:03:29.207000"
            }
        }
    )


class TagSimple(BaseModel):
    
    id: str = Field(alias="_id", description="Tag ID")
    name: str = Field(description="Tag name")
    
    model_config = ConfigDict(populate_by_name=True)



class TagsListResponse(BaseModel):
    
    items: List[TagResponse] = Field(description="List of all tags")
    total: int = Field(description="Total count of tags")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "items": [
                {
                    "_id": "507f1f77bcf86cd799439011",
                    "name": "urgent",
                    "created_at": "2025-11-13T08:03:29.207000",
                    "updated_at": "2025-11-13T08:03:29.207000"
                }
            ],
            "total": 5
        }
    })



class SuccessResponse(BaseModel):
    
    success: bool = Field(True, description="Success flag")
    message: str = Field(description="Success message")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "success": True,
            "message": "Tag created successfully"
        }
    })


class TagCreateResponse(BaseModel):
    
    id: str = Field(description="ID of the created tag")
    message: str = Field(description="Success message")
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "id": "507f1f77bcf86cd799439011",
            "message": "Tag created successfully"
        }
    })
