#!/usr/bin/env python3
"""
Test script for user authentication API
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_register_user():
    """Test user registration"""
    print("Testing user registration...")

    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "securepassword123"
    }

    try:
        response = requests.post(f"{BASE_URL}/register", json=user_data)
        print(f"Registration status: {response.status_code}")
        print(f"Response: {response.json()}")

        if response.status_code == 200:
            print("✓ User registration successful")
            return response.json()["access_token"]
        else:
            print(f"✗ User registration failed: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Error during registration: {str(e)}")
        return None

def test_login_user():
    """Test user login"""
    print("\nTesting user login...")

    login_data = {
        "username": "testuser",
        "password": "securepassword123"
    }

    try:
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        print(f"Login status: {response.status_code}")
        print(f"Response: {response.json()}")

        if response.status_code == 200:
            print("✓ User login successful")
            return response.json()["access_token"]
        else:
            print(f"✗ User login failed: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Error during login: {str(e)}")
        return None

def test_protected_route_with_jwt(token):
    """Test accessing protected route with JWT token"""
    print("\nTesting protected route with JWT token...")
    
    if not token:
        print("✗ No token provided for JWT test")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/users/me", headers=headers)
        print(f"Protected route status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            print("✓ JWT protected route access successful")
        else:
            print(f"✗ JWT protected route access failed: {response.text}")
    except Exception as e:
        print(f"✗ Error accessing protected route: {str(e)}")

def test_protected_route_with_api_key():
    """Test accessing protected route with API key"""
    print("\nTesting protected route with API key...")
    
    headers = {"Authorization": "Bearer dev-secret-key"}
    
    try:
        response = requests.get(f"{BASE_URL}/protected", headers=headers)
        print(f"API Key protected route status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            print("✓ API key protected route access successful")
        else:
            print(f"✗ API key protected route access failed: {response.text}")
    except Exception as e:
        print(f"✗ Error accessing API key protected route: {str(e)}")

def test_dashboard_access(token):
    """Test accessing dashboard with JWT token"""
    print("\nTesting dashboard access with JWT token...")
    
    if not token:
        print("✗ No token provided for dashboard test")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/dashboard", headers=headers)
        print(f"Dashboard access status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            print("✓ Dashboard access successful")
        else:
            print(f"✗ Dashboard access failed: {response.text}")
    except Exception as e:
        print(f"✗ Error accessing dashboard: {str(e)}")

def main():
    """Main test function"""
    print("Starting user authentication API tests...\n")
    
    # Test registration
    token1 = test_register_user()
    
    # Test login
    token2 = test_login_user()
    
    # Use the login token for subsequent tests
    access_token = token2 if token2 else token1
    
    # Test JWT protected routes
    test_protected_route_with_jwt(access_token)
    
    # Test dashboard access
    test_dashboard_access(access_token)
    
    # Test API key protected route
    test_protected_route_with_api_key()
    
    print("\nTests completed!")

if __name__ == "__main__":
    main()