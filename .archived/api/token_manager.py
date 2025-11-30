"""
Token management system with refresh token support

Provides:
- Refresh token generation and validation
- Token blacklisting (revocation)
- Automatic token refresh
- Secure token storage
"""

from datetime import datetime, timedelta
from typing import Optional
import secrets
import jwt
from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session

from src.api.database import (
    RefreshTokenModel,
    TokenBlacklistModel,
    get_db
)
from src.api.auth import (
    SECRET_KEY,
    ALGORITHM,
    oauth2_scheme
)

# Token expiration times
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7


def create_refresh_token(username: str, db: Session) -> str:
    """
    Create a new refresh token for a user.
    
    Args:
        username: Username to create token for
        db: Database session
    
    Returns:
        Refresh token string
    """
    # Generate secure random token
    token = secrets.token_urlsafe(64)
    
    # Calculate expiration
    expires_at = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    # Store in database
    db_token = RefreshTokenModel(
        token=token,
        username=username,
        created_at=datetime.utcnow(),
        expires_at=expires_at,
        revoked=False
    )
    db.add(db_token)
    db.commit()
    
    return token


def validate_refresh_token(token: str, db: Session) -> Optional[str]:
    """
    Validate a refresh token and return the username if valid.
    
    Args:
        token: Refresh token to validate
        db: Database session
    
    Returns:
        Username if token is valid, None otherwise
    """
    db_token = db.query(RefreshTokenModel).filter(
        RefreshTokenModel.token == token,
        RefreshTokenModel.revoked == False
    ).first()
    
    if not db_token:
        return None
    
    # Check if expired
    if db_token.expires_at < datetime.utcnow():
        # Revoke expired token
        db_token.revoked = True
        db.commit()
        return None
    
    return db_token.username


def revoke_refresh_token(token: str, db: Session) -> bool:
    """
    Revoke a refresh token.
    
    Args:
        token: Refresh token to revoke
        db: Database session
    
    Returns:
        True if token was revoked, False if token not found
    """
    db_token = db.query(RefreshTokenModel).filter(
        RefreshTokenModel.token == token
    ).first()
    
    if not db_token:
        return False
    
    db_token.revoked = True
    db.commit()
    return True


def revoke_all_user_tokens(username: str, db: Session) -> int:
    """
    Revoke all refresh tokens for a user.
    
    Useful for:
    - User logout from all devices
    - Security incident response
    - Password change
    
    Args:
        username: Username to revoke tokens for
        db: Database session
    
    Returns:
        Number of tokens revoked
    """
    count = db.query(RefreshTokenModel).filter(
        RefreshTokenModel.username == username,
        RefreshTokenModel.revoked == False
    ).update({"revoked": True})
    
    db.commit()
    return count


def blacklist_access_token(token: str, username: str, db: Session):
    """
    Add an access token to the blacklist (revoke it).
    
    Args:
        token: JWT access token to blacklist
        username: Username associated with the token
        db: Database session
    """
    try:
        # Decode token to get expiration
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        exp_timestamp = payload.get("exp")
        expires_at = datetime.utcfromtimestamp(exp_timestamp)
        
        # Add to blacklist
        db_blacklist = TokenBlacklistModel(
            token=token,
            revoked_at=datetime.utcnow(),
            expires_at=expires_at,
            username=username
        )
        db.add(db_blacklist)
        db.commit()
    except jwt.PyJWTError:
        # If token is invalid, we don't need to blacklist it
        pass


def is_token_blacklisted(token: str, db: Session) -> bool:
    """
    Check if an access token is blacklisted.
    
    Args:
        token: JWT access token to check
        db: Database session
    
    Returns:
        True if token is blacklisted, False otherwise
    """
    db_blacklist = db.query(TokenBlacklistModel).filter(
        TokenBlacklistModel.token == token
    ).first()
    
    return db_blacklist is not None


async def get_current_user_with_token_check(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Get current user and check if token is blacklisted.
    
    This is an enhanced version of get_current_user that also
    checks if the token has been revoked.
    
    Usage:
        @app.get("/protected")
        async def protected(user = Depends(get_current_user_with_token_check)):
            ...
    """
    from src.api.auth import get_current_user
    
    # Check if token is blacklisted
    if is_token_blacklisted(token, db):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Get user from token
    user = await get_current_user(token)
    return user


def cleanup_expired_refresh_tokens(db: Session) -> int:
    """
    Clean up expired refresh tokens from the database.
    
    This should be run periodically (e.g., daily cron job).
    
    Args:
        db: Database session
    
    Returns:
        Number of tokens cleaned up
    """
    now = datetime.utcnow()
    
    # Delete expired refresh tokens
    count = db.query(RefreshTokenModel).filter(
        RefreshTokenModel.expires_at < now
    ).delete()
    
    db.commit()
    return count


def cleanup_expired_blacklist(db: Session) -> int:
    """
    Clean up expired tokens from the blacklist.
    
    This should be run periodically (e.g., daily cron job).
    
    Args:
        db: Database session
    
    Returns:
        Number of blacklist entries cleaned up
    """
    now = datetime.utcnow()
    
    # Delete expired blacklist entries
    count = db.query(TokenBlacklistModel).filter(
        TokenBlacklistModel.expires_at < now
    ).delete()
    
    db.commit()
    return count
