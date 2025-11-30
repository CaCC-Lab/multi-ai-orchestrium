
import requests
import os
import sys

# Check if server is running, if not we might need to start it or import code directly
# For this verification, importing code is safer as we don't control the running server process easily

from src.api.database import init_db, get_db, SessionLocal, UserModel
from src.api.auth import hash_password, UserRole
from datetime import datetime

def test_db_persistence():
    print("Initializing DB...")
    init_db()
    
    db = SessionLocal()
    try:
        # Clean up test user if exists
        existing = db.query(UserModel).filter(UserModel.username == "test_db_user").first()
        if existing:
            db.delete(existing)
            db.commit()
            print("Cleaned up existing test user.")
            
        # Create user
        print("Creating user...")
        user = UserModel(
            username="test_db_user",
            email="test@example.com",
            hashed_password=hash_password("Password123!"),
            role=UserRole.USER.value,
            created_at=datetime.utcnow(),
            disabled=False
        )
        db.add(user)
        db.commit()
        print("User created.")
        
        # Verify retrieval
        print("Verifying retrieval...")
        retrieved = db.query(UserModel).filter(UserModel.username == "test_db_user").first()
        if retrieved:
            print(f"Success! Found user: {retrieved.username}")
        else:
            print("FAILED: User not found in DB.")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_db_persistence()
