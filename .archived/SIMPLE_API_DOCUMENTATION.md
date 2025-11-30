# Simple Task Management API

A simple REST API for managing tasks with basic CRUD operations.

## Getting Started

### Prerequisites
- Python 3.6+
- Flask (`pip install flask`)

### Running the API
```bash
python simple_api_example.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### List all tasks
```
GET /api/v1/tasks
```

**Query Parameters:**
- `status` (optional): Filter by status ("pending" or "completed")

**Example Request:**
```bash
curl -X GET http://localhost:5000/api/v1/tasks
```

**Example Response:**
```json
{
  "tasks": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "title": "Sample task",
      "description": "A sample task description",
      "status": "pending",
      "created_at": "2023-11-29T10:00:00Z",
      "updated_at": "2023-11-29T10:00:00Z"
    }
  ]
}
```

### Get a specific task
```
GET /api/v1/tasks/{id}
```

**Example Request:**
```bash
curl -X GET http://localhost:5000/api/v1/tasks/550e8400-e29b-41d4-a716-446655440000
```

**Example Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Sample task",
  "description": "A sample task description",
  "status": "pending",
  "created_at": "2023-11-29T10:00:00Z",
  "updated_at": "2023-11-29T10:00:00Z"
}
```

### Create a new task
```
POST /api/v1/tasks
```

**Request Body:**
```json
{
  "title": "New task title",
  "description": "New task description"
}
```

**Example Request:**
```bash
curl -X POST http://localhost:5000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "New task", "description": "A new task to do"}'
```

**Example Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "title": "New task",
  "description": "A new task to do",
  "status": "pending",
  "created_at": "2023-11-29T10:00:00Z",
  "updated_at": "2023-11-29T10:00:00Z"
}
```

### Update a task
```
PUT /api/v1/tasks/{id}
```

**Request Body:**
```json
{
  "title": "Updated task title",
  "description": "Updated task description",
  "status": "completed"
}
```

**Example Request:**
```bash
curl -X PUT http://localhost:5000/api/v1/tasks/550e8400-e29b-41d4-a716-446655440000 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated task", "status": "completed"}'
```

**Example Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Updated task",
  "description": "A sample task description",
  "status": "completed",
  "created_at": "2023-11-29T10:00:00Z",
  "updated_at": "2023-11-29T11:00:00Z"
}
```

### Delete a task
```
DELETE /api/v1/tasks/{id}
```

**Example Request:**
```bash
curl -X DELETE http://localhost:5000/api/v1/tasks/550e8400-e29b-41d4-a716-446655440000
```

**Example Response:**
```
Status: 204 No Content
```

## Error Responses

All error responses follow this format:
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message"
  }
}
```

### Common Error Codes:
- `TASK_NOT_FOUND`: Requested task does not exist
- `INVALID_REQUEST`: Request body is invalid or missing required fields
- `INVALID_STATUS`: Status field is not 'pending' or 'completed'