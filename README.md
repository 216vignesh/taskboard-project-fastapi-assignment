# TaskBoard API

A clean architecture REST API for task management with support for categories, tags, and cursor-based pagination.

## Quick Start

### Prerequisites
- Python 3.9+
- MongoDB (local or remote)
- pip

### Installation

1. **Clone and setup**
   ```bash
   git clone <repo>
   cd taskboard-project-fastapi
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment**
   
   Create `.env` file in project root:
   ```env
   MONGODB_URL=mongodb://localhost:27017
   DATABASE_NAME=taskboard
   DEBUG=True
   ```

3. **Start MongoDB**
   Use your local or cloud instance of MongoDB and specify the connection string accordingly in your .env file

4. **Run the server**
   ```bash
   python main.py
   ```
   
   Server runs on `http://localhost:8000`

5. **Interactive API docs**
   
   Visit `http://localhost:8000/docs` (Swagger UI)

## Testing

Run this test suite for testing all the API endpoints for this project:
```bash
python test_taskboard_api.py
```

This creates 3 categories, 5 tags, 15 tasks, and tests all CRUD operations plus pagination.


## Architecture

**Clean Architecture with Clear Separation:**

1. **Controllers** - HTTP layer, handles requests/responses
2. **Use Cases** - Business logic, orchestrates operations
3. **Repositories** - Data access, MongoDB operations
4. **Schemas** - Input validation with Pydantic

**Flow:** Request → Controller → Use Case → Repository → MongoDB

**Key Features:**
- Async/await throughout (Motor for MongoDB)
- Dependency injection (Punq container)
- Cursor-based pagination for scalability
- Soft delete support
- Type hints and validation

## API Endpoints

### Tasks
- `POST /tasks` - Create task
- `GET /tasks` - List tasks (paginated)
- `GET /tasks/{id}` - Get task
- `PATCH /tasks/{id}/status` - Update status
- `DELETE /tasks/{id}` - Soft delete

### Categories
- `POST /categories` - Create
- `GET /categories` - List all
- `GET /categories/{id}` - Get one
- `PATCH /categories/{id}` - Update
- `DELETE /categories/{id}` - Delete

### Tags
- `POST /tags` - Create
- `GET /tags` - List all
- `GET /tags/{id}` - Get one
- `PATCH /tags/{id}` - Update
- `DELETE /tags/{id}` - Delete

## Example Usage

```bash
# Create category
curl -X POST http://localhost:8000/categories \
  -H "Content-Type: application/json" \
  -d '{"name":"Work","description":"Work tasks"}'

# Create task with cursor pagination
curl "http://localhost:8000/tasks?limit=10&cursor=<next_cursor>"

# Update task status
curl -X PATCH http://localhost:8000/tasks/<id>/status \
  -H "Content-Type: application/json" \
  -d '{"status":"completed"}'
```

## .env Configuration

| Variable | Description | Example |
|----------|-------------|---------|
| `MONGODB_URL` | MongoDB connection string | `mongodb://localhost:27017` |
| `DATABASE_NAME` | Database name | `taskboard` |
| `DEBUG` | Debug mode | `True` or `False` |

For production, use MongoDB Atlas:
```env
MONGODB_URL=mongodb+srv://user:password@cluster.mongodb.net/?retryWrites=true
```

## Tech Stack

- **Framework:** FastAPI
- **Database:** MongoDB (Motor async driver)
- **Validation:** Pydantic v2
- **DI Container:** Punq
- **Testing:** httpx + custom test suite

## Notes

- All timestamps are stored as UTC
- Task deletion is soft delete (marked as deleted, not removed)
- Pagination uses cursor-based approach (more efficient than offset)
- MongoDB indexes automatically created on first insert
