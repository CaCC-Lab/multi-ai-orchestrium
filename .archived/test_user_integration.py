#!/usr/bin/env python3
"""
Integration tests for user management system
Testing complete user lifecycle: create, read, update, delete
"""

import pytest
import sys
import os
from unittest.mock import patch
from fastapi.testclient import TestClient

# Add src directory to path to import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.api.main import app
from src.api.auth import users_db

def setup_function():
    """Reset users_db before each test"""
    users_db.clear()

def teardown_function():
    """Clean up after each test"""
    users_db.clear()

class TestUserManagementLifecycle:
    """Test complete user management lifecycle"""

    def test_full_user_lifecycle(self):
        """Test creating, reading, updating, and deleting a user"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # 1. Register a user (CREATE)
        user_data = {
            "username": "lifecycleuser",
            "email": "lifecycle@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 2. Get the user we just created (READ)
        response = client.get("/users/lifecycleuser", headers=headers)
        assert response.status_code == 200
        user_data = response.json()
        assert user_data["username"] == "lifecycleuser"
        assert user_data["email"] == "lifecycle@example.com"
        assert user_data["disabled"] is False

        # 3. Get all users and verify our user is there (READ ALL)
        response = client.get("/users", headers=headers)
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 1
        assert users[0]["username"] == "lifecycleuser"

        # 4. Update the user (UPDATE)
        update_data = {
            "email": "updated@example.com",
            "disabled": True
        }
        response = client.put("/users/lifecycleuser", json=update_data, headers=headers)
        assert response.status_code == 200
        updated_user = response.json()
        assert updated_user["email"] == "updated@example.com"
        assert updated_user["disabled"] is True

        # Verify the update was persisted
        response = client.get("/users/lifecycleuser", headers=headers)
        assert response.status_code == 200
        user_data = response.json()
        assert user_data["email"] == "updated@example.com"
        assert user_data["disabled"] is True

        # 5. Delete the user (DELETE)
        response = client.delete("/users/lifecycleuser", headers=headers)
        assert response.status_code == 200
        assert "lifecycleuser" in response.json()["message"]

        # Verify the user is gone - accessing with the now-invalid token should return 401
        # because the token is still valid but the user doesn't exist anymore
        response = client.get("/users/lifecycleuser", headers=headers)
        # After user deletion, the token becomes invalid because the user no longer exists
        assert response.status_code == 401
        assert "Could not validate credentials" in response.json()["detail"]

    def test_multiple_users_lifecycle(self):
        """Test managing multiple users"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # Register first user
        user1_data = {
            "username": "user1",
            "email": "user1@example.com",
            "password": "securepassword1"
        }
        response = client.post("/register", json=user1_data)
        assert response.status_code == 200
        token1 = response.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}

        # Register second user
        user2_data = {
            "username": "user2",
            "email": "user2@example.com",
            "password": "securepassword2"
        }
        response = client.post("/register", json=user2_data)
        assert response.status_code == 200
        token2 = response.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}

        # Both users should be in the system
        response = client.get("/users", headers=headers1)
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 2
        usernames = {user["username"] for user in users}
        assert usernames == {"user1", "user2"}

        # Update user2 using user1's token (should work in this prototype)
        update_data = {"email": "updateduser2@example.com"}
        response = client.put("/users/user2", json=update_data, headers=headers1)
        assert response.status_code == 200

        # Verify the update
        response = client.get("/users/user2", headers=headers2)
        assert response.status_code == 200
        user2_data = response.json()
        assert user2_data["email"] == "updateduser2@example.com"

        # Delete user1
        response = client.delete("/users/user1", headers=headers1)
        assert response.status_code == 200

        # Only user2 should remain
        response = client.get("/users", headers=headers2)
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 1
        assert users[0]["username"] == "user2"


class TestUserManagementEdgeCases:
    """Test edge cases and error conditions"""
    
    def test_update_nonexistent_user(self):
        """Test updating a user that doesn't exist"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # Register a user to get a token
        user_data = {
            "username": "updateruser",
            "email": "updater@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Try to update a non-existent user
        update_data = {"email": "updated@example.com"}
        response = client.put("/users/nonexistentuser", json=update_data, headers=headers)
        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]
    
    def test_delete_nonexistent_user(self):
        """Test deleting a user that doesn't exist"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # Register a user to get a token
        user_data = {
            "username": "deleteruser",
            "email": "deleter@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Try to delete a non-existent user
        response = client.delete("/users/nonexistentuser", headers=headers)
        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]
    
    def test_get_nonexistent_user(self):
        """Test getting a user that doesn't exist"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # Register a user to get a token
        user_data = {
            "username": "getteruser",
            "email": "getter@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Try to get a non-existent user
        response = client.get("/users/nonexistentuser", headers=headers)
        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]
    
    def test_duplicate_username_different_users(self):
        """Test that duplicate usernames are properly rejected"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # Register first user
        user1_data = {
            "username": "duplicateuser",
            "email": "duplicate1@example.com",
            "password": "securepassword1"
        }
        response = client.post("/register", json=user1_data)
        assert response.status_code == 200

        # Try to register another user with same username
        user2_data = {
            "username": "duplicateuser",
            "email": "duplicate2@example.com",
            "password": "securepassword2"
        }
        response = client.post("/register", json=user2_data)
        assert response.status_code == 400
        assert "Username already registered" in response.json()["detail"]


class TestUserUpdateOperations:
    """Test different types of user updates"""
    
    def test_update_email_only(self):
        """Test updating only the email field"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # Register a user
        user_data = {
            "username": "emailupdateuser",
            "email": "old@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Update only the email
        update_data = {"email": "new@example.com"}
        response = client.put("/users/emailupdateuser", json=update_data, headers=headers)
        assert response.status_code == 200
        updated_user = response.json()
        assert updated_user["email"] == "new@example.com"
        assert updated_user["username"] == "emailupdateuser"
        assert updated_user["disabled"] is False  # Should remain unchanged
    
    def test_update_disabled_only(self):
        """Test updating only the disabled field"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # Register a user
        user_data = {
            "username": "disabledupdateuser",
            "email": "disabled@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Update only the disabled field
        update_data = {"disabled": True}
        response = client.put("/users/disabledupdateuser", json=update_data, headers=headers)
        assert response.status_code == 200
        updated_user = response.json()
        assert updated_user["disabled"] is True
        assert updated_user["email"] == "disabled@example.com"
        assert updated_user["username"] == "disabledupdateuser"
    
    def test_update_multiple_fields(self):
        """Test updating multiple fields at once"""
        # Create a fresh test client for this test to ensure isolation
        client = TestClient(app)

        # Register a user
        user_data = {
            "username": "multiupdateuser",
            "email": "multiold@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Update both email and disabled fields
        update_data = {
            "email": "multinew@example.com",
            "disabled": True
        }
        response = client.put("/users/multiupdateuser", json=update_data, headers=headers)
        assert response.status_code == 200
        updated_user = response.json()
        assert updated_user["email"] == "multinew@example.com"
        assert updated_user["disabled"] is True
        assert updated_user["username"] == "multiupdateuser"


# Run all tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])