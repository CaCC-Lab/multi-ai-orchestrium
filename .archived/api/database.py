"""
Database configuration and models for user management system

This module provides SQLAlchemy models and database connection management
for enterprise-grade data persistence.

Supports both PostgreSQL (production) and SQLite (development/testing).
"""

from sqlalchemy import create_engine, Column, String, Boolean, DateTime, Integer, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import os
from typing import Optional, Generator

# Database URL from environment or default to SQLite
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./orchestrium.db"  # Default to SQLite for development
)

# For SQLite, we need to enable check_same_thread=False
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,  # Enable connection health checks
    echo=False  # Set to True for SQL query logging
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


# Models
class UserModel(Base):
    """User database model"""
    __tablename__ = "users"

    username = Column(String(255), primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(512), nullable=False)
    disabled = Column(Boolean, default=False)
    role = Column(String(50), default="user", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_login = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}', role='{self.role}')>"


class ActivityLogModel(Base):
    """Activity log database model"""
    __tablename__ = "activity_logs"

    id = Column(String(255), primary_key=True)
    username = Column(String(255), index=True, nullable=False)
    action = Column(String(255), index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    details = Column(JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)  # IPv6 max length is 45

    def __repr__(self):
        return f"<ActivityLog(id='{self.id}', username='{self.username}', action='{self.action}')>"


class TokenBlacklistModel(Base):
    """Token blacklist for revoked tokens"""
    __tablename__ = "token_blacklist"

    id = Column(Integer, primary_key=True, autoincrement=True)
    token = Column(Text, unique=True, nullable=False, index=True)
    revoked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    username = Column(String(255), nullable=False)

    def __repr__(self):
        return f"<TokenBlacklist(username='{self.username}', revoked_at='{self.revoked_at}')>"


class RefreshTokenModel(Base):
    """Refresh token model for token refresh mechanism"""
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    token = Column(String(512), unique=True, nullable=False, index=True)
    username = Column(String(255), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    revoked = Column(Boolean, default=False)

    def __repr__(self):
        return f"<RefreshToken(username='{self.username}', created_at='{self.created_at}')>"


# Database initialization
def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI.
    
    Usage:
        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Database utility functions
def migrate_from_memory(users_db: dict, activity_log_db: list):
    """
    Migrate data from in-memory storage to database.
    
    This function is useful for transitioning from the prototype
    in-memory storage to persistent database storage.
    
    Args:
        users_db: Dictionary of users from in-memory storage
        activity_log_db: List of activity logs from in-memory storage
    """
    db = SessionLocal()
    try:
        # Migrate users
        for username, user_data in users_db.items():
            existing_user = db.query(UserModel).filter(UserModel.username == username).first()
            if not existing_user:
                db_user = UserModel(
                    username=user_data["username"],
                    email=user_data["email"],
                    hashed_password=user_data["hashed_password"],
                    disabled=user_data.get("disabled", False),
                    role=user_data.get("role", "user"),
                    created_at=user_data.get("created_at", datetime.utcnow()),
                    last_login=user_data.get("last_login")
                )
                db.add(db_user)
        
        # Migrate activity logs
        for log_data in activity_log_db:
            existing_log = db.query(ActivityLogModel).filter(ActivityLogModel.id == log_data["id"]).first()
            if not existing_log:
                db_log = ActivityLogModel(
                    id=log_data["id"],
                    username=log_data["username"],
                    action=log_data["action"],
                    timestamp=log_data["timestamp"],
                    details=log_data.get("details"),
                    ip_address=log_data.get("ip_address")
                )
                db.add(db_log)
        
        db.commit()
        print(f"Migration completed: {len(users_db)} users, {len(activity_log_db)} activity logs")
    except Exception as e:
        db.rollback()
        print(f"Migration failed: {e}")
        raise
    finally:
        db.close()


def cleanup_expired_tokens():
    """
    Clean up expired tokens from the database.
    
    This should be run periodically (e.g., daily cron job).
    """
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        
        # Delete expired blacklisted tokens
        expired_blacklist = db.query(TokenBlacklistModel).filter(
            TokenBlacklistModel.expires_at < now
        ).delete()
        
        # Delete expired refresh tokens
        expired_refresh = db.query(RefreshTokenModel).filter(
            RefreshTokenModel.expires_at < now
        ).delete()
        
        db.commit()
        print(f"Cleanup completed: {expired_blacklist} blacklisted tokens, {expired_refresh} refresh tokens removed")
        return expired_blacklist + expired_refresh
    except Exception as e:
        db.rollback()
        print(f"Cleanup failed: {e}")
        raise
    finally:
        db.close()


# Health check function
def check_database_health() -> dict:
    """
    Check database connection health.
    
    Returns:
        dict: Health status with connection details
    """
    try:
        db = SessionLocal()
        # Try a simple query
        db.execute("SELECT 1")
        db.close()
        return {
            "status": "healthy",
            "database": "connected",
            "type": "postgresql" if "postgresql" in DATABASE_URL else "sqlite"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }
