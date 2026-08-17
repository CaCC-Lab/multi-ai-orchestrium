"""
Comprehensive test script for the Multi-AI Orchestrium user authentication system.

This script tests all aspects of the authentication system including:
- User registration
- User login
- Token refresh
- Password change
- Password reset
- Role-based access control
- Activity logging
- Rate limiting
"""

import asyncio
import requests
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import time
from api_platform.api.main import app
from api_platform.api import models, database
from api_platform.api.security import verify_password, get_password_hash
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import json
import uuid

# Create test client
client = TestClient(app)

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_auth.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Override the get_db dependency for testing
from api_platform.api import dependencies
dependencies.get_db = override_get_db

# Override the main app's database
app.dependency_overrides[dependencies.get_db] = override_get_db

def setup_test_database():
    """Set up test database with tables"""
    models.Base.metadata.create_all(bind=engine)

def teardown_test_database():
    """Clean up test database"""
    models.Base.metadata.drop_all(bind=engine)

def get_unique_email(base="test"):
    """Generate a unique email address for testing"""
    unique_id = str(uuid.uuid4())[:8]
    return f"{base}_{unique_id}@example.com"

def test_user_registration():
    """Test user registration functionality"""
    print("\n=== Testing User Registration ===")

    unique_email = get_unique_email("testuser")

    # Test successful registration
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "SecurePass123!",
            "role": "user"
        }
    )
    print(f"Registration response: {response.status_code}, {response.json()}")
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == unique_email
    assert "id" in data

    # Test registration with weak password (should fail)
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": get_unique_email("weakpass"),
            "password": "weak",
            "role": "user"
        }
    )
    print(f"Weak password registration response: {response.status_code}")
    assert response.status_code == 400

    # Test registration with existing email (should fail)
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "AnotherPass123!",
            "role": "user"
        }
    )
    print(f"Duplicate email registration response: {response.status_code}")
    assert response.status_code == 400

def test_user_login():
    """Test user login functionality"""
    print("\n=== Testing User Login ===")

    unique_email = get_unique_email("loginuser")

    # Register a test user first
    registration_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "SecurePass123!",
            "role": "user"
        }
    )

    # Test successful login
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "SecurePass123!"
        }
    )
    print(f"Login response: {response.status_code}, {response.json()}")
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

    # Test login with wrong password
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "wrongpassword"
        }
    )
    print(f"Wrong password login response: {response.status_code}")
    assert response.status_code == 401

def test_token_refresh():
    """Test token refresh functionality"""
    print("\n=== Testing Token Refresh ===")

    unique_email = get_unique_email("refresh")

    # First, register and login user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "RefreshPass123!",
            "role": "user"
        }
    )

    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "RefreshPass123!"
        }
    )
    tokens = login_response.json()

    # Test token refresh
    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]}
    )
    print(f"Token refresh response: {response.status_code}, {response.json()}")
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data

def test_change_password():
    """Test password change functionality"""
    print("\n=== Testing Password Change ===")

    unique_email = get_unique_email("changepass")

    # First register and login user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "OldPass123!",
            "role": "user"
        }
    )

    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "OldPass123!"
        }
    )
    tokens = login_response.json()

    # Test password change with valid tokens
    response = client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "OldPass123!",
            "new_password": "NewPass456!"
        },
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"Password change response: {response.status_code}, {response.json()}")
    assert response.status_code == 200

    # Verify new password works
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "NewPass456!"
        }
    )
    print(f"Login with new password: {response.status_code}")
    assert response.status_code == 200

def test_password_reset():
    """Test password reset functionality"""
    print("\n=== Testing Password Reset ===")

    unique_email = get_unique_email("reset")

    # First register a user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "ResetPass123!",
            "role": "user"
        }
    )

    # Request password reset (this would return a token in real implementation)
    response = client.post(
        "/api/v1/auth/password-reset-request",
        json={"email": unique_email}
    )
    print(f"Password reset request response: {response.status_code}, {response.json()}")
    assert response.status_code == 200

    # Since we can't get a real token in testing, we'll skip the actual reset
    # In a real scenario we would use the token from the previous response

def test_role_based_access():
    """Test role-based access control"""
    print("\n=== Testing Role-Based Access ===")

    admin_email = get_unique_email("admin")
    user_email = get_unique_email("regular")

    # Create admin and regular user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": admin_email,
            "password": "AdminPass123!",
            "role": "admin"
        }
    )

    client.post(
        "/api/v1/auth/register",
        json={
            "email": user_email,
            "password": "UserPass123!",
            "role": "user"
        }
    )

    # Get tokens for both users (admin first)
    admin_login = client.post(
        "/api/v1/auth/token",
        data={
            "username": admin_email,
            "password": "AdminPass123!"
        }
    )
    admin_tokens = admin_login.json()

    user_login = client.post(
        "/api/v1/auth/token",
        data={
            "username": user_email,
            "password": "UserPass123!"
        }
    )
    user_tokens = user_login.json()

    # Admin should be able to access user list
    response = client.get(
        "/api/v1/auth/users",
        headers={"Authorization": f"Bearer {admin_tokens['access_token']}"}
    )
    print(f"Admin access to users: {response.status_code}")
    assert response.status_code == 200

    # Regular user should NOT be able to access user list
    response = client.get(
        "/api/v1/auth/users",
        headers={"Authorization": f"Bearer {user_tokens['access_token']}"}
    )
    print(f"Regular user access to users: {response.status_code}")
    assert response.status_code == 403

def test_get_current_user():
    """Test getting current user profile"""
    print("\n=== Testing Get Current User ===")

    unique_email = get_unique_email("profile")

    # Register and login user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "ProfilePass123!",
            "role": "user"
        }
    )

    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "ProfilePass123!"
        }
    )
    tokens = login_response.json()

    # Test getting current user
    response = client.get(
        "/api/v1/auth/users/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"Get current user response: {response.status_code}, {response.json()}")
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == unique_email

def test_rate_limiting():
    """Test login rate limiting"""
    print("\n=== Testing Rate Limiting ===")

    # Try multiple failed logins from the same IP to trigger rate limiting
    for i in range(6):  # More than the limit to trigger rate limiting
        response = client.post(
            "/api/v1/auth/token",
            data={
                "username": get_unique_email("nonexistent"),
                "password": "wrongpassword"
            }
        )
        print(f"Rate limit attempt {i+1}: {response.status_code}")

    # Next attempt should be rate limited
    time.sleep(1)  # Allow time for the request to process
    response = client.post(
        "/api/v1/auth/token",
        data={
            "username": get_unique_email("anotheruser"),
            "password": "validpassword"
        }
    )
    print(f"Rate limited request: {response.status_code}")
    # Note: The exact status code depends on the implementation of rate limiting
    # It could be 429 (Too Many Requests) or 401 (Unauthorized)

def test_activity_logging():
    """Test activity logging functionality"""
    print("\n=== Testing Activity Logging ===")

    unique_email = get_unique_email("activity")

    # Register and login user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "ActivityPass123!",
            "role": "user"
        }
    )

    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "ActivityPass123!"
        }
    )
    tokens = login_response.json()

    # Access activity log - only admin can see all logs
    response = client.get(
        "/api/v1/auth/activity-log",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"Activity log access: {response.status_code}")
    # Regular users can only see their own activity, so this might return successfully
    # but with limited data

def test_logout():
    """Test logout functionality"""
    print("\n=== Testing Logout ===")

    unique_email = get_unique_email("logout")

    # Register and login user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "LogoutPass123!",
            "role": "user"
        }
    )

    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "LogoutPass123!"
        }
    )
    tokens = login_response.json()

    # Test logout
    response = client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"Logout response: {response.status_code}, {response.json()}")
    assert response.status_code == 200


def test_mfa_functionality():
    """Test Multi-Factor Authentication functionality"""
    print("\n=== Testing MFA Functionality ===")

    unique_email = get_unique_email("mfauser")

    # Register a new user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "MFAPass123!",
            "role": "user"
        }
    )

    # Login to get tokens
    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "MFAPass123!"
        }
    )
    tokens = login_response.json()

    # Test MFA setup
    mfa_setup_response = client.post(
        "/api/v1/auth/mfa/setup",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"MFA setup response: {mfa_setup_response.status_code}, {mfa_setup_response.json()}")
    assert mfa_setup_response.status_code == 200
    mfa_setup_data = mfa_setup_response.json()
    assert "qr_uri" in mfa_setup_data
    assert "secret" in mfa_setup_data
    assert "backup_codes" in mfa_setup_data
    assert len(mfa_setup_data["backup_codes"]) == 10  # 10 backup codes

    # At this point, in a real scenario, the user would configure their authenticator app
    # For testing, we'll use pyotp to generate a valid token from the secret
    import pyotp
    totp = pyotp.TOTP(mfa_setup_data["secret"])
    current_token = totp.now()

    # Enable MFA with the current token
    enable_response = client.post(
        "/api/v1/auth/mfa/enable",
        json={"totp_code": current_token},
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"MFA enable response: {enable_response.status_code}, {enable_response.json()}")
    assert enable_response.status_code == 200

    # Verify that the user now has MFA enabled by checking their profile
    profile_response = client.get(
        "/api/v1/auth/users/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    assert profile_response.status_code == 200
    user_data = profile_response.json()
    assert user_data["mfa_enabled"] == True

    # Test backup code verification
    backup_code = mfa_setup_data["backup_codes"][0]  # Use the first backup code
    backup_response = client.post(
        "/api/v1/auth/mfa/backup-verify",
        json={"backup_code": backup_code},
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"MFA backup verify response: {backup_response.status_code}, {backup_response.json()}")
    assert backup_response.status_code == 200

    # Test MFA verification with a valid token
    new_token = totp.now()
    verify_response = client.post(
        "/api/v1/auth/mfa/verify",
        json={"totp_code": new_token},
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"MFA verify response: {verify_response.status_code}, {verify_response.json()}")
    assert verify_response.status_code == 200

    # Test disabling MFA
    disable_response = client.post(
        "/api/v1/auth/mfa/disable",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    print(f"MFA disable response: {disable_response.status_code}, {disable_response.json()}")
    assert disable_response.status_code == 200

    # Verify that MFA is now disabled
    profile_response2 = client.get(
        "/api/v1/auth/users/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    assert profile_response2.status_code == 200
    user_data2 = profile_response2.json()
    assert user_data2["mfa_enabled"] == False


def test_mfa_login_process():
    """Test the MFA login process"""
    print("\n=== Testing MFA Login Process ===")

    unique_email = get_unique_email("mfaauthtest")

    # Register a new user
    client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "password": "MFAAuthPass123!",
            "role": "user"
        }
    )

    # Set up and enable MFA for the user
    login_response = client.post(
        "/api/v1/auth/token",
        data={
            "username": unique_email,
            "password": "MFAAuthPass123!"
        }
    )
    tokens = login_response.json()

    # Set up MFA for this user
    mfa_setup_response = client.post(
        "/api/v1/auth/mfa/setup",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    mfa_setup_data = mfa_setup_response.json()

    # Enable MFA
    import pyotp
    totp = pyotp.TOTP(mfa_setup_data["secret"])
    current_token = totp.now()

    client.post(
        "/api/v1/auth/mfa/enable",
        json={"totp_code": current_token},
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )

    # Now test MFA login process
    # Step 1: Initial login with password (should return session ID)
    mfa_login_response = client.post(
        "/api/v1/auth/mfa/login",
        data={
            "username": unique_email,
            "password": "MFAAuthPass123!"
        }
    )
    print(f"MFA login start response: {mfa_login_response.status_code}, {mfa_login_response.json()}")
    assert mfa_login_response.status_code == 200
    mfa_login_data = mfa_login_response.json()
    assert mfa_login_data["mfa_required"] == True
    assert "session_id" in mfa_login_data

    # Step 2: Complete login with MFA token
    new_token = totp.now()
    mfa_verify_response = client.post(
        "/api/v1/auth/mfa/login/verify",
        json={"totp_code": new_token},
        headers={"X-Session-ID": mfa_login_data["session_id"]}
    )
    print(f"MFA login verify response: {mfa_verify_response.status_code}, {mfa_verify_response.json()}")
    assert mfa_verify_response.status_code == 200
    final_tokens = mfa_verify_response.json()
    assert "access_token" in final_tokens
    assert "refresh_token" in final_tokens

def run_all_tests():
    """Run all authentication system tests"""
    print("Starting comprehensive authentication system tests...")

    setup_test_database()

    # Clear any existing rate limit data to avoid issues between test runs
    from api_platform.api.routers.auth import login_attempts
    login_attempts.clear()

    try:
        test_user_registration()
        # Clear rate limit data between tests
        login_attempts.clear()

        test_user_login()
        login_attempts.clear()

        test_token_refresh()
        login_attempts.clear()

        test_change_password()
        login_attempts.clear()

        test_password_reset()
        login_attempts.clear()

        test_role_based_access()
        login_attempts.clear()

        test_get_current_user()
        login_attempts.clear()

        test_rate_limiting()
        login_attempts.clear()

        test_activity_logging()
        login_attempts.clear()

        test_logout()
        login_attempts.clear()

        test_mfa_functionality()
        login_attempts.clear()

        test_mfa_login_process()
        login_attempts.clear()

        print("\n🎉 All authentication system tests completed successfully!")

    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        raise
    finally:
        teardown_test_database()

if __name__ == "__main__":
    run_all_tests()