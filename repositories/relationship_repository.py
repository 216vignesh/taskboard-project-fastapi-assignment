from motor.motor_asyncio import AsyncIOMotorCollection
from bson import ObjectId
from typing import List, Dict, Any, Optional
from datetime import datetime

class TaskCategoryRepository:
    """Repository for managing task-category relationships"""
    
    def __init__(self, collection: AsyncIOMotorCollection):
        """
        Initialize TaskCategoryRepository
        
        Args:
            collection: Motor AsyncIOMotorCollection for tasks_categories
        """
        self.collection = collection
    
    async def add_relationship(
        self,
        task_id: str,
        category_id: str
    ) -> bool:
        """
        Create a task-category relationship
        
        Args:
            task_id: ID of the task
            category_id: ID of the category
            
        Returns:
            True if relationship was created
        """
        try:
            # Check if relationship already exists
            existing = await self.collection.find_one({
                "task_id": ObjectId(task_id),
                "category_id": ObjectId(category_id)
            })
            
            if existing:
                return True  # Relationship already exists
            
            result = await self.collection.insert_one({
                "task_id": ObjectId(task_id),
                "category_id": ObjectId(category_id),
                "created_at": datetime.utcnow()
            })
            return bool(result.inserted_id)
        except Exception as e:
            print(f"Error adding task-category relationship: {e}")
            return False
    
    async def find_categories_for_task(self, task_id: str) -> List[Dict[str, Any]]:
        """
        Find all categories associated with a task
        
        Args:
            task_id: ID of the task
            
        Returns:
            List of task-category relationship documents
        """
        try:
            cursor = self.collection.find({"task_id": ObjectId(task_id)})
            return await cursor.to_list(length=None)
        except Exception as e:
            print(f"Error finding categories for task: {e}")
            return []
    
    async def find_tasks_for_category(self, category_id: str) -> List[Dict[str, Any]]:
        """
        Find all tasks associated with a category
        
        Args:
            category_id: ID of the category
            
        Returns:
            List of task-category relationship documents
        """
        try:
            cursor = self.collection.find({"category_id": ObjectId(category_id)})
            return await cursor.to_list(length=None)
        except Exception as e:
            print(f"Error finding tasks for category: {e}")
            return []
    
    async def remove_relationship(
        self,
        task_id: str,
        category_id: str
    ) -> bool:
        """
        Remove a task-category relationship
        
        Args:
            task_id: ID of the task
            category_id: ID of the category
            
        Returns:
            True if relationship was removed
        """
        try:
            result = await self.collection.delete_one({
                "task_id": ObjectId(task_id),
                "category_id": ObjectId(category_id)
            })
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error removing task-category relationship: {e}")
            return False
    
    async def remove_all_categories_for_task(self, task_id: str) -> bool:
        """
        Remove all category relationships for a task
        
        Args:
            task_id: ID of the task
            
        Returns:
            True if relationships were removed
        """
        try:
            result = await self.collection.delete_many({"task_id": ObjectId(task_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error removing all category relationships: {e}")
            return False
    
    async def remove_all_tasks_for_category(self, category_id: str) -> bool:
        """
        Remove all task relationships for a category
        
        Args:
            category_id: ID of the category
            
        Returns:
            True if relationships were removed
        """
        try:
            result = await self.collection.delete_many({
                "category_id": ObjectId(category_id)
            })
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error removing all task relationships: {e}")
            return False
    
    async def count_tasks_in_category(self, category_id: str) -> int:
        """
        Count how many tasks are in a category
        
        Args:
            category_id: ID of the category
            
        Returns:
            Count of tasks in the category
        """
        try:
            return await self.collection.count_documents({
                "category_id": ObjectId(category_id)
            })
        except Exception as e:
            print(f"Error counting tasks in category: {e}")
            return 0
    
    async def count_categories_for_task(self, task_id: str) -> int:
        """
        Count how many categories a task belongs to
        
        Args:
            task_id: ID of the task
            
        Returns:
            Count of categories for the task
        """
        try:
            return await self.collection.count_documents({
                "task_id": ObjectId(task_id)
            })
        except Exception as e:
            print(f"Error counting categories for task: {e}")
            return 0


class TaskTagRepository:
    """Repository for managing task-tag relationships"""
    
    def __init__(self, collection: AsyncIOMotorCollection):
        """
        Initialize TaskTagRepository
        
        Args:
            collection: Motor AsyncIOMotorCollection for tasks_tags
        """
        self.collection = collection
    
    async def add_relationship(
        self,
        task_id: str,
        tag_id: str
    ) -> bool:
        """
        Create a task-tag relationship
        
        Args:
            task_id: ID of the task
            tag_id: ID of the tag
            
        Returns:
            True if relationship was created
        """
        try:
            # Check if relationship already exists
            existing = await self.collection.find_one({
                "task_id": ObjectId(task_id),
                "tag_id": ObjectId(tag_id)
            })
            
            if existing:
                return True  # Relationship already exists
            
            result = await self.collection.insert_one({
                "task_id": ObjectId(task_id),
                "tag_id": ObjectId(tag_id),
                "created_at": datetime.utcnow()
            })
            return bool(result.inserted_id)
        except Exception as e:
            print(f"Error adding task-tag relationship: {e}")
            return False
    
    async def find_tags_for_task(self, task_id: str) -> List[Dict[str, Any]]:
        """
        Find all tags associated with a task
        
        Args:
            task_id: ID of the task
            
        Returns:
            List of task-tag relationship documents
        """
        try:
            cursor = self.collection.find({"task_id": ObjectId(task_id)})
            return await cursor.to_list(length=None)
        except Exception as e:
            print(f"Error finding tags for task: {e}")
            return []
    
    async def find_tasks_for_tag(self, tag_id: str) -> List[Dict[str, Any]]:
        """
        Find all tasks associated with a tag
        
        Args:
            tag_id: ID of the tag
            
        Returns:
            List of task-tag relationship documents
        """
        try:
            cursor = self.collection.find({"tag_id": ObjectId(tag_id)})
            return await cursor.to_list(length=None)
        except Exception as e:
            print(f"Error finding tasks for tag: {e}")
            return []
    
    async def remove_relationship(
        self,
        task_id: str,
        tag_id: str
    ) -> bool:
        """
        Remove a task-tag relationship
        
        Args:
            task_id: ID of the task
            tag_id: ID of the tag
            
        Returns:
            True if relationship was removed
        """
        try:
            result = await self.collection.delete_one({
                "task_id": ObjectId(task_id),
                "tag_id": ObjectId(tag_id)
            })
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error removing task-tag relationship: {e}")
            return False
    
    async def remove_all_tags_for_task(self, task_id: str) -> bool:
        """
        Remove all tag relationships for a task
        
        Args:
            task_id: ID of the task
            
        Returns:
            True if relationships were removed
        """
        try:
            result = await self.collection.delete_many({"task_id": ObjectId(task_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error removing all tag relationships: {e}")
            return False
    
    async def remove_all_tasks_for_tag(self, tag_id: str) -> bool:
        """
        Remove all task relationships for a tag
        
        Args:
            tag_id: ID of the tag
            
        Returns:
            True if relationships were removed
        """
        try:
            result = await self.collection.delete_many({
                "tag_id": ObjectId(tag_id)
            })
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error removing all task relationships: {e}")
            return False
    
    async def count_tasks_with_tag(self, tag_id: str) -> int:
        """
        Count how many tasks have a specific tag
        
        Args:
            tag_id: ID of the tag
            
        Returns:
            Count of tasks with the tag
        """
        try:
            return await self.collection.count_documents({
                "tag_id": ObjectId(tag_id)
            })
        except Exception as e:
            print(f"Error counting tasks with tag: {e}")
            return 0
    
    async def count_tags_for_task(self, task_id: str) -> int:
        """
        Count how many tags a task has
        
        Args:
            task_id: ID of the task
            
        Returns:
            Count of tags for the task
        """
        try:
            return await self.collection.count_documents({
                "task_id": ObjectId(task_id)
            })
        except Exception as e:
            print(f"Error counting tags for task: {e}")
            return 0
    
    async def get_tag_statistics(self) -> List[Dict[str, Any]]:
        """
        Get tag statistics using aggregation pipeline
        
        Returns:
            List of tags with usage counts
        """
        try:
            pipeline = [
                {
                    "$group": {
                        "_id": "$tag_id",
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"count": -1}}
            ]
            cursor = self.collection.aggregate(pipeline)
            return await cursor.to_list(length=None)
        except Exception as e:
            print(f"Error getting tag statistics: {e}")
            return []
