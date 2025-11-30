# User Authentication API

This document describes the user authentication functionality implemented in the Multi-AI Orchestrium API.

## Features

- User registration with username, email, and password
- User login with JWT token authentication
- Protected routes with both JWT and API key authentication
- Secure password hashing with salting
- Token-based authentication with expiration

## Endpoints

### POST `/register`
Register a new user account.

**Request Body:**
```json
{
  "username": "string",
  "email": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "access_token": "jwt_token_string",
  "token_type": "bearer"
}
```

### POST `/login`
Authenticate a user and get access token.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "access_token": "jwt_token_string",
  "token_type": "bearer"
}
```

### GET `/users/me`
Get current authenticated user information (requires JWT token).

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:**
```json
{
  "username": "string",
  "email": "string",
  "disabled": false
}
```

### GET `/dashboard`
Example protected route that requires JWT token.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:**
```json
{
  "message": "Welcome to your dashboard!",
  "user": "username",
  "email": "email"
}
```

### GET `/protected`
Example protected route that requires API key.

**Headers:**
```
Authorization: Bearer {api_key}
```

**Response:**
```json
{
  "message": "You are authenticated with API key!",
  "api_key_used": "api_key_value"
}
```

### GET `/protected-jwt`
Example protected route that requires JWT token.

**Headers:**
```
Authorization: Bearer {access_token}
```

**Response:**
```json
{
  "message": "You are authenticated with JWT token!",
  "user": "username"
}
```

### POST `/change-password`
Change the current user's password (requires JWT token authentication).

**Headers:**
```
Authorization: Bearer {access_token}
```

**Request Body:**
```json
{
  "current_password": "string",
  "new_password": "string"
}
```

**Response:**
```json
{
  "message": "Password changed successfully"
}
```

### POST `/request-password-reset`
Request a password reset token to be sent to the user's email.

**Request Body:**
```json
{
  "email": "string"
}
```

**Response:**
```json
{
  "message": "Password reset token generated. In a real application, this would be sent to your email.",
  "token_preview": "token_prefix..."
}
```

### POST `/reset-password`
Reset password using the provided token.

**Request Body:**
```json
{
  "token": "string",
  "new_password": "string"
}
```

**Response:**
```json
{
  "message": "Password reset successfully"
}
```

## Security Features

1. **Password Security**: Passwords are hashed using PBKDF2 with SHA-256 and random salt
2. **Password Strength Validation**: Enforces password complexity requirements (8+ chars, uppercase, lowercase, number, special char)
3. **JWT Tokens**: JSON Web Tokens with configurable expiration time
4. **Rate Limiting**: Login attempts are limited to 5 attempts per 15 minutes to prevent brute force attacks
5. **Separate Authentication Methods**: Supports both user authentication (JWT) and API key authentication
6. **Secure Token Storage**: Tokens are signed with a secret key
7. **Password Reset**: Secure password reset functionality with time-limited tokens
8. **Activity Logging**: All authentication events are logged for audit purposes

## Configuration

The following environment variables can be set:
- `JWT_SECRET_KEY`: Secret key for signing JWT tokens (default: "dev-jwt-secret-key-change-in-production")
- `ORCHESTRIUM_API_KEY`: API key for API authentication (default: "dev-secret-key")

## Implementation Details

- **Database**: Uses in-memory storage for prototyping (would use database in production)
- **Token Expiration**: JWT tokens expire after 30 minutes
- **Password Hashing**: PBKDF2 with 100,000 iterations for secure password storage
- **Authentication**: OAuth2 with Password Flow for JWT tokens

## Testing

Run the test script to verify all authentication functionality:
```bash
python test_auth_api.py
```