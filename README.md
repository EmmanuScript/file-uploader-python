# Task Management API

A RESTful API for managing tasks and projects with role-based access control, built with Python FastAPI.

## 📋 Project Overview

This is a production-ready task management system that allows users to create, update, and manage tasks within projects. The API implements role-based access control (RBAC) with different permission levels for various operations.

## 🏗️ Architecture

### Project Structure

```
task-api/
├── src/
│   ├── main.py              # Application entry point
│   ├── config.py            # Configuration settings
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py          # User data model
│   │   ├── task.py          # Task data model
│   │   └── project.py       # Project data model
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── tasks.py         # Task CRUD endpoints
│   │   └── projects.py      # Project CRUD endpoints
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── auth.py          # Authentication middleware
│   └── utils/
│       ├── __init__.py
│       ├── validators.py    # Input validation utilities
│       └── database.py      # Database connection utilities
├── tests/
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_tasks.py
│   └── test_projects.py
├── requirements.txt
├── .env.example
└── README.md
```

## 🔐 Authentication & Authorization

### Role-Based Access Control

The API uses a decorator-based approach for role-based access control. All roles are hierarchical:

- **viewer** - Can only read (GET requests)
- **editor** - Can read and create/update (GET, POST, PUT)
- **admin** - Can read, create, update, and delete (GET, POST, PUT, DELETE)
- **superuser** - Full system access including user management

### Role Hierarchy

```
superuser > admin > editor > viewer
```

### Authentication Pattern

All endpoints use the `@require_auth(role='role_name')` decorator pattern:

```python
@require_auth(role='viewer')  # Minimum role required
async def get_task(task_id: int):
    # Endpoint logic
```

### Default Roles

- New user signups are automatically assigned the **editor** role
- The first user created becomes a **superuser**
- Role changes require **admin** or **superuser** permissions

## 📡 API Endpoints

### Authentication Endpoints

```
POST   /api/auth/signup       # Create new user account (public)
POST   /api/auth/login        # Login and receive JWT token (public)
GET    /api/auth/me           # Get current user info (authenticated)
POST   /api/auth/logout       # Logout (authenticated)
```

### Task Endpoints

```
GET    /api/tasks             # List all tasks (viewer+)
GET    /api/tasks/{id}        # Get specific task (viewer+)
POST   /api/tasks             # Create new task (editor+)
PUT    /api/tasks/{id}        # Update task (editor+)
DELETE /api/tasks/{id}        # Delete task (admin+)
```

### Project Endpoints

```
GET    /api/projects          # List all projects (viewer+)
GET    /api/projects/{id}     # Get specific project (viewer+)
POST   /api/projects          # Create new project (editor+)
PUT    /api/projects/{id}     # Update project (editor+)
DELETE /api/projects/{id}     # Delete project (admin+)
```

## 🔍 Validation Rules

### Task Validation

Tasks must include the following fields:

- **title** (required): 3-200 characters, alphanumeric with spaces and punctuation
- **description** (optional): Up to 2000 characters
- **status** (required): One of ['pending', 'in_progress', 'completed', 'cancelled']
- **priority** (required): One of ['low', 'medium', 'high', 'urgent']
- **due_date** (optional): ISO 8601 format, must be future date
- **project_id** (required): Valid project ID that exists in database
- **assigned_to** (optional): Valid user ID

### Project Validation

Projects must include:

- **name** (required): 3-100 characters, unique within organization
- **description** (optional): Up to 1000 characters
- **status** (required): One of ['active', 'archived', 'planning']
- **owner_id** (required): Valid user ID

### User Validation

User accounts require:

- **email** (required): Valid email format, unique
- **password** (required): Minimum 8 characters, at least one uppercase, one lowercase, one number
- **username** (required): 3-30 characters, alphanumeric and underscores only, unique
- **role** (automatic): Set to 'editor' on signup

## 🚨 Error Handling

### HTTP Status Codes

The API follows RESTful status code conventions:

**Success Codes:**

- `200 OK` - Successful GET, PUT requests
- `201 Created` - Successful POST requests creating new resources
- `204 No Content` - Successful DELETE requests

**Client Error Codes:**

- `400 Bad Request` - Invalid input, validation errors
- `401 Unauthorized` - Missing or invalid authentication token
- `403 Forbidden` - Authenticated but insufficient permissions
- `404 Not Found` - Resource doesn't exist
- `409 Conflict` - Resource already exists (e.g., duplicate email)
- `422 Unprocessable Entity` - Request format is valid but semantically incorrect

**Server Error Codes:**

- `500 Internal Server Error` - Unexpected server errors
- `503 Service Unavailable` - Database or external service unavailable

### Error Response Format

All errors return a consistent JSON structure:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Task validation failed",
    "details": {
      "title": "Title must be between 3 and 200 characters",
      "priority": "Priority must be one of: low, medium, high, urgent"
    }
  }
}
```

### Common Error Codes

- `VALIDATION_ERROR` - Input validation failed
- `AUTHENTICATION_REQUIRED` - No authentication token provided
- `INVALID_TOKEN` - Token is malformed or expired
- `INSUFFICIENT_PERMISSIONS` - User lacks required role
- `RESOURCE_NOT_FOUND` - Requested resource doesn't exist
- `DUPLICATE_RESOURCE` - Resource with same identifier already exists
- `DATABASE_ERROR` - Database operation failed

## 💾 Database Schema

### Users Table

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(30) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'editor',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Projects Table

```sql
CREATE TABLE projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'planning',
    owner_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES users(id)
);
```

### Tasks Table

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'pending',
    priority VARCHAR(20) DEFAULT 'medium',
    due_date TIMESTAMP,
    project_id INTEGER NOT NULL,
    assigned_to INTEGER,
    created_by INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id),
    FOREIGN KEY (assigned_to) REFERENCES users(id),
    FOREIGN KEY (created_by) REFERENCES users(id)
);
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
# Application
APP_NAME=Task Management API
APP_VERSION=1.0.0
DEBUG=false
HOST=0.0.0.0
PORT=8000

# Database
DATABASE_URL=sqlite:///./task_api.db
# For PostgreSQL: postgresql://user:password@localhost:5432/taskdb

# Security
SECRET_KEY=your-secret-key-here-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:8080
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip

### Installation

1. Clone the repository

```bash
git clone <repository-url>
cd task-api
```

2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies

```bash
pip install -r requirements.txt
```

4. Set up environment variables

```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Initialize database

```bash
python -m src.utils.database init
```

6. Run the application

```bash
uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

## 🧪 Testing

Run the test suite:

```bash
pytest tests/
```

Run with coverage:

```bash
pytest --cov=src tests/
```

## 📝 Development Notes

### Code Style Conventions

- All write operations (POST, PUT, DELETE) require authentication
- Read operations (GET) require minimum **viewer** role
- Create/Update operations (POST, PUT) require minimum **editor** role
- Delete operations (DELETE) require minimum **admin** role
- All database operations use async/await patterns
- Input validation happens before authentication checks for better error messages
- Passwords are hashed using bcrypt before storage
- JWT tokens expire after 24 hours (configurable via JWT_EXPIRATION_HOURS)

### Common Patterns

**Creating Protected Endpoints:**

```python
from src.middleware.auth import require_auth

@router.post("/resource")
@require_auth(role='editor')  # Minimum role required
async def create_resource(data: ResourceCreate):
    # Implementation
    pass
```

**Validation:**

```python
from src.utils.validators import validate_task

# Validate before processing
errors = validate_task(task_data)
if errors:
    raise ValidationException(errors)
```

## 🐛 Known Issues / TODO

- [ ] TODO: Add rate limiting to prevent API abuse
- [ ] TODO: Implement email verification for new signups
- [ ] TODO: Add task assignment notifications
- [ ] TODO: Implement task comments/activity log
- [ ] TODO: Add bulk operations for tasks (bulk update, bulk delete)
- [ ] TODO: Implement task filtering by status, priority, assignee
- [ ] TODO: Add project archival with cascading task updates
- [ ] Missing: Password reset functionality (security requirement)
- [ ] Missing: Task search endpoint with full-text search
- [ ] Incomplete: Project members management (add/remove team members)

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

1. Follow the existing code patterns
2. Ensure all tests pass
3. Add tests for new features
4. Update documentation
5. Follow role-based access patterns consistently

## 📞 Support

For issues or questions, please create an issue in the repository.
