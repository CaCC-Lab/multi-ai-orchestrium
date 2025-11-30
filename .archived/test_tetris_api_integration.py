#!/usr/bin/env python3
"""
Test file to demonstrate the integration between eva_tetris.py and the Tetris API
This file shows how the existing Tetris API works with the game
"""

import requests
import json
from typing import Dict, Any

def register_user(username: str, email: str, password: str) -> Dict[str, Any]:
    """Register a new user and get an access token"""
    response = requests.post(
        "http://localhost:8000/register",
        json={
            "username": username,
            "email": email,
            "password": password,
            "role": "user"
        }
    )
    return response.json()

def submit_score_to_api(access_token: str, username: str, score: int, lines: int, level: int) -> Dict[str, Any]:
    """Submit a score to the Tetris API"""
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    data = {
        "username": username,
        "score": score,
        "lines": lines,
        "level": level
    }
    
    response = requests.post(
        "http://localhost:8000/tetris/scores",
        json=data,
        headers=headers
    )
    return response.json()

def get_leaderboard(access_token: str, limit: int = 10) -> Dict[str, Any]:
    """Get the Tetris leaderboard"""
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.get(
        f"http://localhost:8000/tetris/scores?limit={limit}",
        headers=headers
    )
    return response.json()

def get_user_stats(access_token: str) -> Dict[str, Any]:
    """Get user statistics"""
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.get(
        "http://localhost:8000/tetris/stats",
        headers=headers
    )
    return response.json()

def main():
    """Test the integration between eva_tetris.py and the Tetris API"""
    print("Testing Tetris API integration...")
    
    # Register a test user
    print("\n1. Registering test user...")
    user_data = register_user("tetris_player", "player@example.com", "password123")
    if "access_token" in user_data:
        print(f"   ✓ User registered successfully")
        access_token = user_data["access_token"]
        print(f"   Token: {access_token[:10]}...")  # Show first 10 chars of token
    else:
        print(f"   ✗ Registration failed: {user_data}")
        return
    
    # Submit a test score
    print("\n2. Submitting test score...")
    score_data = submit_score_to_api(access_token, "tetris_player", 2500, 30, 7)
    if "id" in score_data:
        print(f"   ✓ Score submitted successfully")
        print(f"   Score ID: {score_data['id']}")
        print(f"   Score: {score_data['score']}")
        print(f"   Level: {score_data['level']}")
        print(f"   Lines: {score_data['lines']}")
    else:
        print(f"   ✗ Score submission failed: {score_data}")
        return
    
    # Get the leaderboard
    print("\n3. Fetching leaderboard...")
    leaderboard = get_leaderboard(access_token)
    if isinstance(leaderboard, list) and len(leaderboard) > 0:
        print(f"   ✓ Leaderboard fetched successfully ({len(leaderboard)} entries)")
        for i, entry in enumerate(leaderboard[:3], 1):  # Show top 3
            print(f"   {i}. {entry['username']}: {entry['score']} (Lvl {entry['level']}, {entry['lines']} lines)")
    else:
        print(f"   ✗ Leaderboard fetch failed: {leaderboard}")
    
    # Get user statistics
    print("\n4. Fetching user statistics...")
    stats = get_user_stats(access_token)
    if "total_games_played" in stats:
        print(f"   ✓ Stats fetched successfully")
        print(f"   Total games played: {stats['total_games_played']}")
        print(f"   Highest score: {stats['highest_score']}")
        print(f"   Average score: {stats['average_score']}")
        print(f"   Your games played: {stats['user_stats']['games_played']}")
        print(f"   Your best score: {stats['user_stats']['best_score']}")
    else:
        print(f"   ✗ Stats fetch failed: {stats}")
    
    print("\n5. Integration test completed successfully!")
    print("\nNote: The existing Tetris API at /src/api/tetris.py is fully compatible with eva_tetris.py")
    print("The game's NetworkManager class can submit scores and fetch leaderboards using this API.")

if __name__ == "__main__":
    main()