import punq
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from config import settings
from repositories.task_repository import TaskRepository
from repositories.category_repository import CategoryRepository
from repositories.tag_repository import TagRepository
from repositories.relationship_repository import TaskCategoryRepository, TaskTagRepository
from use_cases.create_task_use_case import CreateTaskUseCase
from use_cases.create_category_use_case import CreateCategoryUseCase
from use_cases.create_tag_use_case import CreateTagUseCase
from use_cases.list_tasks_use_case import ListTasksUseCase
from use_cases.update_task_status_use_case import UpdateTaskStatusUseCase
from use_cases.delete_task_use_case import DeleteTaskUseCase
from use_cases.create_category_use_case import CreateCategoryUseCase
from use_cases.create_tag_use_case import CreateTagUseCase

class ContainerFactory:
    _container = None
    _db = None
    
    @classmethod
    async def get_container(cls) -> punq.Container:
        
        if cls._container is None:
            cls._container = await cls._create_container()
        return cls._container
    
    @classmethod
    async def _create_container(cls) -> punq.Container:
        
        container = punq.Container()
        
        
        client = AsyncIOMotorClient(settings.MONGODB_URL)
        db = client[settings.DATABASE_NAME]
        
        
        container.register(
            TaskRepository,
            instance=TaskRepository(db["tasks"])
        )
        container.register(
            CategoryRepository,
            instance=CategoryRepository(db["categories"])
        )
        container.register(
            TagRepository,
            instance=TagRepository(db["tags"])
        )
        container.register(
            TaskCategoryRepository,
            instance=TaskCategoryRepository(db["tasks_categories"])
        )
        container.register(
            TaskTagRepository,
            instance=TaskTagRepository(db["tasks_tags"])
        )
        
        
        container.register(CreateTaskUseCase)
        container.register(CreateCategoryUseCase)
        container.register(CreateTagUseCase)
        container.register(
            ListTasksUseCase,
            instance=ListTasksUseCase(
                task_repo=container.resolve(TaskRepository),
                category_repo=container.resolve(TaskCategoryRepository),
                tag_repo=container.resolve(TaskTagRepository),
                category_collection=db["categories"],
                tag_collection=db["tags"]
            )
        )
        container.register(UpdateTaskStatusUseCase)
        container.register(DeleteTaskUseCase)
        container.register(AsyncIOMotorDatabase, instance=db)
        
        cls._db = db
        return container
    
    @classmethod
    async def close(cls):
        
        if cls._db:
            cls._db.client.close()
