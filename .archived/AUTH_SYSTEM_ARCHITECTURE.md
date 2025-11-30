# Authentication System Architecture

## Overview

The Multi-AI Orchestrium authentication system implements a comprehensive security framework with support for both user authentication (JWT tokens) and API key authentication. The system follows security best practices and provides role-based access control.

## Architecture Components

### 1. Core Authentication Module (`src/api/auth.py`)

The `auth.py` module contains the core authentication logic:

#### Key Functions:
- `hash_password()` - Securely hashes passwords using PBKDF2 with SHA-256 and random salt
- `verify_password()` - Verifies passwords against their hash
- `create_access_token()` - Creates JWT tokens with expiration
- `get_user()` - Retrieves user from database
- `authenticate_user()` - Authenticates user credentials
- `get_current_user()` - Extracts user from JWT token
- `verify_api_key()` - Verifies API keys

#### User Management:
- `User` - Base Pydantic model for user data
- `UserInDB` - Extended model with hashed password
- `UserResponse` - Model for API responses (without sensitive data)
- `UserCreate` - Model for user registration
- `UserLogin` - Model for login requests
- `UserUpdate` - Model for updating user data

#### Role System:
- `UserRole` enum defines: ADMIN, MANAGER, USER, VIEWER
- Role hierarchy: ADMIN > MANAGER > USER > VIEWER
- `check_permission()` function evaluates role-based access
- `require_role()` dependency enforces role requirements

#### Security Features:
- PBKDF2 with SHA-256 and 100,000 iterations for password hashing
- JWT tokens with configurable expiration (30 minutes default)
- In-memory user storage (production would use database)
- Activity logging for audit trails

### 2. Main API Integration (`src/api/main.py`)

The authentication system is integrated into the main API with the following endpoints:

#### Registration & Authentication:
- `POST /register` - Register new users with credentials
- `POST /login` - Authenticate users and return JWT token
- `GET /users/me` - Retrieve current user information

#### Protected Endpoints:
- `GET /dashboard` - JWT token protected route
- `GET /protected` - API key protected route
- `GET /protected-jwt` - JWT token protected route
- `GET /users` - List users (authenticated access)
- `GET /users/{username}` - Get specific user
- `PUT /users/{username}` - Update user information
- `DELETE /users/{username}` - Delete user

#### Activity Logging:
- `GET /activity-logs` - View all activity logs (Manager+ role)
- `GET /activity-logs/me` - View current user's logs
- `GET /activity-logs/stats` - Get activity statistics

### 3. Error Handling System (`src/api/errors.py`)

Comprehensive error handling with structured responses:

#### Authentication Error Codes:
- `AUTH_1001` - Invalid credentials
- `AUTH_1002` - Token expired
- `AUTH_1003` - Invalid token
- `AUTH_1004` - Invalid API key

#### Permission Error Codes:
- `PERM_2001` - Insufficient permissions
- `PERM_2002` - Role change denied
- `PERM_2003` - Self delete denied

#### User Error Codes:
- `USER_3001` - User not found
- `USER_3002` - User already exists
- `USER_3003` - User disabled

## Security Features

### Password Security
- PBKDF2 with SHA-256 hashing algorithm
- Random salt generation (16 bytes hex)
- 100,000 iterations for strong security
- Secure password verification without timing attacks

### Token Security
- JWT tokens with HS256 algorithm
- 30-minute expiration by default
- Tamper-proof signing with secret key
- Proper token validation and error handling

### API Key Security
- Bearer token format for API key transmission
- Environment-configurable API key
- Separate verification function from user authentication

### Role-Based Access Control
- Four-tier role hierarchy (ADMIN > MANAGER > USER > VIEWER)
- Role-based endpoint protection
- Fine-grained permission control
- Self-service capabilities with limits

## Configuration

### Environment Variables
- `JWT_SECRET_KEY` - Secret key for signing JWT tokens (default: "dev-jwt-secret-key-change-in-production")
- `ORCHESTRIUM_API_KEY` - API key for API authentication (default: "dev-secret-key")

## Data Storage

### In-Memory Storage
For prototyping purposes, the system uses:
- `users_db` dictionary for user information
- `activity_log_db` list for activity logs

In production, this would be replaced with a persistent database.

## Activity Logging

The system maintains detailed audit trails:
- User registration and login events
- User updates and deletions
- Access to protected resources
- IP address tracking for security analysis

## Integration Points

### FastAPI Security Dependencies
- `oauth2_scheme` for JWT token authentication
- `api_key_scheme` for API key authentication
- `Depends(get_current_user)` for user-authenticated endpoints
- `Depends(verify_api_key)` for API key-authenticated endpoints
- `Depends(require_role(role))` for role-restricted endpoints

### Error Handling
- Global exception handler for APIError
- Structured error responses with error codes
- Japanese/English message compatibility for testing
- Help URLs for error documentation

## Testing

### Test Coverage
- User registration and login flows
- JWT token creation and validation
- API key authentication
- Role-based access control
- Error scenarios and edge cases
- Protected endpoint access

## Future Considerations

### Production Enhancements
- Database integration instead of in-memory storage
- Password strength validation
- Account lockout mechanisms
- Refresh token support
- Multi-factor authentication
- Rate limiting for authentication endpoints
- Session management