from fastapi import FastAPI
from contextlib import asynccontextmanager
from container import ContainerFactory
import punq
from controllers import task_controller, category_controller, tag_controller

@asynccontextmanager
async def lifespan(app: FastAPI):
    
    app.state.container = await ContainerFactory.get_container()
    print("Application started, database connected")
    yield
    await ContainerFactory.close()
    print("Application shutdown, database disconnected")

app = FastAPI(
    title="TaskBoard API",
    description="REST API for task management with clean architecture",
    version="1.0.0",
    lifespan=lifespan
)

async def get_container() -> punq.Container:
    
    return app.state.container


app.include_router(task_controller.router)
app.include_router(category_controller.router)
app.include_router(tag_controller.router)

@app.get("/health")
async def health_check():
    
    return {"status": "ok", "message": "TaskBoard API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
