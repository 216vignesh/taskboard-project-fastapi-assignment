from repositories.task_repository import TaskRepository
from repositories.relationship_repository import TaskCategoryRepository, TaskTagRepository
from schemas.task_schema import CreateTaskRequest
from typing import List
from datetime import datetime

class CreateTaskUseCase:
    def __init__(
        self,
        task_repo: TaskRepository,
        category_relationship_repo: TaskCategoryRepository,
        tag_relationship_repo: TaskTagRepository
    ):
        self.task_repo = task_repo
        self.category_relationship_repo = category_relationship_repo
        self.tag_relationship_repo = tag_relationship_repo
    
    async def execute(self, request: CreateTaskRequest) -> str:
        
        task_data = {
            "title": request.title,
            "description": request.description,
            "due_date": request.due_date,
            "status": "pending",
            "deleted": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        
        task_id = await self.task_repo.insert_one(task_data)
        
       
        for category_id in request.category_ids:
            await self.category_relationship_repo.add_relationship(task_id, str(category_id))
        
        
        for tag_id in request.tag_ids:
            await self.tag_relationship_repo.add_relationship(task_id, str(tag_id))
        
        return task_id
