"""
Example client for the Tetris API
Shows how the eva_tetris.py game can interact with the API
"""

import requests
from typing import Dict, List, Optional

class TetrisAPIClient:
    """A simple client to interact with the Tetris API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.access_token: Optional[str] = None
    
    def register_user(self, username: str, email: str, password: str) -> bool:
        """Register a new user"""
        try:
            response = requests.post(
                f"{self.base_url}/register",
                json={
                    "username": username,
                    "email": email,
                    "password": password,
                    "role": "user"
                }
            )
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                return True
        except Exception as e:
            print(f"Registration error: {e}")
        return False
    
    def login_user(self, username: str, password: str) -> bool:
        """Login a user"""
        try:
            response = requests.post(
                f"{self.base_url}/login",
                json={
                    "username": username,
                    "password": password
                }
            )
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get("access_token")
                return True
        except Exception as e:
            print(f"Login error: {e}")
        return False
    
    def submit_score(self, username: str, score: int, lines: int, level: int) -> bool:
        """Submit a score to the API"""
        if not self.access_token:
            print("No access token available. Please register or login first.")
            return False
            
        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            data = {
                "username": username,
                "score": score,
                "lines": lines,
                "level": level
            }
            
            response = requests.post(
                f"{self.base_url}/tetris/scores",
                json=data,
                headers=headers
            )
            
            if response.status_code == 201:
                print(f"Score {score} submitted successfully for {username}")
                return True
            else:
                print(f"Failed to submit score: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Error submitting score: {e}")
        
        return False
    
    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get the leaderboard"""
        if not self.access_token:
            print("No access token available. Please register or login first.")
            return []
            
        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(
                f"{self.base_url}/tetris/scores?limit={limit}",
                headers=headers
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Failed to fetch leaderboard: {response.status_code}")
        except Exception as e:
            print(f"Error fetching leaderboard: {e}")
        
        return []

# Example usage
if __name__ == "__main__":
    client = TetrisAPIClient()
    
    # Register a test user
    if client.register_user("test_player", "test@example.com", "password123"):
        print("User registered successfully!")
        
        # Submit a sample score
        if client.submit_score("test_player", 1200, 15, 3):
            print("Score submitted successfully!")
        
        # Get the leaderboard
        leaderboard = client.get_leaderboard(5)
        if leaderboard:
            print("\nTop scores:")
            for i, score in enumerate(leaderboard, 1):
                print(f"{i}. {score['username']}: {score['score']} (Level {score['level']})")
    else:
        print("Failed to register user!")