from repositories.task_repository import TaskRepository
from repositories.relationship_repository import TaskCategoryRepository, TaskTagRepository
from typing import Optional
from pagination import PaginatedResponse, CursorPaginationParams
from bson import ObjectId

class ListTasksUseCase:
    def __init__(
        self,
        task_repo: TaskRepository,
        category_repo: TaskCategoryRepository,
        tag_repo: TaskTagRepository,
        category_collection,
        tag_collection
    ):
        self.task_repo = task_repo
        self.category_repo = category_repo
        self.tag_repo = tag_repo
        self.category_collection = category_collection
        self.tag_collection = tag_collection
    
    async def execute(
        self,
        limit: int = 10,
        cursor: Optional[str] = None,
        category_id: Optional[str] = None,
        tag_id: Optional[str] = None,
        search: Optional[str] = None
    ) -> PaginatedResponse:
        
        
        pagination = CursorPaginationParams(limit=limit, cursor=cursor)
        cursor_data = pagination.decode_cursor()
        cursor_obj_id = cursor_data.get("_id") if cursor_data else None
        
        
        documents = await self.task_repo.find_by_cursor(
            limit=pagination.limit,
            cursor_obj_id=cursor_obj_id
        )
        
        
        tasks = []
        for doc in documents[:pagination.limit]:
            task_data = {
                "_id": str(doc["_id"]),
                "title": doc["title"],
                "description": doc["description"],
                "due_date": doc.get("due_date"),
                "status": doc["status"],
                "deleted": doc["deleted"],
                "created_at": doc["created_at"].isoformat(),
                "updated_at": doc["updated_at"].isoformat(),
                "categories": [],
                "tags": []
            }
            
           
            category_rels = await self.category_repo.find_categories_for_task(str(doc["_id"]))
            for rel in category_rels:
                cat = await self.category_collection.find_one({"_id": rel["category_id"]})
                if cat:
                    task_data["categories"].append({
                        "_id": str(cat["_id"]),
                        "name": cat["name"]
                    })
            
            
            tag_rels = await self.tag_repo.find_tags_for_task(str(doc["_id"]))
            for rel in tag_rels:
                tag = await self.tag_collection.find_one({"_id": rel["tag_id"]})
                if tag:
                    task_data["tags"].append({
                        "_id": str(tag["_id"]),
                        "name": tag["name"]
                    })
            
            tasks.append(task_data)
        
       
        next_cursor = None
        if len(documents) > pagination.limit:
            last_task = documents[pagination.limit - 1]
            next_cursor = CursorPaginationParams.encode_cursor({
                "_id": str(last_task["_id"])
            })
        
        total = await self.task_repo.count_active_tasks()
        
        return PaginatedResponse(
            items=tasks,
            next_cursor=next_cursor,
            total=total
        )
