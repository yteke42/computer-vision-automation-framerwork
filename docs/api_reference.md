# API Reference

## REST API Endpoints

The framework provides a RESTful API for task management, monitoring, and system control.

### Base URL

```
http://localhost:5000
```

### Task Management

#### Get All Tasks
```http
GET /api/tasks
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Task-001",
    "credentials": "user:pass",
    "progress": 50,
    "status": "running",
    "is_running": true,
    "is_ready": true,
    "is_post_processed": false,
    "is_completed": false,
    "node_name": "worker-01",
    "created_at": "2024-01-01T10:00:00",
    "updated_at": "2024-01-01T10:30:00",
    "metadata": [],
    "notes": "Example task"
  }
]
```

#### Get Task by ID
```http
GET /api/task/<id>
```

**Response:**
```json
{
  "id": 1,
  "name": "Task-001",
  "credentials": "user:pass",
  "progress": 50,
  "status": "running",
  ...
}
```

#### Create New Task
```http
POST /api/tasks
Content-Type: application/json

{
  "name": "Task-002",
  "credentials": "user:pass",
  "notes": "New task"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Task Task-002 added successfully!",
  "task_id": 2
}
```

#### Update Task Progress
```http
POST /api/task/<id>/progress
Content-Type: application/json

{
  "progress": 75
}
```

**Response:**
```json
{
  "success": true,
  "message": "Progress updated to 75%"
}
```

#### Mark Task as Completed
```http
POST /api/task/<id>/complete
Content-Type: application/json

{
  "metadata": ["extracted", "data"]
}
```

**Response:**
```json
{
  "success": true,
  "message": "Task marked as completed"
}
```

#### Release Task
```http
POST /api/task/<id>/release
```

**Response:**
```json
{
  "success": true,
  "message": "Task released"
}
```

#### Delete Task
```http
DELETE /api/task/<id>
```

**Response:**
```json
{
  "success": true,
  "message": "Task deleted successfully!"
}
```

### Statistics

#### Get System Statistics
```http
GET /api/stats
```

**Response:**
```json
{
  "total_tasks": 100,
  "completed_tasks": 45,
  "running_tasks": 5,
  "pending_tasks": 50,
  "post_processing_ready": 10
}
```

### Task Search

#### Search Tasks
```http
GET /api/search_tasks?q=search_term
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Task-001",
    "progress": 50,
    ...
  }
]
```

### Worker Nodes

#### Get All Worker Nodes
```http
GET /api/nodes
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "worker-01",
    "is_active": true,
    "last_heartbeat": "2024-01-01T10:30:00",
    "created_at": "2024-01-01T09:00:00"
  }
]
```

## Web Dashboard Routes

### Main Dashboard
```http
GET /
```

Main dashboard page with task list, statistics, and management interface.

### Add Task
```http
POST /add_task
Content-Type: application/x-www-form-urlencoded

name=Task-001&credentials=user:pass&notes=Example
```

### Update Task
```http
POST /update_task/<id>
Content-Type: application/x-www-form-urlencoded

field=progress&value=75
```

### Update Multiple Fields
```http
POST /update_task_multiple/<id>
Content-Type: application/x-www-form-urlencoded

progress=75&status=running&notes=Updated
```

### Delete Task
```http
POST /delete_task/<id>
```

### Search Tasks
```http
GET /search_tasks?q=search_term
```

## Error Responses

All API endpoints return appropriate HTTP status codes:

- `200 OK` - Success
- `400 Bad Request` - Invalid request data
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

Error response format:
```json
{
  "error": "Error message description"
}
```

## Authentication

Currently, the API does not require authentication. For production use, consider adding:
- API key authentication
- JWT tokens
- Basic authentication
- OAuth2

## Rate Limiting

No rate limiting is currently implemented. For production use, consider adding rate limiting to prevent abuse.

## CORS

The API supports CORS for cross-origin requests. Configure CORS settings in `src/web/app.py` if needed.
