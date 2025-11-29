"""
Quick verification script to test the API setup
Run this after setup to ensure everything is working
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from src import config
        print("✓ Config module")
        
        from src.models import user, task, project
        print("✓ Model modules")
        
        from src.routes import auth, tasks, projects
        print("✓ Route modules")
        
        from src.middleware import auth as auth_middleware
        print("✓ Middleware modules")
        
        from src.utils import validators, database
        print("✓ Utility modules")
        
        from src import main
        print("✓ Main application")
        
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False


def test_config():
    """Test configuration loading"""
    print("\nTesting configuration...")
    
    try:
        from src.config import settings
        
        print(f"✓ App name: {settings.APP_NAME}")
        print(f"✓ App version: {settings.APP_VERSION}")
        print(f"✓ Database URL: {settings.DATABASE_URL}")
        print(f"✓ JWT algorithm: {settings.JWT_ALGORITHM}")
        print(f"✓ Default role: {settings.DEFAULT_USER_ROLE}")
        
        # Check role hierarchy
        assert settings.ROLE_HIERARCHY["viewer"] == 1
        assert settings.ROLE_HIERARCHY["editor"] == 2
        assert settings.ROLE_HIERARCHY["admin"] == 3
        assert settings.ROLE_HIERARCHY["superuser"] == 4
        print("✓ Role hierarchy correct")
        
        return True
    except Exception as e:
        print(f"✗ Config error: {e}")
        return False


def test_database():
    """Test database initialization"""
    print("\nTesting database...")
    
    try:
        from src.utils.database import db
        
        # Initialize database
        db.init_db()
        print("✓ Database initialized")
        
        # Test query
        result = db.execute_query("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r['name'] for r in result]
        
        assert 'users' in tables
        assert 'projects' in tables
        assert 'tasks' in tables
        print(f"✓ All tables created: {', '.join(tables)}")
        
        return True
    except Exception as e:
        print(f"✗ Database error: {e}")
        return False


def test_validators():
    """Test validation functions"""
    print("\nTesting validators...")
    
    try:
        from src.utils.validators import validate_task, validate_project
        
        # Test valid task
        valid_task = {
            'title': 'Test Task',
            'status': 'pending',
            'priority': 'medium',
            'project_id': 1
        }
        errors = validate_task(valid_task)
        assert len(errors) == 0
        print("✓ Valid task passes validation")
        
        # Test invalid task
        invalid_task = {
            'title': 'AB',  # Too short
            'status': 'invalid',
            'priority': 'invalid',
        }
        errors = validate_task(invalid_task)
        assert len(errors) > 0
        print("✓ Invalid task fails validation")
        
        # Test valid project
        valid_project = {
            'name': 'Test Project',
            'status': 'active',
            'owner_id': 1
        }
        errors = validate_project(valid_project)
        assert len(errors) == 0
        print("✓ Valid project passes validation")
        
        return True
    except Exception as e:
        print(f"✗ Validator error: {e}")
        return False


def test_auth():
    """Test authentication utilities"""
    print("\nTesting authentication...")
    
    try:
        from src.middleware.auth import create_access_token, decode_token
        from src.utils.database import hash_password, verify_password
        
        # Test password hashing
        password = "TestPassword123"
        hashed = hash_password(password)
        assert verify_password(password, hashed)
        print("✓ Password hashing works")
        
        # Test JWT token
        token = create_access_token(user_id=1, email="test@example.com", role="editor")
        payload = decode_token(token)
        assert payload['user_id'] == 1
        assert payload['email'] == "test@example.com"
        assert payload['role'] == "editor"
        print("✓ JWT token creation and decoding works")
        
        return True
    except Exception as e:
        print(f"✗ Auth error: {e}")
        return False


def test_models():
    """Test Pydantic models"""
    print("\nTesting Pydantic models...")
    
    try:
        from src.models.user import UserCreate
        from src.models.task import TaskCreate
        from src.models.project import ProjectCreate
        
        # Test user model
        user = UserCreate(
            username="testuser",
            email="test@example.com",
            password="Test123456"
        )
        print("✓ User model validation works")
        
        # Test task model
        task = TaskCreate(
            title="Test Task",
            status="pending",
            priority="medium",
            project_id=1
        )
        print("✓ Task model validation works")
        
        # Test project model
        project = ProjectCreate(
            name="Test Project",
            status="active",
            owner_id=1
        )
        print("✓ Project model validation works")
        
        return True
    except Exception as e:
        print(f"✗ Model error: {e}")
        return False


def main():
    """Run all verification tests"""
    print("=" * 50)
    print("Task Management API - Verification")
    print("=" * 50)
    print()
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Configuration", test_config()))
    results.append(("Database", test_database()))
    results.append(("Validators", test_validators()))
    results.append(("Authentication", test_auth()))
    results.append(("Models", test_models()))
    
    print("\n" + "=" * 50)
    print("Verification Summary")
    print("=" * 50)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name:20} {status}")
    
    all_passed = all(result for _, result in results)
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✅ All checks passed!")
        print("=" * 50)
        print("\nYou can now start the server:")
        print("  uvicorn src.main:app --reload")
        print("\nThen visit: http://localhost:8000/docs")
        return 0
    else:
        print("❌ Some checks failed!")
        print("=" * 50)
        print("\nPlease check the errors above and fix them.")
        print("You may need to:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Create .env file: cp .env.example .env")
        print("  3. Check Python version: python --version (need 3.8+)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
