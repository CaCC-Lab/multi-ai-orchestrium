#!/usr/bin/env python3
"""
Test suite for user roles and permissions (RBAC)
"""

import pytest
import sys
import os
from fastapi.testclient import TestClient

# Add src directory to path to import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.api.main import app
from src.api.auth import users_db, UserRole

# Initialize test client
client = TestClient(app)

def setup_function():
    """Reset users_db before each test"""
    users_db.clear()

def teardown_function():
    """Clean up after each test"""
    users_db.clear()


class TestUserRoles:
    """Test user role system"""
    
    def test_register_user_with_default_role(self):
        """Test that new users get the default USER role"""
        user_data = {
            "username": "defaultroleuser",
            "email": "default@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        
        # Get user info
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 200
        user = response.json()
        assert user["role"] == UserRole.USER.value
    
    def test_register_user_with_specific_role(self):
        """Test registering a user with a specific role"""
        user_data = {
            "username": "adminuser",
            "email": "admin@example.com",
            "password": "securepassword123",
            "role": UserRole.ADMIN.value
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        token = response.json()["access_token"]
        
        # Get user info
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 200
        user = response.json()
        assert user["role"] == UserRole.ADMIN.value
    
    def test_all_role_types(self):
        """Test creating users with all role types"""
        roles = [UserRole.ADMIN, UserRole.MANAGER, UserRole.USER, UserRole.VIEWER]
        
        for idx, role in enumerate(roles):
            user_data = {
                "username": f"user_{role.value}_{idx}",
                "email": f"{role.value}_{idx}@example.com",
                "password": "securepassword123",
                "role": role.value
            }
            response = client.post("/register", json=user_data)
            assert response.status_code == 200


class TestPermissions:
    """Test permission checks"""
    
    def test_admin_can_delete_users(self):
        """Test that admin can delete users"""
        # Create admin user
        admin_data = {
            "username": "admin",
            "email": "admin@example.com",
            "password": "adminpass",
            "role": UserRole.ADMIN.value
        }
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        
        # Create regular user
        user_data = {
            "username": "regularuser",
            "email": "regular@example.com",
            "password": "userpass"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        
        # Admin deletes regular user
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = client.delete("/users/regularuser", headers=headers)
        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"]
    
    def test_user_cannot_delete_users(self):
        """Test that regular user cannot delete users"""
        # Create two regular users
        user1_data = {
            "username": "user1",
            "email": "user1@example.com",
            "password": "pass1"
        }
        response = client.post("/register", json=user1_data)
        user1_token = response.json()["access_token"]
        
        user2_data = {
            "username": "user2",
            "email": "user2@example.com",
            "password": "pass2"
        }
        response = client.post("/register", json=user2_data)
        assert response.status_code == 200
        
        # User1 tries to delete user2
        headers = {"Authorization": f"Bearer {user1_token}"}
        response = client.delete("/users/user2", headers=headers)
        assert response.status_code == 403
        assert "Insufficient permissions" in response.json()["detail"]
    
    def test_admin_cannot_delete_themselves(self):
        """Test that admin cannot delete their own account"""
        # Create admin user
        admin_data = {
            "username": "admin",
            "email": "admin@example.com",
            "password": "adminpass",
            "role": UserRole.ADMIN.value
        }
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        
        # Admin tries to delete themselves
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = client.delete("/users/admin", headers=headers)
        assert response.status_code == 400
        assert "cannot delete your own account" in response.json()["detail"]
    
    def test_manager_can_update_other_users(self):
        """Test that manager can update other users"""
        # Create manager
        manager_data = {
            "username": "manager",
            "email": "manager@example.com",
            "password": "managerpass",
            "role": UserRole.MANAGER.value
        }
        response = client.post("/register", json=manager_data)
        manager_token = response.json()["access_token"]
        
        # Create regular user
        user_data = {
            "username": "regularuser",
            "email": "regular@example.com",
            "password": "userpass"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        
        # Manager updates regular user
        headers = {"Authorization": f"Bearer {manager_token}"}
        update_data = {"email": "newemail@example.com"}
        response = client.put("/users/regularuser", json=update_data, headers=headers)
        assert response.status_code == 200
        assert response.json()["email"] == "newemail@example.com"
    
    def test_user_cannot_update_other_users(self):
        """Test that regular user cannot update other users"""
        # Create two regular users
        user1_data = {
            "username": "user1",
            "email": "user1@example.com",
            "password": "pass1"
        }
        response = client.post("/register", json=user1_data)
        user1_token = response.json()["access_token"]
        
        user2_data = {
            "username": "user2",
            "email": "user2@example.com",
            "password": "pass2"
        }
        response = client.post("/register", json=user2_data)
        assert response.status_code == 200
        
        # User1 tries to update user2
        headers = {"Authorization": f"Bearer {user1_token}"}
        update_data = {"email": "hacked@example.com"}
        response = client.put("/users/user2", json=update_data, headers=headers)
        assert response.status_code == 403
        assert "don't have permission" in response.json()["detail"]
    
    def test_user_can_update_themselves(self):
        """Test that user can update their own information"""
        # Create regular user
        user_data = {
            "username": "selfupdateuser",
            "email": "old@example.com",
            "password": "userpass"
        }
        response = client.post("/register", json=user_data)
        user_token = response.json()["access_token"]
        
        # User updates themselves
        headers = {"Authorization": f"Bearer {user_token}"}
        update_data = {"email": "new@example.com"}
        response = client.put("/users/selfupdateuser", json=update_data, headers=headers)
        assert response.status_code == 200
        assert response.json()["email"] == "new@example.com"
    
    def test_only_admin_can_change_roles(self):
        """Test that only admin can change user roles"""
        # Create manager
        manager_data = {
            "username": "manager",
            "email": "manager@example.com",
            "password": "managerpass",
            "role": UserRole.MANAGER.value
        }
        response = client.post("/register", json=manager_data)
        manager_token = response.json()["access_token"]
        
        # Create regular user
        user_data = {
            "username": "regularuser",
            "email": "regular@example.com",
            "password": "userpass"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        
        # Manager tries to change user's role
        headers = {"Authorization": f"Bearer {manager_token}"}
        update_data = {"role": UserRole.ADMIN.value}
        response = client.put("/users/regularuser", json=update_data, headers=headers)
        assert response.status_code == 403
        assert "Only admins can change user roles" in response.json()["detail"]
    
    def test_admin_can_change_roles(self):
        """Test that admin can change user roles"""
        # Create admin
        admin_data = {
            "username": "admin",
            "email": "admin@example.com",
            "password": "adminpass",
            "role": UserRole.ADMIN.value
        }
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        
        # Create regular user
        user_data = {
            "username": "regularuser",
            "email": "regular@example.com",
            "password": "userpass"
        }
        response = client.post("/register", json=user_data)
        assert response.status_code == 200
        
        # Admin changes user's role
        headers = {"Authorization": f"Bearer {admin_token}"}
        update_data = {"role": UserRole.MANAGER.value}
        response = client.put("/users/regularuser", json=update_data, headers=headers)
        assert response.status_code == 200
        assert response.json()["role"] == UserRole.MANAGER.value


class TestActivityLogs:
    """Test activity log permissions"""
    
    def test_manager_can_view_all_activity_logs(self):
        """Test that manager can view all activity logs"""
        # Create manager
        manager_data = {
            "username": "manager",
            "email": "manager@example.com",
            "password": "managerpass",
            "role": UserRole.MANAGER.value
        }
        response = client.post("/register", json=manager_data)
        manager_token = response.json()["access_token"]
        
        # Manager gets activity logs
        headers = {"Authorization": f"Bearer {manager_token}"}
        response = client.get("/activity-logs", headers=headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_user_cannot_view_all_activity_logs(self):
        """Test that regular user cannot view all activity logs"""
        # Create regular user
        user_data = {
            "username": "regularuser",
            "email": "regular@example.com",
            "password": "userpass"
        }
        response = client.post("/register", json=user_data)
        user_token = response.json()["access_token"]
        
        # User tries to get all activity logs
        headers = {"Authorization": f"Bearer {user_token}"}
        response = client.get("/activity-logs", headers=headers)
        assert response.status_code == 403
        assert "Insufficient permissions" in response.json()["detail"]
    
    def test_user_can_view_own_activity_logs(self):
        """Test that user can view their own activity logs"""
        # Create regular user
        user_data = {
            "username": "regularuser",
            "email": "regular@example.com",
            "password": "userpass"
        }
        response = client.post("/register", json=user_data)
        user_token = response.json()["access_token"]
        
        # User gets their own activity logs
        headers = {"Authorization": f"Bearer {user_token}"}
        response = client.get("/activity-logs/me", headers=headers)
        assert response.status_code == 200
        logs = response.json()
        assert isinstance(logs, list)
        # User should have at least one log (registration)
        assert len(logs) > 0
        assert all(log["username"] == "regularuser" for log in logs)
    
    def test_manager_can_view_activity_stats(self):
        """Test that manager can view activity statistics"""
        # Create manager
        manager_data = {
            "username": "manager",
            "email": "manager@example.com",
            "password": "managerpass",
            "role": UserRole.MANAGER.value
        }
        response = client.post("/register", json=manager_data)
        manager_token = response.json()["access_token"]
        
        # Manager gets activity stats
        headers = {"Authorization": f"Bearer {manager_token}"}
        response = client.get("/activity-logs/stats", headers=headers)
        assert response.status_code == 200
        stats = response.json()
        assert "total_activities" in stats
        assert "actions" in stats
        assert "top_users" in stats
        assert "unique_users" in stats


# Run all tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
