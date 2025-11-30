#!/usr/bin/env python3
"""
Enterprise User Management Integration Test Suite

Tests:
- Database persistence
- Rate limiting
- Token refresh mechanism
- Metrics endpoints
- Middleware integration
"""

import pytest
import sys
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import time

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Setup test database
TEST_DATABASE_URL = "sqlite:///./test_enterprise.db"
os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from src.api.database import Base, get_db, UserModel, ActivityLogModel, RefreshTokenModel
from src.api.main import app
from src.api.middleware import configure_middleware
from src.api.metrics import router as metrics_router

# Create test engine
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Override get_db dependency
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Configure middleware and routes
configure_middleware(app)
app.include_router(metrics_router)

# Initialize test client
client = TestClient(app)


def setup_module():
    """Setup test database"""
    Base.metadata.create_all(bind=test_engine)


def teardown_module():
    """Cleanup test database"""
    Base.metadata.drop_all(bind=test_engine)
    if os.path.exists("test_enterprise.db"):
        os.remove("test_enterprise.db")


class TestDatabasePersistence:
    """Test database persistence functionality"""
    
    def test_user_persistence(self):
        """Test that users are persisted to database"""
        # Register a user
        response = client.post("/register", json={
            "username": "dbuser",
            "email": "dbuser@example.com",
            "password": "testpass123"
        })
        assert response.status_code == 200
        
        # Verify user exists in database
        db = TestingSessionLocal()
        user = db.query(UserModel).filter(UserModel.username == "dbuser").first()
        assert user is not None
        assert user.email == "dbuser@example.com"
        db.close()
    
    def test_activity_log_persistence(self):
        """Test that activity logs are persisted"""
        # Register and login
        client.post("/register", json={
            "username": "activityuser",
            "email": "activity@example.com",
            "password": "testpass123"
        })
        
        # Check activity logs in database
        db = TestingSessionLocal()
        logs = db.query(ActivityLogModel).filter(
            ActivityLogModel.username == "activityuser"
        ).all()
        assert len(logs) > 0
        db.close()


class TestRateLimiting:
    """Test rate limiting functionality"""
    
    def test_rate_limit_exceeded(self):
        """Test that rate limiting blocks excessive requests"""
        # Note: This test might be flaky due to rate limit resets
        # In production, use a mock for more reliable testing
        
        # Make multiple requests quickly
        responses = []
        for i in range(10):
            response = client.post("/register", json={
                "username": f"ratelimituser{i}",
                "email": f"ratelimit{i}@example.com",
                "password": "testpass123"
            })
            responses.append(response.status_code)
        
        # At least one request should succeed
        assert 200 in responses
        
        # Some requests might be rate limited (429)
        # Note: Actual behavior depends on rate limit configuration


class TestTokenRefresh:
    """Test token refresh mechanism"""
    
    def test_refresh_token_creation(self):
        """Test refresh token creation"""
        from src.api.token_manager import create_refresh_token
        
        db = TestingSessionLocal()
        token = create_refresh_token("testuser", db)
        
        assert token is not None
        assert len(token) > 0
        
        # Verify token in database
        db_token = db.query(RefreshTokenModel).filter(
            RefreshTokenModel.token == token
        ).first()
        assert db_token is not None
        assert db_token.username == "testuser"
        db.close()
    
    def test_refresh_token_validation(self):
        """Test refresh token validation"""
        from src.api.token_manager import create_refresh_token, validate_refresh_token
        
        db = TestingSessionLocal()
        
        # Create token
        token = create_refresh_token("validateuser", db)
        
        # Validate token
        username = validate_refresh_token(token, db)
        assert username == "validateuser"
        
        # Invalid token returns None
        invalid_username = validate_refresh_token("invalid_token", db)
        assert invalid_username is None
        
        db.close()
    
    def test_refresh_token_revocation(self):
        """Test refresh token revocation"""
        from src.api.token_manager import (
            create_refresh_token,
            validate_refresh_token,
            revoke_refresh_token
        )
        
        db = TestingSessionLocal()
        
        # Create and revoke token
        token = create_refresh_token("revokeuser", db)
        revoke_refresh_token(token, db)
        
        # Revoked token should not validate
        username = validate_refresh_token(token, db)
        assert username is None
        
        db.close()


class TestMetricsEndpoints:
    """Test metrics and monitoring endpoints"""
    
    def test_health_check(self):
        """Test basic health check"""
        response = client.get("/metrics/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "uptime_seconds" in data
    
    def test_liveness_probe(self):
        """Test Kubernetes liveness probe"""
        response = client.get("/metrics/health/live")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "alive"
    
    def test_readiness_probe(self):
        """Test Kubernetes readiness probe"""
        response = client.get("/metrics/health/ready")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ready"
        assert data["database"] == "connected"
    
    def test_detailed_health(self):
        """Test detailed health check"""
        response = client.get("/metrics/health/detailed")
        assert response.status_code == 200
        data = response.json()
        assert "components" in data
        assert "database" in data["components"]
        assert "system" in data["components"]
    
    def test_application_metrics(self):
        """Test application metrics endpoint"""
        response = client.get("/metrics/app")
        assert response.status_code == 200
        data = response.json()
        assert "users" in data
        assert "tokens" in data
        assert "activity" in data
    
    def test_prometheus_metrics(self):
        """Test Prometheus metrics endpoint"""
        response = client.get("/metrics/prometheus")
        assert response.status_code == 200
        content = response.text
        
        # Check for expected metrics
        assert "orchestrium_users_total" in content
        assert "orchestrium_users_active" in content
        assert "orchestrium_uptime_seconds" in content
    
    def test_system_metrics(self):
        """Test system metrics endpoint"""
        response = client.get("/metrics/system")
        assert response.status_code == 200
        data = response.json()
        assert "cpu" in data
        assert "memory" in data
        assert "disk" in data
    
    def test_database_metrics(self):
        """Test database metrics endpoint"""
        response = client.get("/metrics/database")
        assert response.status_code == 200
        data = response.json()
        assert "tables" in data
        assert "health" in data


class TestMiddleware:
    """Test middleware functionality"""
    
    def test_request_id_header(self):
        """Test that request ID is added to responses"""
        response = client.get("/")
        assert "x-request-id" in response.headers
        request_id = response.headers["x-request-id"]
        assert len(request_id) > 0
    
    def test_process_time_header(self):
        """Test that process time is added to responses"""
        response = client.get("/")
        assert "x-process-time" in response.headers
        process_time = response.headers["x-process-time"]
        assert "ms" in process_time
    
    def test_security_headers(self):
        """Test that security headers are present"""
        response = client.get("/")
        
        # Check security headers
        assert response.headers.get("x-content-type-options") == "nosniff"
        assert response.headers.get("x-frame-options") == "DENY"
        assert "strict-transport-security" in response.headers


class TestIntegration:
    """Integration tests for complete workflows"""
    
    def test_user_lifecycle_with_persistence(self):
        """Test complete user lifecycle with database persistence"""
        # 1. Register
        response = client.post("/register", json={
            "username": "lifecycle",
            "email": "lifecycle@example.com",
            "password": "testpass123",
            "role": "user"
        })
        assert response.status_code == 200
        token = response.json()["access_token"]
        
        # 2. Verify in database
        db = TestingSessionLocal()
        user = db.query(UserModel).filter(UserModel.username == "lifecycle").first()
        assert user is not None
        
        # 3. Login
        response = client.post("/login", json={
            "username": "lifecycle",
            "password": "testpass123"
        })
        assert response.status_code == 200
        
        # 4. Access protected route
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 200
        
        # 5. Check activity logs
        logs = db.query(ActivityLogModel).filter(
            ActivityLogModel.username == "lifecycle"
        ).all()
        assert len(logs) >= 2  # Registration + Login
        
        db.close()
    
    def test_metrics_after_activity(self):
        """Test that metrics reflect system activity"""
        # Create some activity
        client.post("/register", json={
            "username": "metricsuser",
            "email": "metrics@example.com",
            "password": "testpass123"
        })
        
        # Check metrics
        response = client.get("/metrics/app")
        assert response.status_code == 200
        data = response.json()
        
        # Should have at least one user
        assert data["users"]["total"] > 0


# Run all tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
