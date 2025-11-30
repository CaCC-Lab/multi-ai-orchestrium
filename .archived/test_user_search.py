#!/usr/bin/env python3
"""
Test suite for user search, filtering, and pagination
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


class TestUserSearch:
    """Test user search functionality"""
    
    def test_search_by_username(self):
        """Test searching users by username"""
        # Create multiple users
        users = [
            {"username": "alice", "email": "alice@example.com", "password": "pass1"},
            {"username": "bob", "email": "bob@example.com", "password": "pass2"},
            {"username": "charlie", "email": "charlie@example.com", "password": "pass3"}
        ]
        
        for user in users:
            response = client.post("/register", json=user)
            assert response.status_code == 200
        
        # Login as first user to get token
        token = client.post("/register", json={"username": "searcher", "email": "search@example.com", "password": "pass"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Search for "ali"
        response = client.get("/users?search=ali", headers=headers)
        assert response.status_code == 200
        users_found = response.json()
        assert len(users_found) >= 1
        assert any(user["username"] == "alice" for user in users_found)
    
    def test_search_by_email(self):
        """Test searching users by email"""
        # Create multiple users
        users = [
            {"username": "user1", "email": "admin@company.com", "password": "pass1"},
            {"username": "user2", "email": "support@company.com", "password": "pass2"},
            {"username": "user3", "email": "sales@example.com", "password": "pass3"}
        ]
        
        for user in users:
            response = client.post("/register", json=user)
            assert response.status_code == 200
        
        # Login to get token
        token = client.post("/register", json={"username": "searcher", "email": "search@example.com", "password": "pass"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Search for "company"
        response = client.get("/users?search=company", headers=headers)
        assert response.status_code == 200
        users_found = response.json()
        assert len(users_found) >= 2
        assert all("company" in user["email"] for user in users_found if user["username"] in ["user1", "user2"])
    
    def test_case_insensitive_search(self):
        """Test that search is case insensitive"""
        # Create user
        user_data = {"username": "TestUser", "email": "TestEmail@example.com", "password": "pass"}
        response = client.post("/register", json=user_data)
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Search with lowercase
        response = client.get("/users?search=testuser", headers=headers)
        assert response.status_code == 200
        users_found = response.json()
        assert any(user["username"] == "TestUser" for user in users_found)
        
        # Search with uppercase
        response = client.get("/users?search=TESTEMAIL", headers=headers)
        assert response.status_code == 200
        users_found = response.json()
        assert any(user["email"] == "TestEmail@example.com" for user in users_found)


class TestUserFiltering:
    """Test user filtering functionality"""
    
    def test_filter_by_role(self):
        """Test filtering users by role"""
        # Create users with different roles
        users = [
            {"username": "admin1", "email": "admin1@example.com", "password": "pass1", "role": UserRole.ADMIN.value},
            {"username": "admin2", "email": "admin2@example.com", "password": "pass2", "role": UserRole.ADMIN.value},
            {"username": "user1", "email": "user1@example.com", "password": "pass3", "role": UserRole.USER.value},
            {"username": "manager1", "email": "manager1@example.com", "password": "pass4", "role": UserRole.MANAGER.value}
        ]
        
        for user in users:
            response = client.post("/register", json=user)
            assert response.status_code == 200
        
        # Login as first user to get token
        token = users[0]
        token_response = client.post("/login", json={"username": "admin1", "password": "pass1"})
        token = token_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Filter by ADMIN role
        response = client.get(f"/users?role={UserRole.ADMIN.value}", headers=headers)
        assert response.status_code == 200
        admins = response.json()
        assert len(admins) == 2
        assert all(user["role"] == UserRole.ADMIN.value for user in admins)
        
        # Filter by MANAGER role
        response = client.get(f"/users?role={UserRole.MANAGER.value}", headers=headers)
        assert response.status_code == 200
        managers = response.json()
        assert len(managers) == 1
        assert managers[0]["username"] == "manager1"
    
    def test_filter_by_disabled_status(self):
        """Test filtering users by disabled status"""
        # Create admin user
        admin_data = {"username": "admin", "email": "admin@example.com", "password": "pass", "role": UserRole.ADMIN.value}
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create regular users
        users = [
            {"username": "user1", "email": "user1@example.com", "password": "pass1"},
            {"username": "user2", "email": "user2@example.com", "password": "pass2"},
            {"username": "user3", "email": "user3@example.com", "password": "pass3"}
        ]
        
        for user in users:
            response = client.post("/register", json=user)
            assert response.status_code == 200
        
        # Disable user1
        response = client.put("/users/user1", json={"disabled": True}, headers=headers)
        assert response.status_code == 200
        
        # Filter for active users
        response = client.get("/users?disabled=false", headers=headers)
        assert response.status_code == 200
        active_users = response.json()
        assert all(not user["disabled"] for user in active_users)
        
        # Filter for disabled users
        response = client.get("/users?disabled=true", headers=headers)
        assert response.status_code == 200
        disabled_users = response.json()
        assert len(disabled_users) >= 1
        assert all(user["disabled"] for user in disabled_users)
    
    def test_combine_multiple_filters(self):
        """Test combining multiple filters"""
        # Create admin user
        admin_data = {"username": "admin", "email": "admin@example.com", "password": "pass", "role": UserRole.ADMIN.value}
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create users with various attributes
        users = [
            {"username": "manager1", "email": "manager1@company.com", "password": "pass1", "role": UserRole.MANAGER.value},
            {"username": "manager2", "email": "manager2@company.com", "password": "pass2", "role": UserRole.MANAGER.value},
            {"username": "user1", "email": "user1@company.com", "password": "pass3", "role": UserRole.USER.value}
        ]
        
        for user in users:
            response = client.post("/register", json=user)
            assert response.status_code == 200
        
        # Combine role filter and search
        response = client.get(f"/users?role={UserRole.MANAGER.value}&search=company", headers=headers)
        assert response.status_code == 200
        results = response.json()
        assert len(results) >= 2
        assert all(user["role"] == UserRole.MANAGER.value and "company" in user["email"] for user in results if user["username"].startswith("manager"))


class TestPagination:
    """Test pagination functionality"""
    
    def test_pagination_limit(self):
        """Test pagination limit parameter"""
        # Create admin user
        admin_data = {"username": "admin", "email": "admin@example.com", "password": "pass", "role": UserRole.ADMIN.value}
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create 10 users
        for i in range(10):
            user_data = {"username": f"user{i}", "email": f"user{i}@example.com", "password": "pass"}
            response = client.post("/register", json=user_data)
            assert response.status_code == 200
        
        # Get users with limit=5
        response = client.get("/users?limit=5", headers=headers)
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 5
    
    def test_pagination_offset(self):
        """Test pagination offset parameter"""
        # Create admin user
        admin_data = {"username": "admin", "email": "admin@example.com", "password": "pass", "role": UserRole.ADMIN.value}
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create users
        for i in range(5):
            user_data = {"username": f"user{i:02d}", "email": f"user{i}@example.com", "password": "pass"}
            response = client.post("/register", json=user_data)
            assert response.status_code == 200
        
        # Get first page
        response1 = client.get("/users?limit=3&offset=0&sort_by=username&order=asc", headers=headers)
        assert response1.status_code == 200
        page1 = response1.json()
        
        # Get second page
        response2 = client.get("/users?limit=3&offset=3&sort_by=username&order=asc", headers=headers)
        assert response2.status_code == 200
        page2 = response2.json()
        
        # Pages should have different users
        page1_usernames = {user["username"] for user in page1}
        page2_usernames = {user["username"] for user in page2}
        assert len(page1_usernames & page2_usernames) == 0  # No overlap
    
    def test_pagination_with_filters(self):
        """Test pagination combined with filters"""
        # Create admin user
        admin_data = {"username": "admin", "email": "admin@example.com", "password": "pass", "role": UserRole.ADMIN.value}
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create 10 manager users
        for i in range(10):
            user_data = {
                "username": f"manager{i:02d}",
                "email": f"manager{i}@example.com",
                "password": "pass",
                "role": UserRole.MANAGER.value
            }
            response = client.post("/register", json=user_data)
            assert response.status_code == 200
        
        # Get first page of managers
        response = client.get(f"/users?role={UserRole.MANAGER.value}&limit=5&offset=0", headers=headers)
        assert response.status_code == 200
        managers = response.json()
        assert len(managers) == 5
        assert all(user["role"] == UserRole.MANAGER.value for user in managers)


class TestSorting:
    """Test sorting functionality"""
    
    def test_sort_by_username_asc(self):
        """Test sorting users by username (ascending)"""
        # Create admin user
        admin_data = {"username": "admin", "email": "admin@example.com", "password": "pass", "role": UserRole.ADMIN.value}
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create users with specific usernames
        usernames = ["charlie", "alice", "bob"]
        for username in usernames:
            user_data = {"username": username, "email": f"{username}@example.com", "password": "pass"}
            response = client.post("/register", json=user_data)
            assert response.status_code == 200
        
        # Get users sorted by username (asc)
        response = client.get("/users?sort_by=username&order=asc", headers=headers)
        assert response.status_code == 200
        users = response.json()
        
        # Check that users are sorted
        user_usernames = [user["username"] for user in users]
        assert user_usernames == sorted(user_usernames)
    
    def test_sort_by_username_desc(self):
        """Test sorting users by username (descending)"""
        # Create admin user
        admin_data = {"username": "admin", "email": "admin@example.com", "password": "pass", "role": UserRole.ADMIN.value}
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create users with specific usernames
        usernames = ["charlie", "alice", "bob"]
        for username in usernames:
            user_data = {"username": username, "email": f"{username}@example.com", "password": "pass"}
            response = client.post("/register", json=user_data)
            assert response.status_code == 200
        
        # Get users sorted by username (desc)
        response = client.get("/users?sort_by=username&order=desc", headers=headers)
        assert response.status_code == 200
        users = response.json()
        
        # Check that users are sorted in reverse
        user_usernames = [user["username"] for user in users]
        assert user_usernames == sorted(user_usernames, reverse=True)
    
    def test_sort_by_email(self):
        """Test sorting users by email"""
        # Create admin user
        admin_data = {"username": "admin", "email": "admin@example.com", "password": "pass", "role": UserRole.ADMIN.value}
        response = client.post("/register", json=admin_data)
        admin_token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # Create users
        users_data = [
            {"username": "user1", "email": "c@example.com", "password": "pass1"},
            {"username": "user2", "email": "a@example.com", "password": "pass2"},
            {"username": "user3", "email": "b@example.com", "password": "pass3"}
        ]
        
        for user in users_data:
            response = client.post("/register", json=user)
            assert response.status_code == 200
        
        # Get users sorted by email
        response = client.get("/users?sort_by=email&order=asc", headers=headers)
        assert response.status_code == 200
        users = response.json()
        
        # Check that users are sorted by email
        user_emails = [user["email"] for user in users]
        assert user_emails == sorted(user_emails)


# Run all tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
