import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from src.api.auth import users_db, UserRole
from datetime import datetime
import json

client = TestClient(app)

@pytest.fixture
def setup_test_user():
    # Create a test user
    users_db.clear()  # Clear any existing users
    from src.api.auth import UserInDB, hash_password
    
    test_user = UserInDB(
        username="testuser",
        email="test@example.com",
        hashed_password=hash_password("testpassword"),
        role=UserRole.USER,
        created_at=datetime.utcnow(),
        disabled=False
    )
    users_db["testuser"] = test_user.dict()
    
    yield "testuser"
    
    # Cleanup
    users_db.clear()

def test_prototype_lifecycle(setup_test_user):
    """Test the full lifecycle of a prototype: create, get, list, update, delete"""
    
    # Login first to get token
    response = client.post(
        "/login",
        json={"username": "testuser", "password": "testpassword"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create a prototype
    create_data = {
        "name": "Test Prototype",
        "description": "A test prototype for feasibility testing",
        "config": {"param1": "value1", "param2": 42}
    }
    response = client.post("/prototypes/", json=create_data, headers=headers)
    assert response.status_code == 201
    prototype = response.json()
    assert prototype["name"] == "Test Prototype"
    assert prototype["description"] == "A test prototype for feasibility testing"
    assert prototype["config"]["param1"] == "value1"
    
    prototype_id = prototype["id"]
    
    # Get the prototype
    response = client.get(f"/prototypes/{prototype_id}", headers=headers)
    assert response.status_code == 200
    retrieved_prototype = response.json()
    assert retrieved_prototype["id"] == prototype_id
    assert retrieved_prototype["name"] == "Test Prototype"
    
    # List prototypes
    response = client.get("/prototypes/", headers=headers)
    assert response.status_code == 200
    prototypes = response.json()
    assert len(prototypes) >= 1
    assert any(p["id"] == prototype_id for p in prototypes)
    
    # Update the prototype
    update_data = {
        "name": "Updated Test Prototype",
        "status": "in_progress"
    }
    response = client.put(f"/prototypes/{prototype_id}", json=update_data, headers=headers)
    assert response.status_code == 200
    updated_prototype = response.json()
    assert updated_prototype["name"] == "Updated Test Prototype"
    assert updated_prototype["status"] == "in_progress"
    
    # Test experiment creation
    experiment_data = {
        "name": "Test Experiment",
        "parameters": {"var1": "test", "var2": 123}
    }
    response = client.post(f"/prototypes/{prototype_id}/experiments", json=experiment_data, headers=headers)
    assert response.status_code == 201
    experiment = response.json()
    assert experiment["name"] == "Test Experiment"
    assert experiment["prototype_id"] == prototype_id
    
    experiment_id = experiment["id"]
    
    # Get the experiment
    response = client.get(f"/experiments/{experiment_id}", headers=headers)
    assert response.status_code == 200
    retrieved_experiment = response.json()
    assert retrieved_experiment["id"] == experiment_id
    assert retrieved_experiment["name"] == "Test Experiment"
    
    # List experiments for the prototype
    response = client.get(f"/prototypes/{prototype_id}/experiments", headers=headers)
    assert response.status_code == 200
    experiments = response.json()
    assert len(experiments) == 1
    assert experiments[0]["id"] == experiment_id
    
    # Update experiment status
    status_update = {"status": "completed"}
    response = client.put(f"/experiments/{experiment_id}/status", json=status_update, headers=headers)
    assert response.status_code == 200
    updated_experiment = response.json()
    assert updated_experiment["status"] == "completed"
    
    # Create a result
    result_data = {
        "metrics": {
            "performance": {"latency": 0.5, "throughput": 100},
            "accuracy": {"precision": 0.85, "recall": 0.82}
        },
        "feasibility_score": 0.75,
        "notes": "Initial test results look promising"
    }
    response = client.post(f"/experiments/{experiment_id}/results", json=result_data, headers=headers)
    assert response.status_code == 201
    result = response.json()
    assert result["experiment_id"] == experiment_id
    assert result["feasibility_score"] == 0.75
    assert result["notes"] == "Initial test results look promising"
    
    result_id = result["id"]
    
    # Get the result
    response = client.get(f"/results/{result_id}", headers=headers)
    assert response.status_code == 200
    retrieved_result = response.json()
    assert retrieved_result["id"] == result_id
    assert retrieved_result["feasibility_score"] == 0.75
    
    # List results for the experiment
    response = client.get(f"/experiments/{experiment_id}/results", headers=headers)
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["id"] == result_id
    
    # Get feasibility report
    response = client.get(f"/prototypes/{prototype_id}/feasibility-report", headers=headers)
    assert response.status_code == 200
    report = response.json()
    assert report["prototype_id"] == prototype_id
    assert report["overall_feasibility_score"] == 0.75  # Based on our single result
    assert report["experiment_count"] == 1
    assert report["successful_experiments"] == 1  # Since our score > 0.5
    
    # Delete the prototype (only admin can do this, so this test expects 401 or 403)
    # response = client.delete(f"/prototypes/{prototype_id}", headers=headers)
    # This would fail without admin permissions, so we're not testing it here


def test_prototype_filtering(setup_test_user):
    """Test prototype filtering functionality"""
    
    # Login first to get token
    response = client.post(
        "/login",
        json={"username": "testuser", "password": "testpassword"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create multiple prototypes with different statuses
    response = client.post("/prototypes/", json={
        "name": "Prototype 1",
        "description": "First test prototype",
        "config": {}
    }, headers=headers)
    assert response.status_code == 201
    proto1 = response.json()
    
    response = client.post("/prototypes/", json={
        "name": "Prototype 2", 
        "description": "Second test prototype (in progress)",
        "status": "in_progress",
        "config": {}
    }, headers=headers)
    assert response.status_code == 201
    proto2 = response.json()
    
    # Test filtering by status
    response = client.get("/prototypes/?status=in_progress", headers=headers)
    assert response.status_code == 200
    in_progress_prototypes = response.json()
    assert len(in_progress_prototypes) == 1
    assert in_progress_prototypes[0]["status"] == "in_progress"
    
    # List all prototypes
    response = client.get("/prototypes/", headers=headers)
    assert response.status_code == 200
    all_prototypes = response.json()
    assert len(all_prototypes) >= 2


def test_unauthorized_access():
    """Test that unauthorized access is properly blocked"""
    
    # Try to access without authentication
    response = client.get("/prototypes/")
    assert response.status_code == 401  # Unauthorized
    
    # Try to create without authentication
    response = client.post("/prototypes/", json={
        "name": "Unauthorized Prototype",
        "description": "Should not be created"
    })
    assert response.status_code == 401  # Unauthorized