#!/usr/bin/env python3
"""
Comprehensive test suite for user authentication and management system
"""

import pytest
import sys
import os
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from fastapi.security import HTTPAuthorizationCredentials
from datetime import datetime, timedelta
import secrets
import hashlib

# Add src directory to path to import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.api.main import app
from src.api.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_user,
    authenticate_user,
    get_current_user,
    verify_api_key,
    users_db,
    UserInDB,
    User,
    UserCreate,
    UserLogin,
    TokenData
)
import jwt

# Initialize test client
client = TestClient(app)

def setup_function():
    """Reset users_db before each test"""
    users_db.clear()

def teardown_function():
    """Clean up after each test"""
    users_db.clear()

class TestPasswordHashing:
    """Test password hashing functions"""
    
    def test_hash_password_creates_valid_hash(self):
        """Test that hashing creates a valid hash"""
        password = "testpassword123"
        hashed = hash_password(password)
        
        # Check that the hash is longer than the original password
        assert len(hashed) > len(password)
        # Check that the result contains both salt and hash
        assert len(hashed) == 32 + 64  # 32 chars for salt (16 bytes hex), 64 chars for sha256 hash (32 bytes hex)
    
    def test_verify_password_with_correct_password(self):
        """Test that correct passwords verify successfully"""
        password = "testpassword123"
        hashed = hash_password(password)
        
        result = verify_password(password, hashed)
        assert result is True
    
    def test_verify_password_with_incorrect_password(self):
        """Test that incorrect passwords fail verification"""
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = hash_password(password)
        
        result = verify_password(wrong_password, hashed)
        assert result is False
    
    def test_hash_different_for_same_password(self):
        """Test that hashing the same password twice produces different hashes (due to random salt)"""
        password = "testpassword123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        assert hash1 != hash2


class TestJWTTokenCreation:
    """Test JWT token creation functions"""
    
    @patch('src.api.auth.SECRET_KEY', 'test-secret-key')
    @patch('src.api.auth.ALGORITHM', 'HS256')
    def test_create_access_token(self):
        """Test creating access tokens with expiration"""
        data = {"sub": "testuser"}
        expires_delta = timedelta(minutes=30)
        
        token = create_access_token(data=data, expires_delta=expires_delta)
        
        # Decode and verify the token
        decoded = jwt.decode(token, 'test-secret-key', algorithms=['HS256'])
        assert decoded['sub'] == 'testuser'
        
        # Check that expiration is within expected range
        exp = datetime.utcfromtimestamp(decoded['exp'])
        expected_exp = datetime.utcnow() + timedelta(minutes=30)
        
        # Allow a few seconds tolerance
        assert abs((exp - expected_exp).total_seconds()) < 5
    
    @patch('src.api.auth.SECRET_KEY', 'test-secret-key')
    @patch('src.api.auth.ALGORITHM', 'HS256')
    def test_create_access_token_default_expiration(self):
        """Test creating access tokens with default expiration"""
        data = {"sub": "testuser"}
        
        token = create_access_token(data=data)
        
        # Decode and verify the token
        decoded = jwt.decode(token, 'test-secret-key', algorithms=['HS256'])
        assert decoded['sub'] == 'testuser'


class TestUserDatabase:
    """Test user database operations"""
    
    def test_get_user_when_user_exists(self):
        """Test retrieving an existing user"""
        # Add a user to the database
        test_user = UserInDB(
            username="testuser",
            email="test@example.com",
            hashed_password="testhash",
            disabled=False
        )
        users_db["testuser"] = test_user.dict()
        
        result = get_user("testuser")
        assert result is not None
        assert result.username == "testuser"
        assert result.email == "test@example.com"
    
    def test_get_user_when_user_does_not_exist(self):
        """Test retrieving a non-existing user returns None"""
        result = get_user("nonexistentuser")
        assert result is None


class TestUserAuthentication:
    """Test user authentication functions"""
    
    def test_authenticate_user_with_valid_credentials(self):
        """Test authenticating a user with valid credentials"""
        password = "testpassword123"
        hashed_password = hash_password(password)

        # Add user to the database
        test_user = UserInDB(
            username="authuser",
            email="auth@example.com",
            hashed_password=hashed_password,
            disabled=False
        )
        users_db["authuser"] = test_user.dict()

        result = authenticate_user("authuser", password)
        assert result is not None
        assert result.username == "authuser"
    
    def test_authenticate_user_with_invalid_password(self):
        """Test authenticating with invalid password"""
        password = "testpassword123"
        hashed_password = hash_password(password)

        # Add user to the database
        test_user = UserInDB(
            username="authwrongpass",
            email="authwrong@example.com",
            hashed_password=hashed_password,
            disabled=False
        )
        users_db["authwrongpass"] = test_user.dict()

        result = authenticate_user("authwrongpass", "wrongpassword")
        assert result is None
    
    def test_authenticate_user_with_invalid_username(self):
        """Test authenticating with invalid username"""
        result = authenticate_user("nonexistentuser", "any_password")
        assert result is None


class TestAPIKeyVerification:
    """Test API key verification functions"""
    
    @patch('src.api.auth.os.getenv', return_value='test-api-key')
    def test_verify_api_key_with_valid_key(self, mock_getenv):
        """Test API key verification with valid key"""
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="test-api-key")
        
        result = verify_api_key(credentials)
        assert result == "test-api-key"
    
    @patch('src.api.auth.os.getenv', return_value='test-api-key')
    def test_verify_api_key_with_invalid_key(self, mock_getenv):
        """Test API key verification with invalid key raises exception"""
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="invalid-key")
        
        with pytest.raises(Exception):  # Should raise HTTPException
            verify_api_key(credentials)


class TestAPIRoutes:
    """Test API routes"""
    
    def test_root_endpoint(self):
        """Test the root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Multi-AI Orchestrium API is running"
        assert data["status"] == "active"
    
    def test_health_check_endpoint(self):
        """Test the health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_user_registration_success(self):
        """Test successful user registration"""
        user_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "securepassword123"
        }
        
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_user_registration_duplicate_username(self):
        """Test user registration with duplicate username"""
        # Register a user first
        user_data = {
            "username": "existinguser",
            "email": "existing@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        
        # Try to register with the same username
        duplicate_data = {
            "username": "existinguser",
            "email": "different@example.com",
            "password": "differentpassword123"
        }
        response = client.post("/register", json=duplicate_data)
        assert response.status_code == 400
        data = response.json()
        assert "Username already registered" in data["detail"]
    
    def test_user_login_success(self):
        """Test successful user login"""
        # Register a user first
        user_data = {
            "username": "loginuser",
            "email": "login@example.com",
            "password": "loginpassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        
        # Login with the user
        login_data = {
            "username": "loginuser",
            "password": "loginpassword123"
        }
        response = client.post("/login", json=login_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_user_login_wrong_password(self):
        """Test user login with wrong password"""
        # Register a user first
        user_data = {
            "username": "loginuser2",
            "email": "login2@example.com",
            "password": "correctpassword"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200

        # Try to login with wrong password
        login_data = {
            "username": "loginuser2",
            "password": "wrongpassword"
        }
        response = client.post("/login", json=login_data)
        assert response.status_code == 401  # API should return 401 for wrong credentials
        data = response.json()
        assert "Incorrect username or password" in data["detail"]
    
    def test_user_login_nonexistent_user(self):
        """Test user login with nonexistent user"""
        login_data = {
            "username": "nonexistentuser",
            "password": "anypassword"
        }
        response = client.post("/login", json=login_data)
        assert response.status_code == 401
        data = response.json()
        assert "Incorrect username or password" in data["detail"]
    
    def test_get_current_user_with_valid_token(self):
        """Test getting current user with valid token"""
        # Register and login a user to get a token
        user_data = {
            "username": "testuser3",
            "email": "test3@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200

        # Login to get a fresh token
        login_data = {
            "username": "testuser3",
            "password": "securepassword123"
        }
        response = client.post("/login", json=login_data)
        assert response.status_code == 200
        token = response.json()["access_token"]

        # Use the token to access /users/me
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 200

        data = response.json()
        assert data["username"] == "testuser3"
        assert data["email"] == "test3@example.com"
    
    def test_get_current_user_with_invalid_token(self):
        """Test getting current user with invalid token"""
        headers = {"Authorization": "Bearer invalidtoken"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 401
    
    def test_protected_route_with_api_key(self):
        """Test accessing protected route with valid API key"""
        headers = {"Authorization": "Bearer dev-secret-key"}
        response = client.get("/protected", headers=headers)
        assert response.status_code == 200
        
        data = response.json()
        assert "You are authenticated with API key!" in data["message"]
    
    def test_dashboard_access_with_valid_token(self):
        """Test accessing dashboard with valid token"""
        # Register and login a user to get a token
        user_data = {
            "username": "dashboarduser4",
            "email": "dashboard4@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]

        # Use the token to access dashboard
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/dashboard", headers=headers)
        assert response.status_code == 200

        data = response.json()
        assert "Welcome to your dashboard!" in data["message"]
        assert data["user"] == "dashboarduser4"
    
    def test_protected_jwt_route_with_valid_token(self):
        """Test accessing JWT protected route with valid token"""
        # Register and login a user to get a token
        user_data = {
            "username": "jwtuser5",
            "email": "jwt5@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]

        # Use the token to access protected-jwt route
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/protected-jwt", headers=headers)
        assert response.status_code == 200

        data = response.json()
        assert "You are authenticated with JWT token!" in data["message"]
        assert data["user"] == "jwtuser5"


# Run all tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])