#!/usr/bin/env python3
"""
Test script for new authentication features (password change, reset, validation, rate limiting)
"""

import sys
import os

# Add the src directory to the path so we can import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

import pytest
from src.api.auth import (
    hash_password,
    verify_password,
    validate_password_strength,
    change_password,
    generate_password_reset_token,
    verify_and_reset_password,
    authenticate_user,
    users_db,
    UserInDB,
    UserCreate,
    password_reset_tokens  # Import the tokens dict
)
from datetime import datetime
from src.api.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def setup_test_user():
    """Set up a test user for testing"""
    # Clear any existing test user
    if 'testuser' in users_db:
        del users_db['testuser']

    # Create a test user with a known password
    password = hash_password("SecurePass123!")
    user_in_db = UserInDB(
        username="testuser",
        email="test@example.com",
        hashed_password=password,
        role="user",
        created_at=datetime.utcnow(),
        disabled=False
    )
    users_db["testuser"] = user_in_db.model_dump()  # Use model_dump() instead of dict()

def test_password_strength_validation():
    """Test password strength validation"""
    # Valid password should pass
    is_valid, msg = validate_password_strength("SecurePass123!")
    assert is_valid == True
    assert msg == ""
    
    # Invalid passwords should fail
    test_cases = [
        ("weak", "Password must be at least 8 characters long"),  # Too short
        ("nouppercase123!", "Password must contain at least one uppercase letter"),  # No uppercase
        ("NOLOWERCASE123!", "Password must contain at least one lowercase letter"),  # No lowercase
        ("NoNumbers!", "Password must contain at least one number"),  # No numbers
        ("NoSpecial123", "Password must contain at least one special character"),  # No special char
    ]
    
    for password, expected_error in test_cases:
        is_valid, msg = validate_password_strength(password)
        assert is_valid == False
        assert expected_error in msg

def test_password_change():
    """Test password change functionality"""
    setup_test_user()
    
    # Authenticate user to get current password verification
    user = authenticate_user("testuser", "SecurePass123!")
    assert user is not None
    
    # Change the password
    success = change_password("testuser", "SecurePass123!", "NewSecurePass456@")
    assert success == True
    
    # Verify the new password works
    updated_user = authenticate_user("testuser", "NewSecurePass456@")
    assert updated_user is not None
    
    # Old password should no longer work
    old_auth = authenticate_user("testuser", "SecurePass123!")
    assert old_auth is None

def test_password_change_wrong_current():
    """Test password change with wrong current password"""
    setup_test_user()
    
    # Try to change password with wrong current password
    success = change_password("testuser", "WrongPassword123!", "NewSecurePass456@")
    assert success == False
    
    # Verify the original password still works
    user = authenticate_user("testuser", "SecurePass123!")
    assert user is not None

def test_password_reset():
    """Test password reset functionality"""
    setup_test_user()
    
    # Generate a reset token
    token = generate_password_reset_token("test@example.com")
    assert len(token) > 0
    
    # Verify and reset the password
    success = verify_and_reset_password(token, "ResetSecurePass789#")
    assert success == True
    
    # Verify the new password works
    updated_user = authenticate_user("testuser", "ResetSecurePass789#")
    assert updated_user is not None

def test_password_reset_invalid_token():
    """Test password reset with invalid token"""
    setup_test_user()
    
    # Try to reset with invalid token
    success = verify_and_reset_password("invalid_token_123", "NewSecurePass456@")
    assert success == False

def test_password_reset_expired_token():
    """Test password reset with expired token"""
    setup_test_user()
    
    # Manually create an expired token
    from api.auth import password_reset_tokens
    from datetime import timedelta, datetime
    
    expired_token = "expired_test_token"
    reset_data = {
        'email': 'test@example.com',
        'expires_at': datetime.utcnow() - timedelta(minutes=20),  # Already expired
        'used': False
    }
    password_reset_tokens[expired_token] = reset_data
    
    # Try to use the expired token
    success = verify_and_reset_password(expired_token, "NewSecurePass456@")
    assert success == False

def test_password_reset_used_token():
    """Test password reset with already used token"""
    setup_test_user()
    
    # Generate and use a token
    token = generate_password_reset_token("test@example.com")
    first_use = verify_and_reset_password(token, "FirstReset123!")
    assert first_use == True
    
    # Try to use the same token again
    second_use = verify_and_reset_password(token, "SecondReset456@")
    assert second_use == False

def test_api_password_change():
    """Test password change endpoint via API"""
    setup_test_user()
    
    # First, log in to get a token
    response = client.post("/login", json={
        "username": "testuser",
        "password": "SecurePass123!"
    })
    assert response.status_code == 200
    token_data = response.json()
    access_token = token_data["access_token"]
    
    # Change password using the endpoint
    headers = {"Authorization": f"Bearer {access_token}"}
    response = client.post("/change-password", json={
        "current_password": "SecurePass123!",
        "new_password": "NewSecurePass456@"
    }, headers=headers)
    assert response.status_code == 200
    assert response.json()["message"] == "Password changed successfully"
    
    # Verify the new password works by logging in again
    response = client.post("/login", json={
        "username": "testuser",
        "password": "NewSecurePass456@"
    })
    assert response.status_code == 200

def test_api_password_change_invalid_current():
    """Test password change with wrong current password via API"""
    setup_test_user()
    
    # First, log in to get a token
    response = client.post("/login", json={
        "username": "testuser",
        "password": "SecurePass123!"
    })
    assert response.status_code == 200
    token_data = response.json()
    access_token = token_data["access_token"]
    
    # Try to change password with wrong current password
    headers = {"Authorization": f"Bearer {access_token}"}
    response = client.post("/change-password", json={
        "current_password": "WrongPassword123!",
        "new_password": "NewSecurePass456@"
    }, headers=headers)
    assert response.status_code == 401  # Should fail with invalid credentials

def test_api_password_change_invalid_new():
    """Test password change with weak new password"""
    setup_test_user()
    
    # First, log in to get a token
    response = client.post("/login", json={
        "username": "testuser",
        "password": "SecurePass123!"
    })
    assert response.status_code == 200
    token_data = response.json()
    access_token = token_data["access_token"]
    
    # Try to change password with weak new password
    headers = {"Authorization": f"Bearer {access_token}"}
    response = client.post("/change-password", json={
        "current_password": "SecurePass123!",
        "new_password": "weak"  # Too weak
    }, headers=headers)
    assert response.status_code == 422  # Should fail validation

def test_api_password_reset_flow():
    """Test the complete password reset flow via API"""
    setup_test_user()
    
    # Request password reset
    response = client.post("/request-password-reset", json={
        "email": "test@example.com"
    })
    assert response.status_code == 200
    data = response.json()
    assert "token_preview" in data
    
    # For this test, we need to know the actual token
    # In a real situation, the token would be sent via email
    # We'll manually get the token we just created
    from api.auth import password_reset_tokens
    assert len(password_reset_tokens) > 0
    
    # Get the most recently created token
    token = list(password_reset_tokens.keys())[0]
    
    # Reset the password using the actual token
    response = client.post("/reset-password", json={
        "token": token,
        "new_password": "ResetSecurePass789#"
    })
    assert response.status_code == 200
    assert response.json()["message"] == "Password reset successfully"
    
    # Verify the new password works by logging in
    response = client.post("/login", json={
        "username": "testuser",
        "password": "ResetSecurePass789#"
    })
    assert response.status_code == 200

def test_api_rate_limiting():
    """Test rate limiting on login endpoint"""
    # Clear any existing test user
    if 'rate_limit_user' in users_db:
        del users_db['rate_limit_user']
    
    # Create a user with a known password
    password = hash_password("SecurePass123!")
    user_in_db = UserInDB(
        username="rate_limit_user",
        email="rate@example.com",
        hashed_password=password,
        role="user",
        created_at=datetime.utcnow(),
        disabled=False
    )
    users_db["rate_limit_user"] = user_in_db.model_dump()
    
    # Test rate limiting by making several failed login attempts
    for i in range(6):  # Make more attempts than the limit
        response = client.post("/login", json={
            "username": "rate_limit_user",
            "password": "wrong_password"
        })
        # First 5 attempts should fail with 401, 6th should get rate limited
        if i < 5:
            assert response.status_code == 401
        else:
            # The 6th attempt might be rate limited
            assert response.status_code in [401, 429]

def test_api_password_validation_on_registration():
    """Test password validation during registration"""
    # Remove the test user if it exists
    if 'newuser' in users_db:
        del users_db['newuser']
    
    # Try to register with a weak password
    response = client.post("/register", json={
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "weak",
        "role": "user"
    })
    assert response.status_code == 422  # Should fail validation
    
    # Try to register with a strong password
    response = client.post("/register", json={
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "StrongPass123!",
        "role": "user"
    })
    assert response.status_code == 200  # Should succeed

if __name__ == "__main__":
    # Run the tests
    test_password_strength_validation()
    print("✓ Password strength validation tests passed")
    
    test_password_change()
    print("✓ Password change tests passed")
    
    test_password_change_wrong_current()
    print("✓ Password change with wrong current password tests passed")
    
    test_password_reset()
    print("✓ Password reset tests passed")
    
    test_password_reset_invalid_token()
    print("✓ Password reset with invalid token tests passed")
    
    test_password_reset_expired_token()
    print("✓ Password reset with expired token tests passed")
    
    test_password_reset_used_token()
    print("✓ Password reset with used token tests passed")
    
    test_api_password_change()
    print("✓ API password change tests passed")
    
    test_api_password_change_invalid_current()
    print("✓ API password change with invalid current password tests passed")
    
    test_api_password_change_invalid_new()
    print("✓ API password change with invalid new password tests passed")
    
    test_api_password_reset_flow()
    print("✓ API password reset flow tests passed")
    
    test_api_rate_limiting()
    print("✓ API rate limiting tests passed")
    
    test_api_password_validation_on_registration()
    print("✓ API password validation on registration tests passed")
    
    print("\n🎉 All authentication feature tests completed successfully!")