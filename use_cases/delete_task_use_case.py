from repositories.task_repository import TaskRepository
from repositories.relationship_repository import TaskCategoryRepository, TaskTagRepository
from exceptions import TaskNotFoundException
from datetime import datetime

class DeleteTaskUseCase:
    
    
    def __init__(
        self,
        task_repo: TaskRepository,
        category_relationship_repo: TaskCategoryRepository,
        tag_relationship_repo: TaskTagRepository
    ):
        
        self.task_repo = task_repo
        self.category_relationship_repo = category_relationship_repo
        self.tag_relationship_repo = tag_relationship_repo
    
    async def execute(self, task_id: str) -> bool:
        
        
        task = await self.task_repo.find_by_id(task_id)
        if not task:
            raise TaskNotFoundException(task_id)
        
        
        if task.get("deleted", False):
            raise ValueError(f"Task with ID {task_id} is already deleted")
        
        
        update_data = {
            "deleted": True,
            "updated_at": datetime.utcnow()
        }
        
        success = await self.task_repo.update_one(task_id, update_data)
        
        
        if success:
            try:
                await self._delete_category_relationships(task_id)
            except Exception as e:
                print(f"Warning: Failed to delete category relationships: {e}")
            
            try:
                await self._delete_tag_relationships(task_id)
            except Exception as e:
                print(f"Warning: Failed to delete tag relationships: {e}")
        
        return success
    
    async def _delete_category_relationships(self, task_id: str) -> None:
        
        try:
            await self.category_relationship_repo.remove_all_categories_for_task(task_id)
            print(f"✓ Deleted all category relationships for task {task_id}")
        except Exception as e:
            print(f"Error deleting category relationships: {e}")
            raise
    
    async def _delete_tag_relationships(self, task_id: str) -> None:
        
        try:
            await self.tag_relationship_repo.remove_all_tags_for_task(task_id)
            print(f"✓ Deleted all tag relationships for task {task_id}")
        except Exception as e:
            print(f"Error deleting tag relationships: {e}")
            raise
