# Task Management API - Developer Guide

## Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows (WSL):
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# At minimum, change SECRET_KEY to a strong random string
```

### 3. Initialize Database

```bash
# Initialize the database schema
python -m src.utils.database init
```

### 4. Run the Application

```bash
# Development mode with auto-reload
uvicorn src.main:app --reload

# Production mode
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### 5. Test the API

Access the interactive API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Development Workflow

### Creating a New User

```bash
curl -X POST "http://localhost:8000/api/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "SecurePass123"
  }'
```

### Login and Get Token

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123"
  }'
```

### Using the Token

```bash
# Save token to variable
TOKEN="your-jwt-token-here"

# Make authenticated request
curl -X GET "http://localhost:8000/api/tasks/" \
  -H "Authorization: Bearer $TOKEN"
```

## Testing

### Run All Tests

```bash
pytest tests/
```

### Run Specific Test File

```bash
pytest tests/test_auth.py
```

### Run with Coverage

```bash
pytest --cov=src tests/
```

## Code Patterns

### Adding a New Endpoint

1. **Define the route in appropriate router file**
2. **Add authentication decorator based on operation type:**
   - GET operations: `@require_auth(role='viewer')`
   - POST/PUT operations: `@require_auth(role='editor')`
   - DELETE operations: `@require_auth(role='admin')`

Example:

```python
@router.post("/resource")
@require_auth(role='editor')
async def create_resource(data: ResourceCreate, current_user: dict):
    # Implementation
    pass
```

### Role Hierarchy

Remember the role hierarchy when implementing features:

```
superuser (level 4) > admin (level 3) > editor (level 2) > viewer (level 1)
```

Any role can access endpoints requiring lower-level roles.

## Common Tasks

### Adding a New Validation Rule

1. Add validator to appropriate model in `src/models/`
2. Update corresponding utility validator in `src/utils/validators.py`
3. Update README with new validation rule
4. Add test for validation

### Changing Default Role

Edit `src/config.py`:

```python
DEFAULT_USER_ROLE = "editor"  # Change to desired default
```

### Adding a New Role

1. Update `ROLE_HIERARCHY` in `src/config.py`
2. Update README documentation
3. Update all relevant endpoint decorators

## Troubleshooting

### Database Issues

```bash
# Reset database
rm task_api.db
python -m src.utils.database init
```

### Token Issues

- Check that SECRET_KEY is set in .env
- Verify token hasn't expired (default: 24 hours)
- Ensure token is sent as "Bearer {token}" in Authorization header

### Import Errors

```bash
# Ensure you're in the project root and virtual environment is activated
cd /path/to/task-api
source venv/bin/activate
```

## Project Structure Details

```
src/
├── main.py              # FastAPI app, middleware, global handlers
├── config.py            # Environment variables, settings
├── models/              # Pydantic models for validation
│   ├── user.py
│   ├── task.py
│   └── project.py
├── routes/              # API endpoints
│   ├── auth.py          # Authentication routes
│   ├── tasks.py         # Task CRUD
│   └── projects.py      # Project CRUD
├── middleware/
│   └── auth.py          # JWT authentication, RBAC decorators
└── utils/
    ├── validators.py    # Input validation utilities
    └── database.py      # Database connection, queries

tests/
├── test_auth.py         # Authentication tests
├── test_tasks.py        # Task endpoint tests
└── test_projects.py     # Project endpoint tests
```

## Best Practices

1. **Always use the authentication decorator** on protected endpoints
2. **Follow the role pattern** from README consistently
3. **Validate input** using both Pydantic models and utility validators
4. **Return appropriate HTTP status codes** as documented in README
5. **Use consistent error response format** for all errors
6. **Write tests** for new features before implementation
7. **Document** new endpoints in README

## Security Notes

- Never commit `.env` file with real credentials
- Always hash passwords before storage (use `hash_password()`)
- JWT tokens are stateless - cannot be revoked without implementing a blacklist
- Use strong SECRET_KEY in production (at least 32 random characters)
- Enable HTTPS in production environments
