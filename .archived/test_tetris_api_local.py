
import pytest
from fastapi.testclient import TestClient
from tetris_server import app, init_db
import os

# Setup Test Client
client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Eva Tetris API is running"}

def test_submit_score():
    # Ensure DB is initialized
    init_db()
    
    response = client.post(
        "/tetris/scores",
        json={"username": "test_user", "score": 1000, "lines": 10, "level": 2},
        headers={"Authorization": "Bearer dummy_token"}
    )
    assert response.status_code == 201
    assert response.json() == {"message": "Score submitted successfully"}

def test_get_leaderboard():
    # First submit a score
    client.post(
        "/tetris/scores",
        json={"username": "winner", "score": 9999, "lines": 40, "level": 10}
    )
    
    response = client.get("/tetris/scores")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert data[0]["username"] == "winner"
    assert data[0]["score"] == 9999

if __name__ == "__main__":
    # Manual run if pytest not available
    try:
        test_read_main()
        test_submit_score()
        test_get_leaderboard()
        print("All tests passed!")
    except AssertionError as e:
        print(f"Test failed: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")
