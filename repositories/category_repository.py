from motor.motor_asyncio import AsyncIOMotorCollection
from bson import ObjectId
from typing import List, Dict, Any, Optional
from .base_repository import BaseRepository

class CategoryRepository(BaseRepository):
    """Repository for managing category operations"""
    
    def __init__(self, collection: AsyncIOMotorCollection):
        """
        Initialize CategoryRepository
        
        Args:
            collection: Motor AsyncIOMotorCollection for categories
        """
        super().__init__(collection)
    
    async def find_all(self) -> List[Dict[str, Any]]:
        """
        Find all categories (no deleted categories for this model)
        
        Returns:
            List of all category documents
        """
        cursor = self.collection.find({})
        return await cursor.to_list(length=None)
    
    async def find_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Find a category by name (case-insensitive)
        
        Args:
            name: The category name to search for
            
        Returns:
            Category document if found, None otherwise
        """
        return await self.collection.find_one({
            "name": {"$regex": f"^{name}$", "$options": "i"}
        })
    
    async def find_many_by_ids(self, category_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Find multiple categories by their IDs
        
        Args:
            category_ids: List of category IDs to fetch
            
        Returns:
            List of category documents
        """
        try:
            object_ids = [ObjectId(cid) for cid in category_ids]
            cursor = self.collection.find({"_id": {"$in": object_ids}})
            return await cursor.to_list(length=len(object_ids))
        except Exception as e:
            print(f"Error fetching categories by IDs: {e}")
            return []
    
    async def count_all(self) -> int:
        """
        Count total number of categories
        
        Returns:
            Total count of categories
        """
        return await self.count({})
    
    async def exists_by_name(self, name: str) -> bool:
        """
        Check if a category with given name already exists
        
        Args:
            name: Category name to check
            
        Returns:
            True if exists, False otherwise
        """
        result = await self.find_by_name(name)
        return result is not None
    
    async def delete_by_id(self, category_id: str) -> bool:
        """
        Permanently delete a category by ID
        
        Args:
            category_id: ID of category to delete
            
        Returns:
            True if deletion was successful
        """
        try:
            result = await self.collection.delete_one({"_id": ObjectId(category_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error deleting category: {e}")
            return False
    
    async def update_category(
        self,
        category_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> bool:
        """
        Update category name and/or description
        
        Args:
            category_id: ID of category to update
            name: New category name (optional)
            description: New category description (optional)
            
        Returns:
            True if update was successful
        """
        from datetime import datetime
        
        update_data = {"updated_at": datetime.utcnow()}
        
        if name is not None:
            update_data["name"] = name.strip()
        
        if description is not None:
            update_data["description"] = description.strip()
        
        if len(update_data) == 1:  # Only has updated_at
            return True  # Nothing to update
        
        return await self.update_one(category_id, update_data)
    
    async def search_categories(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search categories by name or description
        
        Args:
            search_term: Search term to use
            skip: Number of documents to skip
            limit: Maximum number of documents to return
            
        Returns:
            List of matching category documents
        """
        query = {
            "$or": [
                {"name": {"$regex": search_term, "$options": "i"}},
                {"description": {"$regex": search_term, "$options": "i"}}
            ]
        }
        
        cursor = self.collection.find(query).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)
