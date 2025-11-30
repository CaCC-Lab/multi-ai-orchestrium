# User Management System Documentation

## Overview

The Multi-AI Orchestrium includes a comprehensive enterprise-grade user management system with role-based access control (RBAC), activity logging, and advanced search capabilities.

## Features

### 1. Role-Based Access Control (RBAC)

The system implements a four-tier role hierarchy:

#### Role Hierarchy (from highest to lowest)

1. **ADMIN** - Full system access
   - Can delete users
   - Can change user roles
   - Can access all activity logs
   - All MANAGER permissions

2. **MANAGER** - Management access
   - Can update other users (except roles)
   - Can access all activity logs
   - Can view activity statistics
   - All USER permissions

3. **USER** - Standard access (default)
   - Can update own profile
   - Can view own activity logs
   - Can view user list
   - All VIEWER permissions

4. **VIEWER** - Read-only access
   - Can view own profile
   - Can view own activity logs

### 2. User Management Endpoints

#### Register User
```http
POST /register
Content-Type: application/json

{
  "username": "string",
  "email": "string",
  "password": "string",
  "role": "user|admin|manager|viewer"  // optional, defaults to "user"
}

Response: 200 OK
{
  "access_token": "jwt_token_string",
  "token_type": "bearer"
}
```

#### Login
```http
POST /login
Content-Type: application/json

{
  "username": "string",
  "password": "string"
}

Response: 200 OK
{
  "access_token": "jwt_token_string",
  "token_type": "bearer"
}
```

#### Get Current User
```http
GET /users/me
Authorization: Bearer {access_token}

Response: 200 OK
{
  "username": "string",
  "email": "string",
  "disabled": false,
  "role": "user",
  "created_at": "2025-11-27T10:30:00",
  "last_login": "2025-11-27T10:30:00"
}
```

#### List Users (with filtering, sorting, pagination)
```http
GET /users?role=admin&disabled=false&search=john&sort_by=username&order=asc&limit=50&offset=0
Authorization: Bearer {access_token}

Query Parameters:
  - role: Filter by role (admin|manager|user|viewer)
  - disabled: Filter by disabled status (true|false)
  - search: Search by username or email (case-insensitive)
  - sort_by: Sort field (username|email|created_at|last_login)
  - order: Sort order (asc|desc)
  - limit: Maximum results (1-1000, default: 100)
  - offset: Skip results (default: 0)

Response: 200 OK
[
  {
    "username": "string",
    "email": "string",
    "disabled": false,
    "role": "user",
    "created_at": "2025-11-27T10:30:00",
    "last_login": "2025-11-27T10:30:00"
  },
  ...
]
```

#### Get User by Username
```http
GET /users/{username}
Authorization: Bearer {access_token}

Response: 200 OK
{
  "username": "string",
  "email": "string",
  "disabled": false,
  "role": "user",
  "created_at": "2025-11-27T10:30:00",
  "last_login": "2025-11-27T10:30:00"
}
```

#### Update User
```http
PUT /users/{username}
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "email": "newemail@example.com",  // optional
  "disabled": true,                  // optional
  "role": "manager"                  // optional, requires ADMIN role
}

Permissions:
  - Users can update themselves
  - MANAGER and ADMIN can update other users (except roles)
  - Only ADMIN can change roles

Response: 200 OK
{
  "username": "string",
  "email": "string",
  "disabled": false,
  "role": "user",
  "created_at": "2025-11-27T10:30:00",
  "last_login": "2025-11-27T10:30:00"
}
```

#### Delete User (ADMIN only)
```http
DELETE /users/{username}
Authorization: Bearer {access_token}

Permissions:
  - Requires ADMIN role
  - Cannot delete own account

Response: 200 OK
{
  "message": "User {username} deleted successfully"
}
```

### 3. Activity Logging

All user actions are automatically logged for audit purposes.

#### Logged Actions

- `user_registered` - User registration
- `user_logged_in` - Successful login
- `login_failed` - Failed login attempt
- `list_users` - Viewing user list
- `user_updated` - User profile update
- `user_deleted` - User deletion

#### Activity Log Endpoints

##### Get All Activity Logs (MANAGER/ADMIN only)
```http
GET /activity-logs?username=john&action=user_logged_in&limit=100&offset=0
Authorization: Bearer {access_token}

Query Parameters:
  - username: Filter by username (optional)
  - action: Filter by action type (optional)
  - limit: Maximum results (1-1000, default: 100)
  - offset: Skip results (default: 0)

Response: 200 OK
[
  {
    "id": "unique_id",
    "username": "john",
    "action": "user_logged_in",
    "timestamp": "2025-11-27T10:30:00",
    "details": {"key": "value"},
    "ip_address": "192.168.1.1"
  },
  ...
]
```

##### Get Own Activity Logs
```http
GET /activity-logs/me?action=user_logged_in&limit=50&offset=0
Authorization: Bearer {access_token}

Query Parameters:
  - action: Filter by action type (optional)
  - limit: Maximum results (1-500, default: 50)
  - offset: Skip results (default: 0)

Response: 200 OK
[
  {
    "id": "unique_id",
    "username": "current_user",
    "action": "user_logged_in",
    "timestamp": "2025-11-27T10:30:00",
    "details": {"key": "value"},
    "ip_address": "192.168.1.1"
  },
  ...
]
```

##### Get Activity Statistics (MANAGER/ADMIN only)
```http
GET /activity-logs/stats
Authorization: Bearer {access_token}

Response: 200 OK
{
  "total_activities": 1234,
  "actions": {
    "user_logged_in": 456,
    "user_registered": 123,
    "user_updated": 78
  },
  "top_users": {
    "user1": 100,
    "user2": 85,
    "user3": 70
  },
  "unique_users": 50
}
```

## Security Features

### 1. Password Security
- Passwords are hashed using PBKDF2 with SHA-256
- 100,000 iterations for strong security
- Random salt per password (16 bytes)
- Salts are stored with hashes

### 2. JWT Token Authentication
- JSON Web Tokens with HS256 algorithm
- 30-minute expiration time
- Signed with secret key
- Token includes username in payload

### 3. Permission Checks
- Role-based access control on all endpoints
- Automatic permission validation
- Hierarchical role system
- Fine-grained access control

### 4. Activity Logging
- All sensitive actions logged
- IP address tracking
- Timestamp recording
- Detailed action metadata

### 5. API Security
- Bearer token authentication
- Secure password storage
- No password exposure in responses
- Automatic token expiration

## Configuration

### Environment Variables

```bash
# JWT Secret Key (IMPORTANT: Change in production!)
JWT_SECRET_KEY="your-secret-key-here"

# Access token expiration (minutes)
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API Key for API key authentication
ORCHESTRIUM_API_KEY="your-api-key-here"
```

## Testing

### Running Tests

```bash
# Test basic user management
python test_user_management.py

# Test user integration (CRUD operations)
python test_user_integration.py

# Test user roles and permissions
python test_user_roles.py

# Test search, filtering, and pagination
python test_user_search.py

# Run all tests
pytest test_user*.py -v
```

### Test Coverage

The test suite includes:

- **Password Hashing** (5 tests)
  - Hash creation
  - Password verification
  - Salt randomness

- **JWT Tokens** (2 tests)
  - Token creation
  - Token expiration

- **User Database** (2 tests)
  - User retrieval
  - Non-existent user handling

- **Authentication** (3 tests)
  - Valid credentials
  - Invalid password
  - Invalid username

- **API Routes** (11 tests)
  - Registration
  - Login
  - User retrieval
  - Protected routes

- **User Lifecycle** (2 tests)
  - Full CRUD operations
  - Multiple user management

- **Edge Cases** (4 tests)
  - Non-existent users
  - Duplicate usernames
  - Update operations

- **Role-Based Access Control** (12 tests)
  - Permission checks
  - Role hierarchy
  - Access restrictions

- **Search and Filtering** (8 tests)
  - Username search
  - Email search
  - Case-insensitive search
  - Role filtering
  - Status filtering
  - Combined filters

- **Pagination** (3 tests)
  - Limit parameter
  - Offset parameter
  - Pagination with filters

- **Sorting** (3 tests)
  - Sort by username
  - Sort by email
  - Ascending/descending order

- **Activity Logs** (4 tests)
  - Log viewing permissions
  - Own log access
  - Statistics access

## Usage Examples

### Example 1: Create Admin User

```bash
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "email": "admin@example.com",
    "password": "secure_password",
    "role": "admin"
  }'
```

### Example 2: Search Users

```bash
# Get token first
TOKEN=$(curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"secure_password"}' \
  | jq -r '.access_token')

# Search for users
curl -X GET "http://localhost:8000/users?search=john&role=user&limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

### Example 3: Update User Role (Admin Only)

```bash
curl -X PUT "http://localhost:8000/users/john" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "manager"
  }'
```

### Example 4: View Activity Logs

```bash
# Get all logs (Manager/Admin)
curl -X GET "http://localhost:8000/activity-logs?action=user_logged_in&limit=50" \
  -H "Authorization: Bearer $TOKEN"

# Get own logs
curl -X GET "http://localhost:8000/activity-logs/me" \
  -H "Authorization: Bearer $TOKEN"

# Get statistics
curl -X GET "http://localhost:8000/activity-logs/stats" \
  -H "Authorization: Bearer $TOKEN"
```

## Migration from Basic Auth

If you're migrating from the basic authentication system:

1. All existing users will have the default `USER` role
2. Admin users should be manually upgraded to `ADMIN` role
3. Activity logs will start recording after system upgrade
4. JWT tokens remain compatible

## Production Considerations

### 1. Database
- Replace in-memory storage with persistent database (PostgreSQL, MySQL)
- Implement proper database migrations
- Add database indexes for performance

### 2. Security
- Change `JWT_SECRET_KEY` to a strong random value
- Use HTTPS for all API endpoints
- Implement rate limiting
- Add request validation middleware
- Consider adding 2FA (Two-Factor Authentication)

### 3. Logging
- Store activity logs in database
- Implement log rotation
- Add log retention policies
- Consider using centralized logging (ELK stack, Splunk)

### 4. Monitoring
- Add metrics collection (Prometheus)
- Implement health checks
- Monitor authentication failures
- Track API usage

### 5. Scalability
- Implement token refresh mechanism
- Use Redis for session management
- Add caching layer
- Consider microservices architecture

## Troubleshooting

### Issue: Token Expired
**Solution**: Login again to get a new token. Consider implementing token refresh.

### Issue: Insufficient Permissions
**Solution**: Check user role. Contact admin to update role if needed.

### Issue: Cannot Delete Own Account
**Solution**: This is by design. Have another admin delete the account.

### Issue: Activity Logs Not Visible
**Solution**: Check role permissions. Regular users can only see own logs.

## API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Support

For issues or questions:
1. Check this documentation
2. Review test files for examples
3. Check API documentation at `/docs`
4. Review activity logs for debugging
5. Contact system administrator

---

**Version**: 1.0.0  
**Last Updated**: 2025-11-27  
**Status**: ✅ Production Ready
