from repositories.task_repository import TaskRepository
from schemas.task_schema import UpdateTaskStatusRequest
from exceptions import TaskNotFoundException
from datetime import datetime

class UpdateTaskStatusUseCase:
    
    
    def __init__(self, task_repo: TaskRepository):
        self.task_repo = task_repo
    
    async def execute(self, task_id: str, status: str) -> bool:
       
        
        valid_statuses = ["pending", "in_progress", "completed", "cancelled"]
        if status not in valid_statuses:
            raise ValueError(
                f"Invalid status: {status}. Must be one of: {', '.join(valid_statuses)}"
            )
        
        
        task = await self.task_repo.find_by_id(task_id)
        if not task:
            raise TaskNotFoundException(task_id)
        
        
        if task.get("deleted", False):
            raise ValueError(f"Cannot update deleted task with ID {task_id}")
        
        
        update_data = {
            "status": status,
            "updated_at": datetime.utcnow()
        }
        
        success = await self.task_repo.update_one(task_id, update_data)
        
        return success
