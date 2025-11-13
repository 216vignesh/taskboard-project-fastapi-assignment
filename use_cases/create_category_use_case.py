from repositories.category_repository import CategoryRepository
from schemas.category_schema import CreateCategoryRequest
from datetime import datetime

class CreateCategoryUseCase:
    
    def __init__(self, category_repo: CategoryRepository):
        self.category_repo = category_repo
    
    async def execute(self, request: CreateCategoryRequest) -> str:
        
        
        if not request.name or not request.name.strip():
            raise ValueError("Category name cannot be empty")
        
        
        category_data = {
            "name": request.name.strip(),
            "description": request.description or "",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        
        category_id = await self.category_repo.insert_one(category_data)
        
        return category_id
