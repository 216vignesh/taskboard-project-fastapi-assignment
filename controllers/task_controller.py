from fastapi import APIRouter, HTTPException, Query, Depends, status
from schemas.task_schema import (
    CreateTaskRequest,
    UpdateTaskStatusRequest,
    TaskResponse,
    PaginatedTasksResponse
)
from use_cases.create_task_use_case import CreateTaskUseCase
from use_cases.list_tasks_use_case import ListTasksUseCase
from use_cases.update_task_status_use_case import UpdateTaskStatusUseCase
from use_cases.delete_task_use_case import DeleteTaskUseCase
from typing import Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

router = APIRouter(prefix="/tasks", tags=["tasks"])


async def get_create_task_use_case() -> CreateTaskUseCase:
    
    from main import app
    container = app.state.container
    use_case = container.resolve(CreateTaskUseCase)
    if use_case is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resolve CreateTaskUseCase from container"
        )
    return use_case


async def get_list_tasks_use_case() -> ListTasksUseCase:
    
    from main import app
    container = app.state.container
    use_case = container.resolve(ListTasksUseCase)
    if use_case is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resolve ListTasksUseCase from container"
        )
    return use_case


async def get_update_task_status_use_case() -> UpdateTaskStatusUseCase:
    
    from main import app
    container = app.state.container
    use_case = container.resolve(UpdateTaskStatusUseCase)
    if use_case is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resolve UpdateTaskStatusUseCase from container"
        )
    return use_case


async def get_delete_task_use_case() -> DeleteTaskUseCase:
    
    from main import app
    container = app.state.container
    use_case = container.resolve(DeleteTaskUseCase)
    if use_case is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resolve DeleteTaskUseCase from container"
        )
    return use_case


@router.post(
    "",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Creates a new task with categories and tags"
)
async def create_task(
    request: CreateTaskRequest,
    use_case: CreateTaskUseCase = Depends(get_create_task_use_case)
) -> dict:
    
    try:
        if use_case is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Use case is None"
            )
        
        
        task_id = await use_case.execute(request)
        
        return {
            "id": task_id,
            "message": "Task created successfully"
        }
    
    except ValueError as e:
        
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {str(e)}"
        )
    
    except HTTPException:
        raise
    
    except Exception as e:
        
        print(f"Error creating task: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get(
    "",
    response_model=dict,
    status_code=status.HTTP_200_OK,
    summary="List tasks",
    description="List tasks with cursor-based pagination and optional filters"
)
async def list_tasks(
    limit: int = Query(10, ge=1, le=100),
    cursor: Optional[str] = Query(None),
    category_id: Optional[str] = Query(None),
    tag_id: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    use_case: ListTasksUseCase = Depends(get_list_tasks_use_case)
) -> dict:
    
    try:
        if use_case is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Use case is None"
            )
        
        result = await use_case.execute(
            limit=limit,
            cursor=cursor,
            category_id=category_id,
            tag_id=tag_id,
            search=search
        )
        
        return result.model_dump()
    
    except HTTPException:
        raise
    
    except Exception as e:
        print(f"Error listing tasks: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get(
    "/{task_id}",
    response_model=dict,
    status_code=status.HTTP_200_OK,
    summary="Get a specific task",
    description="Retrieves a task by its ID with all associations"
)
async def get_task(task_id: str) -> dict:
    
    try:
        from main import app
        container = app.state.container
        from repositories.task_repository import TaskRepository
        from repositories.relationship_repository import TaskCategoryRepository, TaskTagRepository
        
        task_repo = container.resolve(TaskRepository)
        category_repo = container.resolve(TaskCategoryRepository)
        tag_repo = container.resolve(TaskTagRepository)
        
        # Fetch task
        task = await task_repo.find_by_id(task_id)
        
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with ID {task_id} not found"
            )
        
        # Fetch categories
        category_rels = await category_repo.find_categories_for_task(task_id)
        categories = []
        for rel in category_rels:
            db = container.resolve(AsyncIOMotorDatabase)
            cat = await db["categories"].find_one({"_id": rel["category_id"]})
            if cat:
                categories.append({"_id": str(cat["_id"]), "name": cat["name"]})
        
        # Fetch tags
        tag_rels = await tag_repo.find_tags_for_task(task_id)
        tags = []
        for rel in tag_rels:
            db = container.resolve(AsyncIOMotorDatabase)
            tag = await db["tags"].find_one({"_id": rel["tag_id"]})
            if tag:
                tags.append({"_id": str(tag["_id"]), "name": tag["name"]})
        
        return {
            "_id": str(task["_id"]),
            "title": task["title"],
            "description": task["description"],
            "due_date": task.get("due_date"),
            "status": task["status"],
            "deleted": task["deleted"],
            "categories": categories,
            "tags": tags,
            "created_at": task["created_at"].isoformat() if hasattr(task["created_at"], 'isoformat') else str(task["created_at"]),
            "updated_at": task["updated_at"].isoformat() if hasattr(task["updated_at"], 'isoformat') else str(task["updated_at"])
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching task: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.patch(
    "/{task_id}/status",
    response_model=dict,
    status_code=status.HTTP_200_OK,
    summary="Update task status",
    description="Updates the status of a task"
)
async def update_task_status(
    task_id: str,
    request: UpdateTaskStatusRequest,
    use_case: UpdateTaskStatusUseCase = Depends(get_update_task_status_use_case)
) -> dict:
    
    try:
        if use_case is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Use case is None"
            )
        
        success = await use_case.execute(task_id, request.status)
        
        return {
            "success": success,
            "message": "Task status updated successfully"
        }
    
    except HTTPException:
        raise
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except Exception as e:
        print(f"Error updating task status: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Soft deletes a task (marks as deleted)"
)
async def delete_task(
    task_id: str,
    use_case: DeleteTaskUseCase = Depends(get_delete_task_use_case)
) -> None:
    
    try:
        if use_case is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Use case is None"
            )
        
        success = await use_case.execute(task_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to delete task"
            )
    
    except HTTPException:
        raise
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except Exception as e:
        print(f"Error deleting task: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
