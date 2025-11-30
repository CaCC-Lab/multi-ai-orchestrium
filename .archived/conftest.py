"""
Pytest configuration for user management tests
"""

import pytest
from src.api.auth import users_db

@pytest.fixture(autouse=True)
def reset_users_db():
    """Auto-used fixture to reset users_db before each test"""
    users_db.clear()
    yield  # This is where the test runs
    users_db.clear()  # Cleanup after test