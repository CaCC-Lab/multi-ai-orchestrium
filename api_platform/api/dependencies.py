import os
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from . import database, models, schemas, security, exceptions
from datetime import datetime

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
api_key_scheme = HTTPBearer()

def get_db():
    try:
        db = next(database.get_db())
        yield db
    finally:
        db.close()

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        email: str = payload.get("sub")
        token_type: str = payload.get("type")

        if email is None or token_type != "access":
            raise credentials_exception
        token_data = schemas.TokenData(email=email)
    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(models.User.email == token_data.email).first()
    if user is None:
        raise credentials_exception

    # Update last login time
    user.last_login = datetime.utcnow()
    db.commit()

    return user

async def get_current_active_user(current_user: models.User = Depends(get_current_user)):
    if not current_user.is_active:
        raise exceptions.UserInactiveException()
    return current_user

def require_role(required_role: models.UserRole):
    """
    Dependency to require a specific role
    Role hierarchy: ADMIN > MANAGER > USER > VIEWER
    """
    def role_checker(current_user: models.User = Depends(get_current_active_user)):
        role_hierarchy = {
            models.UserRole.ADMIN: 4,
            models.UserRole.MANAGER: 3,
            models.UserRole.USER: 2,
            models.UserRole.VIEWER: 1
        }

        current_level = role_hierarchy.get(current_user.role, 0)
        required_level = role_hierarchy.get(required_role, 0)

        if current_level < required_level:
            raise exceptions.InsufficientPermissionsException()
        return current_user
    return role_checker

def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(api_key_scheme)):
    """
    Verify the Bearer token (API Key) provided in the Authorization header.
    """
    # Load API key from environment variable
    API_KEY = os.getenv("AUTH_API_KEY")
    if not API_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API key not configured in environment"
        )

    token = credentials.credentials

    if token != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key"
        )
    return token
