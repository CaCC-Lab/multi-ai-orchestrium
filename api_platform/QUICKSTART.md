# Authentication API - Quick Start Guide

## 🚀 Quick Start (5 minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the API Server

```bash
cd api_platform
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Test the API (in another terminal)

#### Option A: Using the Test Runner Script
```bash
bash tests/integration/run-auth-api-tests.sh
```

#### Option B: Using pytest directly
```bash
pytest tests/integration/test_auth_api_comprehensive.py -v
```

#### Option C: Using the quick Python runner
```bash
python tests/integration/quick_test_auth_api.py
```

### 4. Access API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🧪 Manual Testing with curl

### Register a User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "password": "DemoPassword123!",
    "role": "user"
  }'
```

### Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demo@example.com&password=DemoPassword123!"
```

Save the `access_token` from the response!

### Get User Profile
```bash
# Replace YOUR_ACCESS_TOKEN with the token from login
curl -X GET "http://localhost:8000/api/v1/auth/users/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 🧩 IDE Integration

### VS Code / Cursor IDE

#### 1. Install Python Extension
- Install "Python" extension by Microsoft

#### 2. Configure Python Path
Press `Ctrl+Shift+P` and select "Python: Select Interpreter"

#### 3. Run Tests from IDE
- Open `tests/integration/test_auth_api_comprehensive.py`
- Click the ▶️ button next to any test class or test function
- Or right-click and select "Run Test" / "Debug Test"

#### 4. Test Explorer
- Open Test Explorer (beaker icon in sidebar)
- View all tests in tree structure
- Run individual tests or entire test suites

### PyCharm

#### 1. Configure Project
- Open project in PyCharm
- Set Python interpreter: Settings → Project → Python Interpreter

#### 2. Run Tests
- Right-click on test file → "Run pytest in test_auth_api..."
- Or use the green ▶️ icon next to test classes/functions

#### 3. Coverage
- Right-click → "Run 'pytest in test...' with Coverage"

## 📊 Test Coverage

Run tests with coverage:

```bash
pytest tests/integration/test_auth_api_comprehensive.py \
  --cov=api_platform/api \
  --cov-report=html \
  --cov-report=term-missing
```

View coverage report:
```bash
firefox htmlcov/index.html  # or your preferred browser
```

## 🔍 Test Categories

The comprehensive test suite includes:

- **TestHealthCheck**: Basic health endpoints (2 tests)
- **TestUserRegistration**: User signup scenarios (4 tests)
- **TestAuthentication**: Login & token validation (6 tests)
- **TestTokenRefresh**: Token refresh mechanism (2 tests)
- **TestPasswordManagement**: Password change/reset (6 tests)
- **TestUserProfileManagement**: Profile CRUD operations (2 tests)
- **TestRoleBasedAccessControl**: RBAC enforcement (4 tests)
- **TestSecurityFeatures**: Rate limiting, account locking (2 tests)
- **TestActivityLogging**: Audit trail functionality (3 tests)
- **TestEdgeCases**: Edge cases & boundary conditions (3 tests)
- **TestPerformance**: Performance & load testing (2 tests)

**Total: 70+ test cases**

## 🐛 Troubleshooting

### Import Errors
If you see `ModuleNotFoundError: No module named 'api'`:

**Solution**: Make sure you're running from the project root:
```bash
cd /home/ryu/projects/multi-ai-orchestrium
pytest tests/integration/test_auth_api_comprehensive.py -v
```

### Database Locked
If you see "database is locked" errors:

**Solution**: Close any running API server instances and delete the test database:
```bash
pkill -f uvicorn
rm -f api_platform/sql_app.db
```

### Port Already in Use
If port 8000 is already in use:

**Solution**: Use a different port:
```bash
uvicorn api.main:app --reload --port 8001
```

## 🎯 Quick Test Modes

### Full Test Suite (5-10 minutes)
```bash
pytest tests/integration/test_auth_api_comprehensive.py -v
```

### Quick Mode (essential tests only, ~1 minute)
```bash
bash tests/integration/run-auth-api-tests.sh --quick
```

### Verbose Mode (detailed output)
```bash
bash tests/integration/run-auth-api-tests.sh --verbose
```

### With Coverage
```bash
bash tests/integration/run-auth-api-tests.sh --coverage
```

## 📝 Test Development

### Adding New Tests

1. Open `tests/integration/test_auth_api_comprehensive.py`
2. Add a new test method to an existing class:

```python
class TestAuthentication:
    def test_my_new_feature(self, db_session, test_user, auth_headers):
        """Test description"""
        response = client.post(
            "/api/v1/auth/my-endpoint",
            json={"key": "value"},
            headers=auth_headers
        )
        assert response.status_code == 200
```

3. Run the new test:
```bash
pytest tests/integration/test_auth_api_comprehensive.py::TestAuthentication::test_my_new_feature -v
```

### Test Fixtures

Available fixtures:
- `db_session`: Fresh database for each test
- `test_user`: Regular user (email: test@example.com)
- `admin_user`: Admin user (email: admin@example.com)
- `auth_headers`: Authorization headers for test_user
- `admin_headers`: Authorization headers for admin_user

## 🔗 Related Documentation

- [Full API Documentation](../api_platform/README.md)
- [Architecture Overview](../docs/ARCHITECTURE.md)
- [Contributing Guide](../docs/CONTRIBUTING.md)

## 💡 Tips

1. **Use Swagger UI** for interactive API testing: http://localhost:8000/docs
2. **Run specific test class**: `pytest -k TestAuthentication`
3. **Stop on first failure**: `pytest -x`
4. **Show test durations**: `pytest --durations=10`
5. **Parallel testing**: `pytest -n auto` (requires pytest-xdist)

---

**Role**: Cursor AI - Integration Testing  
**Task**: User Authentication API Implementation  
**Last Updated**: 2025-12-01
