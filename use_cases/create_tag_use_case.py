from repositories.tag_repository import TagRepository
from schemas.tag_schema import CreateTagRequest
from datetime import datetime

class CreateTagUseCase:
    
    
    def __init__(self, tag_repo: TagRepository):
        self.tag_repo = tag_repo
    
    async def execute(self, request: CreateTagRequest) -> str:
        
        
        if not request.name or not request.name.strip():
            raise ValueError("Tag name cannot be empty")
        
        
        tag_data = {
            "name": request.name.strip(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        
        tag_id = await self.tag_repo.insert_one(tag_data)
        
        return tag_id
