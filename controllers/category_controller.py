from fastapi import APIRouter, HTTPException, Depends, status
from schemas.category_schema import (
    CreateCategoryRequest,
    UpdateCategoryRequest,
    CategoryResponse,
    CategoryCreateResponse,
    CategoriesListResponse
)
from use_cases.create_category_use_case import CreateCategoryUseCase
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/categories", tags=["categories"])


def convert_datetime_to_string(obj):
    
    if isinstance(obj, dict):
        return {k: convert_datetime_to_string(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_datetime_to_string(item) for item in obj]
    elif isinstance(obj, datetime):
        return obj.isoformat()
    return obj


async def get_create_category_use_case() -> CreateCategoryUseCase:
    
    from main import app
    container = app.state.container
    use_case = container.resolve(CreateCategoryUseCase)
    if use_case is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resolve CreateCategoryUseCase from container"
        )
    return use_case


@router.post(
    "",
    response_model=CategoryCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new category",
    description="Creates a new category with the provided name and description"
)
async def create_category(
    request: CreateCategoryRequest,
    use_case: CreateCategoryUseCase = Depends(get_create_category_use_case)
) -> CategoryCreateResponse:
    """Create a new category"""
    try:
        category_id = await use_case.execute(request)
        return CategoryCreateResponse(
            id=category_id,
            message="Category created successfully"
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {str(e)}"
        )
    
    except Exception as e:
        print(f"Error creating category: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while creating category"
        )


@router.get(
    "",
    response_model=CategoriesListResponse,
    status_code=status.HTTP_200_OK,
    summary="List all categories",
    description="Retrieves a list of all categories"
)
async def list_categories() -> CategoriesListResponse:
    
    try:
        from main import app
        container = app.state.container
        from repositories.category_repository import CategoryRepository
        
        category_repo = container.resolve(CategoryRepository)
        
        # Fetch all categories
        categories = await category_repo.find_all()
        
        # Convert to response format with datetime serialization
        category_responses = []
        for cat in categories:
            # Convert datetime fields to strings
            cat_converted = convert_datetime_to_string(cat)
            category_responses.append(CategoryResponse(
                id=str(cat_converted["_id"]),
                name=cat_converted["name"],
                description=cat_converted.get("description", ""),
                created_at=cat_converted.get("created_at"),
                updated_at=cat_converted.get("updated_at")
            ))
        
        return CategoriesListResponse(
            items=category_responses,
            total=len(category_responses)
        )
    
    except Exception as e:
        print(f"Error listing categories: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while listing categories"
        )


@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a specific category",
    description="Retrieves a category by its ID"
)
async def get_category(category_id: str) -> CategoryResponse:
    
    try:
        from main import app
        container = app.state.container
        from repositories.category_repository import CategoryRepository
        
        category_repo = container.resolve(CategoryRepository)
        
        # Fetch category
        category = await category_repo.find_by_id(category_id)
        
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category with ID {category_id} not found"
            )
        
        # Convert datetime fields to strings
        category_converted = convert_datetime_to_string(category)
        
        return CategoryResponse(
            id=str(category_converted["_id"]),
            name=category_converted["name"],
            description=category_converted.get("description", ""),
            created_at=category_converted.get("created_at"),
            updated_at=category_converted.get("updated_at")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching category: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while fetching category"
        )


@router.patch(
    "/{category_id}",
    response_model=CategoryResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a category",
    description="Updates category name and/or description"
)
async def update_category(
    category_id: str,
    request: UpdateCategoryRequest
) -> CategoryResponse:
    
    try:
        from main import app
        container = app.state.container
        from repositories.category_repository import CategoryRepository
        
        category_repo = container.resolve(CategoryRepository)
        
        
        category = await category_repo.find_by_id(category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category with ID {category_id} not found"
            )
        
        
        success = await category_repo.update_category(
            category_id,
            name=request.name,
            description=request.description
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update category"
            )
        
       
        updated_category = await category_repo.find_by_id(category_id)
        
        
        cat_converted = convert_datetime_to_string(updated_category)
        
        return CategoryResponse(
            id=str(cat_converted["_id"]),
            name=cat_converted["name"],
            description=cat_converted.get("description", ""),
            created_at=cat_converted.get("created_at"),
            updated_at=cat_converted.get("updated_at")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating category: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while updating category"
        )


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a category",
    description="Permanently deletes a category"
)
async def delete_category(category_id: str) -> None:
    
    try:
        from main import app
        container = app.state.container
        from repositories.category_repository import CategoryRepository
        from repositories.relationship_repository import TaskCategoryRepository
        
        category_repo = container.resolve(CategoryRepository)
        relationship_repo = container.resolve(TaskCategoryRepository)
        
        # Check if category exists
        category = await category_repo.find_by_id(category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category with ID {category_id} not found"
            )
        
        
        await relationship_repo.remove_all_tasks_for_category(category_id)
        
        
        success = await category_repo.delete_by_id(category_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to delete category"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error deleting category: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error while deleting category"
        )
