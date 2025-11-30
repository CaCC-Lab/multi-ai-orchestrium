from fastapi import HTTPException, Security, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
import os
import jwt
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from enum import Enum
import hashlib
import secrets
from sqlalchemy.orm import Session
from src.api.errors import (
    InvalidCredentialsError,
    TokenExpiredError,
    InvalidTokenError,
    InvalidAPIKeyError,
    InsufficientPermissionsError,
    RoleChangeDeniedError,
    UserNotFoundError,
    UserDisabledError,
    ErrorCode
)
from src.api.database import UserModel, ActivityLogModel, get_db

# Secret key for JWT tokens - in production should come from environment
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# In-memory user storage for prototyping (deprecated, transitioning to database)
users_db = {}

# In-memory activity log storage (deprecated, transitioning to database)
activity_log_db = []

# Security schemes
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
api_key_scheme = HTTPBearer()

# User role enumeration
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    VIEWER = "viewer"
    MANAGER = "manager"

# Pydantic models for user authentication
class User(BaseModel):
    username: str
    email: str
    disabled: Optional[bool] = False
    role: UserRole = Field(default=UserRole.USER)
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

class UserInDB(User):
    hashed_password: str

class UserResponse(BaseModel):
    username: str
    email: str
    disabled: Optional[bool] = False
    role: UserRole = Field(default=UserRole.USER)
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

class UserUpdate(BaseModel):
    email: Optional[str] = None
    disabled: Optional[bool] = None
    role: Optional[UserRole] = None

class ActivityLog(BaseModel):
    id: str
    username: str
    action: str
    timestamp: datetime
    details: Optional[Dict] = None
    ip_address: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: Optional[UserRole] = Field(default=UserRole.USER)

class UserLogin(BaseModel):
    username: str
    password: str

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

class PasswordResetRequest(BaseModel):
    email: str

class PasswordReset(BaseModel):
    token: str
    new_password: str

def hash_password(password: str) -> str:
    """Hash a password with a random salt"""
    salt = secrets.token_hex(16)
    pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return salt + pwdhash.hex()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    salt = hashed_password[:32]  # First 32 chars is the salt
    stored_hash = hashed_password[32:]
    pwdhash = hashlib.pbkdf2_hmac('sha256', plain_password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return pwdhash.hex() == stored_hash

def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password strength based on security requirements.
    Returns (is_valid, error_message)
    """
    # Check minimum length
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"

    # Check for uppercase letter
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter"

    # Check for lowercase letter
    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter"

    # Check for digit
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number"

    # Check for special character
    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        return False, "Password must contain at least one special character"

    return True, ""

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a new access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_user(username: str, db: Optional[Session] = None) -> Optional[UserInDB]:
    """Get a user from the database (or in-memory fallback)"""
    # Try database if provided
    if db:
        user_model = db.query(UserModel).filter(UserModel.username == username).first()
        if user_model:
            return UserInDB(
                username=user_model.username,
                email=user_model.email,
                hashed_password=user_model.hashed_password,
                disabled=user_model.disabled,
                role=UserRole(user_model.role),
                created_at=user_model.created_at,
                last_login=user_model.last_login
            )
        return None

    # Fallback to in-memory
    if username in users_db:
        user_data = users_db[username]
        return UserInDB(**user_data)
    return None

def authenticate_user(username: str, password: str, db: Optional[Session] = None) -> Optional[User]:
    """Authenticate a user by username and password"""
    user = get_user(username, db)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

async def get_current_user(token: str = Security(oauth2_scheme), db: Session = Depends(get_db)) -> UserResponse:
    """Get the current authenticated user from the token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise InvalidTokenError(details={"reason": "username not found in token"})
        token_data = TokenData(username=username)
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError()
    except jwt.PyJWTError as e:
        raise InvalidTokenError(details={"reason": str(e)})
    
    user = get_user(username=token_data.username, db=db)
    if user is None:
        raise UserNotFoundError(username=token_data.username)
    
    if user.disabled:
        raise UserDisabledError(username=user.username)
    
    # Update last login time
    if db:
        user_model = db.query(UserModel).filter(UserModel.username == username).first()
        if user_model:
            user_model.last_login = datetime.utcnow()
            db.commit()
    elif username in users_db:
        users_db[username]['last_login'] = datetime.utcnow()
    
    # Return only safe fields without hashed password
    return UserResponse(
        username=user.username,
        email=user.email,
        disabled=user.disabled,
        role=user.role,
        created_at=user.created_at,
        last_login=user.last_login
    )

def verify_api_key(credentials: HTTPAuthorizationCredentials = Security(api_key_scheme)):
    """
    Verify the Bearer token (API Key) provided in the Authorization header.
    """
    # In a real application, this would likely come from a database
    # For now, we'll use an environment variable or a default for prototyping
    API_KEY = os.getenv("ORCHESTRIUM_API_KEY", "dev-secret-key")
    token = credentials.credentials

    if token != API_KEY:
        raise InvalidAPIKeyError(details={"provided_key_prefix": token[:8] + "..."})
    return token

def log_activity(username: str, action: str, details: Optional[Dict] = None, ip_address: Optional[str] = None, db: Optional[Session] = None):
    """
    Log user activity for audit trail
    """
    timestamp = datetime.utcnow()
    id = secrets.token_hex(16)
    
    if db:
        activity = ActivityLogModel(
            id=id,
            username=username,
            action=action,
            timestamp=timestamp,
            details=details,
            ip_address=ip_address
        )
        db.add(activity)
        db.commit()
        # Convert to Pydantic model for return
        return ActivityLog(
            id=id,
            username=username,
            action=action,
            timestamp=timestamp,
            details=details,
            ip_address=ip_address
        )
    
    # Fallback to in-memory
    activity = ActivityLog(
        id=id,
        username=username,
        action=action,
        timestamp=timestamp,
        details=details,
        ip_address=ip_address
    )
    activity_log_db.append(activity.dict())
    return activity

def change_password(username: str, current_password: str, new_password: str, db: Optional[Session] = None) -> bool:
    """
    Change a user's password after verifying the current password
    """
    user = get_user(username, db)
    if not user:
        return False

    # Verify the current password
    if not verify_password(current_password, user.hashed_password):
        return False

    # Hash and update the new password
    new_hashed_password = hash_password(new_password)

    # Update in the database
    if db:
        user_model = db.query(UserModel).filter(UserModel.username == username).first()
        if user_model:
            user_model.hashed_password = new_hashed_password
            db.commit()
            # Log the password change
            log_activity(
                username=username,
                action="password_changed",
                details={"reason": "user_initiated_change"},
                db=db
            )
            return True

    # Fallback to in-memory
    elif username in users_db:
        users_db[username]['hashed_password'] = new_hashed_password
        # Log the password change
        log_activity(
            username=username,
            action="password_changed",
            details={"reason": "user_initiated_change"},
        )
        return True

    return False

def check_permission(current_user: UserResponse, required_role: UserRole) -> bool:
    """
    Check if the current user has the required role or higher
    Role hierarchy: ADMIN > MANAGER > USER > VIEWER
    """
    role_hierarchy = {
        UserRole.ADMIN: 4,
        UserRole.MANAGER: 3,
        UserRole.USER: 2,
        UserRole.VIEWER: 1
    }
    
    current_level = role_hierarchy.get(current_user.role, 0)
    required_level = role_hierarchy.get(required_role, 0)
    
    return current_level >= required_level

def require_role(required_role: UserRole):
    """
    Dependency to require a specific role
    """
    async def role_checker(current_user: UserResponse = Depends(get_current_user)):
        if not check_permission(current_user, required_role):
            raise InsufficientPermissionsError(
                required_role=required_role.value,
                details={"current_role": current_user.role.value}
            )
        return current_user
    return role_checker

def generate_password_reset_token(email: str) -> str:
    """Generate a password reset token (JWT)"""
    expire = datetime.utcnow() + timedelta(hours=1)
    to_encode = {"sub": email, "type": "reset", "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_and_reset_password(token: str, new_password: str, db: Optional[Session] = None) -> bool:
    """Verify token and reset password"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        token_type = payload.get("type")
        
        if not email or token_type != "reset":
            return False
        
        new_hashed = hash_password(new_password)
        
        # Try database
        if db:
            user = db.query(UserModel).filter(UserModel.email == email).first()
            if user:
                user.hashed_password = new_hashed
                db.commit()
                return True
        
        # Fallback to in-memory (need to search by email)
        for username, data in users_db.items():
            if data.get("email") == email:
                users_db[username]['hashed_password'] = new_hashed
                return True
                
        return False
    except Exception:
        return False

# Rate limiting data structures
login_attempts = {}  # {ip_address: [timestamp1, timestamp2, ...]}
MAX_LOGIN_ATTEMPTS = 5  # Max attempts per 15 minutes
LOGIN_ATTEMPT_WINDOW = 15 * 60  # 15 minutes in seconds

def record_failed_login_attempt(ip_address: str):
    """
    Record a failed login attempt for rate limiting purposes
    """
    current_time = datetime.utcnow().timestamp()

    if ip_address not in login_attempts:
        login_attempts[ip_address] = []

    # Remove attempts older than the window
    login_attempts[ip_address] = [
        timestamp for timestamp in login_attempts[ip_address]
        if current_time - timestamp < LOGIN_ATTEMPT_WINDOW
    ]

    # Add the current attempt
    login_attempts[ip_address].append(current_time)

    log_activity(
        username="unknown",  # We don't know the user yet
        action="failed_login_attempt",
        details={"ip_address": ip_address},
        ip_address=ip_address
    )

def is_login_limited(ip_address: str) -> bool:
    """
    Check if the IP address has exceeded the maximum login attempts
    """
    if ip_address not in login_attempts:
        return False

    current_time = datetime.utcnow().timestamp()

    # Clean up old attempts
    login_attempts[ip_address] = [
        timestamp for timestamp in login_attempts[ip_address]
        if current_time - timestamp < LOGIN_ATTEMPT_WINDOW
    ]

    # Check if we're over the limit
    return len(login_attempts[ip_address]) > MAX_LOGIN_ATTEMPTS
