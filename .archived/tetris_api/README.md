# Tetris API for Eva Tetris Game

This document explains the Tetris API that integrates with the Eva Tetris game (`examples/eva_tetris.py`).

## Overview

The Tetris API is implemented as part of the Multi-AI Orchestrium project and provides endpoints for:
- Submitting game scores
- Retrieving leaderboards
- Managing user-specific scores
- Accessing game statistics

## API Endpoints

### Authentication
All endpoints require JWT authentication. Register a user to obtain an access token.

### Register User
```
POST /register
```
Register a new user and receive an access token.

### Submit Score
```
POST /tetris/scores
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "username": "player_name",
  "score": 1500,
  "lines": 25,
  "level": 5
}
```
Submit a new score for a user. The username must match the authenticated user.

### Get Leaderboard
```
GET /tetris/scores?limit=10&offset=0
Authorization: Bearer <access_token>
```
Get the top scores. The `limit` and `offset` parameters control pagination.

### Get User Scores
```
GET /tetris/scores/me?limit=10&offset=0
Authorization: Bearer <access_token>
```
Get scores for the authenticated user.

### Get Game Statistics
```
GET /tetris/stats
Authorization: Bearer <access_token>
```
Get overall game statistics and user-specific stats.

## Integration with Eva Tetris Game

The `NetworkManager` class in `examples/eva_tetris.py` is already configured to work with this API:

- Base URL: `http://localhost:8000`
- Token: `"dummy_token_for_demo"` (for testing purposes)

In a production environment, you would:
1. Register users via the `/register` endpoint
2. Authenticate users via the `/login` endpoint
3. Use the returned JWT token for API calls

## Database

The API uses SQLite to store scores persistently in `tetris_scores.db`.

## Running the API

The Tetris API is part of the main Multi-AI Orchestrium API server. To run:

```bash
cd /home/ryu/projects/multi-ai-orchestrium
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

## Testing

Run the integration test to verify the API works correctly:

```bash
cd /home/ryu/projects/multi-ai-orchestrium/examples
python3 test_tetris_api_integration.py
```