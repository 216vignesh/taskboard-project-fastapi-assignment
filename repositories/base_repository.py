from motor.motor_asyncio import AsyncIOMotorCollection
from bson import ObjectId
from typing import List, Dict, Any, Optional

class BaseRepository:
    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection
    
    async def find_by_id(self, obj_id: str) -> Optional[Dict[str, Any]]:
        """Find document by ID"""
        try:
            return await self.collection.find_one({"_id": ObjectId(obj_id)})
        except:
            return None
    
    async def find_many(self, query: Dict[str, Any], skip: int = 0, limit: int = 10) -> List[Dict[str, Any]]:
        """Find multiple documents"""
        cursor = self.collection.find(query).skip(skip).limit(limit)
        return await cursor.to_list(length=limit)
    
    async def count(self, query: Dict[str, Any] = None) -> int:
        """Count documents matching query"""
        if query is None:
            query = {}
        return await self.collection.count_documents(query)
    
    async def insert_one(self, document: Dict[str, Any]) -> str:
        """Insert a document and return its ID"""
        result = await self.collection.insert_one(document)
        return str(result.inserted_id)
    
    async def update_one(self, obj_id: str, update_data: Dict[str, Any]) -> bool:
        """Update a document"""
        result = await self.collection.update_one(
            {"_id": ObjectId(obj_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0
