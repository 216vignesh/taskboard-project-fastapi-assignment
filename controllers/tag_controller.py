from fastapi import APIRouter, HTTPException, Depends, status
from schemas.tag_schema import (
    CreateTagRequest,
    UpdateTagRequest,
    TagResponse,
    TagCreateResponse,
    TagsListResponse
)
from use_cases.create_tag_use_case import CreateTagUseCase
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/tags", tags=["tags"])


def convert_datetime_to_string(obj):
    
    if isinstance(obj, dict):
        return {k: convert_datetime_to_string(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_datetime_to_string(item) for item in obj]
    elif isinstance(obj, datetime):
        return obj.isoformat()
    return obj


async def get_create_tag_use_case() -> CreateTagUseCase:
    
    from main import app
    container = app.state.container
    use_case = container.resolve(CreateTagUseCase)
    if use_case is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resolve CreateTagUseCase from container"
        )
    return use_case


@router.post(
    "",
    response_model=TagCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new tag",
    description="Creates a new tag with the provided name"
)
async def create_tag(
    request: CreateTagRequest,
    use_case: CreateTagUseCase = Depends(get_create_tag_use_case)
) -> TagCreateResponse:
    
    try:
        tag_id = await use_case.execute(request)
        return TagCreateResponse(
            id=tag_id,
            message="Tag created successfully"
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {str(e)}"
        )
    
    except Exception as e:
        print(f"Error creating tag: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while creating tag"
        )


@router.get(
    "",
    response_model=TagsListResponse,
    status_code=status.HTTP_200_OK,
    summary="List all tags",
    description="Retrieves a list of all tags"
)
async def list_tags() -> TagsListResponse:
    
    try:
        from main import app
        container = app.state.container
        from repositories.tag_repository import TagRepository
        
        tag_repo = container.resolve(TagRepository)
        
        
        tags = await tag_repo.find_all()
        
        tag_responses = []
        for tag in tags:
            
            tag_converted = convert_datetime_to_string(tag)
            tag_responses.append(TagResponse(
                id=str(tag_converted["_id"]),
                name=tag_converted["name"],
                created_at=tag_converted.get("created_at"),
                updated_at=tag_converted.get("updated_at")
            ))
        
        return TagsListResponse(
            items=tag_responses,
            total=len(tag_responses)
        )
    
    except Exception as e:
        print(f"Error listing tags: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while listing tags"
        )


@router.get(
    "/{tag_id}",
    response_model=TagResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a specific tag",
    description="Retrieves a tag by its ID"
)
async def get_tag(tag_id: str) -> TagResponse:
    
    try:
        from main import app
        container = app.state.container
        from repositories.tag_repository import TagRepository
        
        tag_repo = container.resolve(TagRepository)
        
        
        tag = await tag_repo.find_by_id(tag_id)
        
        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag with ID {tag_id} not found"
            )
        
        
        tag_converted = convert_datetime_to_string(tag)
        
        return TagResponse(
            id=str(tag_converted["_id"]),
            name=tag_converted["name"],
            created_at=tag_converted.get("created_at"),
            updated_at=tag_converted.get("updated_at")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching tag: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while fetching tag"
        )


@router.patch(
    "/{tag_id}",
    response_model=TagResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a tag",
    description="Updates tag name"
)
async def update_tag(
    tag_id: str,
    request: UpdateTagRequest
) -> TagResponse:
    
    try:
        from main import app
        container = app.state.container
        from repositories.tag_repository import TagRepository
        
        tag_repo = container.resolve(TagRepository)
        
        
        tag = await tag_repo.find_by_id(tag_id)
        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag with ID {tag_id} not found"
            )
        
        
        success = await tag_repo.update_tag(tag_id, request.name)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update tag"
            )
        
        
        updated_tag = await tag_repo.find_by_id(tag_id)
        
        
        tag_converted = convert_datetime_to_string(updated_tag)
        
        return TagResponse(
            id=str(tag_converted["_id"]),
            name=tag_converted["name"],
            created_at=tag_converted.get("created_at"),
            updated_at=tag_converted.get("updated_at")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating tag: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while updating tag"
        )


@router.delete(
    "/{tag_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a tag",
    description="Permanently deletes a tag"
)
async def delete_tag(tag_id: str) -> None:
    
    try:
        from main import app
        container = app.state.container
        from repositories.tag_repository import TagRepository
        from repositories.relationship_repository import TaskTagRepository
        
        tag_repo = container.resolve(TagRepository)
        relationship_repo = container.resolve(TaskTagRepository)
        
        
        tag = await tag_repo.find_by_id(tag_id)
        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag with ID {tag_id} not found"
            )
        
        
        await relationship_repo.remove_all_tasks_for_tag(tag_id)
        
        
        success = await tag_repo.delete_by_id(tag_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to delete tag"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error deleting tag: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while deleting tag"
        )
