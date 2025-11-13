from motor.motor_asyncio import AsyncIOMotorCollection
from bson import ObjectId
from typing import List, Dict, Any, Optional
from .base_repository import BaseRepository

class TaskRepository(BaseRepository):
    """Repository for managing task operations with async Motor driver"""
    
    def __init__(self, collection: AsyncIOMotorCollection):
        """
        Initialize TaskRepository
        
        Args:
            collection: Motor AsyncIOMotorCollection for tasks
        """
        super().__init__(collection)
    
    async def find_active_tasks(self, skip: int = 0, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Find non-deleted tasks
        
        Args:
            skip: Number of documents to skip
            limit: Maximum number of documents to return
            
        Returns:
            List of active task documents
        """
        return await self.find_many({"deleted": False}, skip, limit)
    
    async def count_active_tasks(self) -> int:
        """
        Count total number of active (non-deleted) tasks
        
        Returns:
            Count of active tasks
        """
        try:
            return await self.count({"deleted": False})
        except Exception as e:
            print(f"Error counting active tasks: {e}")
            return 0
    
    async def count_all_tasks(self) -> int:
        """
        Count all tasks including deleted ones
        
        Returns:
            Total count of all tasks
        """
        try:
            return await self.count({})
        except Exception as e:
            print(f"Error counting all tasks: {e}")
            return 0
    
    async def soft_delete(self, task_id: str) -> bool:
        """
        Soft delete a task (mark as deleted without removing from database)
        
        Args:
            task_id: ID of the task to soft delete
            
        Returns:
            True if successful, False otherwise
        """
        from datetime import datetime
        try:
            return await self.update_one(task_id, {
                "deleted": True,
                "updated_at": datetime.utcnow()
            })
        except Exception as e:
            print(f"Error soft deleting task: {e}")
            return False
    
    async def update_status(self, task_id: str, status: str) -> bool:
        """
        Update task status with validation
        
        Args:
            task_id: ID of the task
            status: New status (pending, in_progress, completed, cancelled)
            
        Returns:
            True if successful, False otherwise
            
        Raises:
            ValueError: If status is invalid
        """
        from datetime import datetime
        
        valid_statuses = ["pending", "in_progress", "completed", "cancelled"]
        if status not in valid_statuses:
            raise ValueError(
                f"Invalid status: {status}. Must be one of: {', '.join(valid_statuses)}"
            )
        
        try:
            return await self.update_one(task_id, {
                "status": status,
                "updated_at": datetime.utcnow()
            })
        except Exception as e:
            print(f"Error updating task status: {e}")
            return False
    
    async def find_by_cursor(
        self, 
        limit: int = 10, 
        cursor_obj_id: Optional[str] = None,
        direction: str = "next"
    ) -> List[Dict[str, Any]]:
        """
        Find tasks using cursor-based pagination
        
        Args:
            limit: Number of items to fetch (will fetch limit + 1 to check if more exist)
            cursor_obj_id: The ObjectId cursor from previous response
            direction: "next" for forward pagination, "previous" for backward
            
        Returns:
            List of task documents (up to limit + 1)
        """
        try:
            query = {"deleted": False}
            
            if cursor_obj_id:
                obj_id = ObjectId(cursor_obj_id)
                if direction == "previous":
                    query["_id"] = {"$lt": obj_id}
                else:  # default to "next"
                    query["_id"] = {"$gt": obj_id}
            
            # Fetch limit + 1 to check if there are more items
            cursor = self.collection.find(query).sort("_id", 1).limit(limit + 1)
            documents = await cursor.to_list(length=limit + 1)
            
            return documents
        except Exception as e:
            print(f"Error finding tasks by cursor: {e}")
            return []
    
    async def find_by_category(
        self,
        category_id: str,
        skip: int = 0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find tasks by category using relationship collection
        
        Note: This requires calling the relationship repository separately
        
        Args:
            category_id: ID of the category
            skip: Number of documents to skip
            limit: Maximum number of documents to return
            
        Returns:
            List of task documents
        """
        try:
            # This is a placeholder - actual implementation should use relationship repo
            # to get task IDs, then fetch those tasks
            return []
        except Exception as e:
            print(f"Error finding tasks by category: {e}")
            return []
    
    async def find_by_tag(
        self,
        tag_id: str,
        skip: int = 0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find tasks by tag using relationship collection
        
        Note: This requires calling the relationship repository separately
        
        Args:
            tag_id: ID of the tag
            skip: Number of documents to skip
            limit: Maximum number of documents to return
            
        Returns:
            List of task documents
        """
        try:
            # This is a placeholder - actual implementation should use relationship repo
            # to get task IDs, then fetch those tasks
            return []
        except Exception as e:
            print(f"Error finding tasks by tag: {e}")
            return []
    
    async def search_tasks(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search tasks by title or description
        
        Args:
            search_term: Search term to use
            skip: Number of documents to skip
            limit: Maximum number of documents to return
            
        Returns:
            List of matching task documents
        """
        try:
            query = {
                "deleted": False,
                "$or": [
                    {"title": {"$regex": search_term, "$options": "i"}},
                    {"description": {"$regex": search_term, "$options": "i"}}
                ]
            }
            
            cursor = self.collection.find(query).skip(skip).limit(limit)
            return await cursor.to_list(length=limit)
        except Exception as e:
            print(f"Error searching tasks: {e}")
            return []
    
    async def find_overdue_tasks(self) -> List[Dict[str, Any]]:
        """
        Find all overdue tasks (tasks past their due date that aren't completed)
        
        Returns:
            List of overdue task documents
        """
        from datetime import datetime
        
        try:
            current_date = datetime.utcnow().isoformat()
            query = {
                "deleted": False,
                "status": {"$nin": ["completed", "cancelled"]},
                "due_date": {"$lt": current_date}
            }
            
            cursor = self.collection.find(query)
            return await cursor.to_list(length=None)
        except Exception as e:
            print(f"Error finding overdue tasks: {e}")
            return []
    
    async def find_by_status(
        self,
        status: str,
        skip: int = 0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find tasks by status
        
        Args:
            status: Task status (pending, in_progress, completed, cancelled)
            skip: Number of documents to skip
            limit: Maximum number of documents to return
            
        Returns:
            List of task documents with given status
        """
        try:
            query = {"deleted": False, "status": status}
            cursor = self.collection.find(query).skip(skip).limit(limit)
            return await cursor.to_list(length=limit)
        except Exception as e:
            print(f"Error finding tasks by status: {e}")
            return []
    
    async def count_by_status(self, status: str) -> int:
        """
        Count tasks by status
        
        Args:
            status: Task status to count
            
        Returns:
            Count of tasks with given status
        """
        try:
            return await self.count({"deleted": False, "status": status})
        except Exception as e:
            print(f"Error counting tasks by status: {e}")
            return 0
    
    async def get_task_statistics(self) -> Dict[str, int]:
        """
        Get statistics about all tasks
        
        Returns:
            Dictionary with task counts by status
        """
        try:
            stats = {
                "total": await self.count_active_tasks(),
                "pending": await self.count_by_status("pending"),
                "in_progress": await self.count_by_status("in_progress"),
                "completed": await self.count_by_status("completed"),
                "cancelled": await self.count_by_status("cancelled")
            }
            return stats
        except Exception as e:
            print(f"Error getting task statistics: {e}")
            return {"total": 0}
    
    async def find_recently_updated(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Find recently updated tasks
        
        Args:
            limit: Maximum number of tasks to return
            
        Returns:
            List of recently updated task documents
        """
        try:
            cursor = self.collection.find({"deleted": False}) \
                .sort("updated_at", -1) \
                .limit(limit)
            return await cursor.to_list(length=limit)
        except Exception as e:
            print(f"Error finding recently updated tasks: {e}")
            return []
    
    async def bulk_update_status(self, task_ids: List[str], new_status: str) -> int:
        """
        Update status for multiple tasks
        
        Args:
            task_ids: List of task IDs to update
            new_status: New status for all tasks
            
        Returns:
            Number of tasks updated
        """
        from datetime import datetime
        
        valid_statuses = ["pending", "in_progress", "completed", "cancelled"]
        if new_status not in valid_statuses:
            raise ValueError(f"Invalid status: {new_status}")
        
        try:
            object_ids = [ObjectId(tid) for tid in task_ids]
            result = await self.collection.update_many(
                {"_id": {"$in": object_ids}},
                {
                    "$set": {
                        "status": new_status,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            return result.modified_count
        except Exception as e:
            print(f"Error bulk updating task status: {e}")
            return 0
