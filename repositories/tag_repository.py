from motor.motor_asyncio import AsyncIOMotorCollection
from bson import ObjectId
from typing import List, Dict, Any, Optional
from .base_repository import BaseRepository

class TagRepository(BaseRepository):
    """Repository for managing tag operations"""
    
    def __init__(self, collection: AsyncIOMotorCollection):
        """
        Initialize TagRepository
        
        Args:
            collection: Motor AsyncIOMotorCollection for tags
        """
        super().__init__(collection)
    
    async def find_all(self) -> List[Dict[str, Any]]:
        """
        Find all tags
        
        Returns:
            List of all tag documents
        """
        cursor = self.collection.find({})
        return await cursor.to_list(length=None)
    
    async def find_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Find a tag by name (case-insensitive)
        
        Args:
            name: The tag name to search for
            
        Returns:
            Tag document if found, None otherwise
        """
        return await self.collection.find_one({
            "name": {"$regex": f"^{name}$", "$options": "i"}
        })
    
    async def find_many_by_ids(self, tag_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Find multiple tags by their IDs
        
        Args:
            tag_ids: List of tag IDs to fetch
            
        Returns:
            List of tag documents
        """
        try:
            object_ids = [ObjectId(tid) for tid in tag_ids]
            cursor = self.collection.find({"_id": {"$in": object_ids}})
            return await cursor.to_list(length=len(object_ids))
        except Exception as e:
            print(f"Error fetching tags by IDs: {e}")
            return []
    
    async def count_all(self) -> int:
        """
        Count total number of tags
        
        Returns:
            Total count of tags
        """
        return await self.count({})
    
    async def exists_by_name(self, name: str) -> bool:
        """
        Check if a tag with given name already exists
        
        Args:
            name: Tag name to check
            
        Returns:
            True if exists, False otherwise
        """
        result = await self.find_by_name(name)
        return result is not None
    
    async def delete_by_id(self, tag_id: str) -> bool:
        """
        Permanently delete a tag by ID
        
        Args:
            tag_id: ID of tag to delete
            
        Returns:
            True if deletion was successful
        """
        try:
            result = await self.collection.delete_one({"_id": ObjectId(tag_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error deleting tag: {e}")
            return False
    
    async def update_tag(
        self,
        tag_id: str,
        name: str
    ) -> bool:
        """
        Update tag name
        
        Args:
            tag_id: ID of tag to update
            name: New tag name
            
        Returns:
            True if update was successful
        """
        from datetime import datetime
        
        update_data = {
            "name": name.strip(),
            "updated_at": datetime.utcnow()
        }
        
        return await self.update_one(tag_id, update_data)
    
    async def search_tags(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search tags by name
        
        Args:
            search_term: Search term to use
            skip: Number of documents to skip
            limit: Maximum number of documents to return
            
        Returns:
            List of matching tag documents
        """
        query = {"name": {"$regex": search_term, "$options": "i"}}
        
        cursor = self.collection.find(query).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)
    
    async def get_popular_tags(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get most used tags (requires aggregation from tasks_tags collection)
        
        Args:
            limit: Maximum number of tags to return
            
        Returns:
            List of popular tag documents
        """
        # This would need access to the relationship collection
        # For now, just return all tags sorted by creation date
        cursor = self.collection.find({}).sort("created_at", -1).limit(limit)
        return await cursor.to_list(length=limit)
