#!/usr/bin/env python3
"""
Tetris API Server - Backend for Eva Tetris
Implements the score submission and leaderboard endpoints.
"""

import sqlite3
import time
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel
import uvicorn
import os

# Application Configuration
DB_PATH = os.path.join(os.path.dirname(__file__), "tetris_scores.db")
app = FastAPI(title="Eva Tetris API", version="1.0.0")

# Database Setup
def init_db():
    """Initialize the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            score INTEGER NOT NULL,
            lines INTEGER NOT NULL,
            level INTEGER NOT NULL,
            timestamp REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Models
class ScoreSubmission(BaseModel):
    username: str
    score: int
    lines: int
    level: int

class ScoreResponse(BaseModel):
    username: str
    score: int
    lines: int
    level: int
    timestamp: float

# Dependencies
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

# Endpoints
@app.on_event("startup")
async def startup_event():
    init_db()

@app.get("/")
async def root():
    return {"message": "Eva Tetris API is running"}

@app.post("/tetris/scores", status_code=201)
async def submit_score(score: ScoreSubmission, authorization: Optional[str] = Header(None)):
    """Submit a new score."""
    # Basic Token Check (Mock) - In real world, verify JWT here
    if not authorization:
        # For now, we allow open submission or check for dummy token if strict
        pass
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    timestamp = time.time()
    
    cursor.execute(
        "INSERT INTO scores (username, score, lines, level, timestamp) VALUES (?, ?, ?, ?, ?)",
        (score.username, score.score, score.lines, score.level, timestamp)
    )
    conn.commit()
    conn.close()
    
    return {"message": "Score submitted successfully"}

@app.get("/tetris/scores", response_model=List[ScoreResponse])
async def get_leaderboard(limit: int = 10):
    """Get the top scores."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT username, score, lines, level, timestamp FROM scores ORDER BY score DESC LIMIT ?",
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    return [
        ScoreResponse(
            username=row["username"],
            score=row["score"],
            lines=row["lines"],
            level=row["level"],
            timestamp=row["timestamp"]
        ) for row in rows
    ]

if __name__ == "__main__":
    print(f"Starting Tetris API Server on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
