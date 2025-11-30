#!/usr/bin/env python3
"""
Simple Tetris API Server
This server provides endpoints for the Eva Tetris game to submit scores and retrieve leaderboards.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models
class ScoreSubmission(BaseModel):
    username: str
    score: int
    lines: int
    level: int


class ScoreResponse(BaseModel):
    id: int
    username: str
    score: int
    lines: int
    level: int
    timestamp: str


class HealthResponse(BaseModel):
    status: str
    timestamp: str
    uptime: str


# FastAPI app
app = FastAPI(
    title="Eva Tetris API",
    description="Simple API for Eva Tetris game scores",
    version="1.0.0"
)

# Database setup
DB_PATH = os.path.join(os.path.dirname(__file__), "tetris_scores.db")


def init_db():
    """Initialize the SQLite database with scores table"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create scores table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            score INTEGER NOT NULL,
            lines INTEGER NOT NULL,
            level INTEGER NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    
    # Create index on score for faster leaderboard queries
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_score ON scores (score DESC)')
    
    conn.commit()
    conn.close()
    logger.info(f"Database initialized at {DB_PATH}")


@app.on_event("startup")
def startup_event():
    """Initialize database on startup"""
    init_db()


@app.get("/health", response_model=HealthResponse)
def health_check():
    """Health check endpoint for the API"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": "running"
    }


@app.post("/tetris/scores", response_model=ScoreResponse, status_code=status.HTTP_201_CREATED)
def submit_score(score_data: ScoreSubmission):
    """Submit a new score to the leaderboard"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Insert the new score
        cursor.execute('''
            INSERT INTO scores (username, score, lines, level, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            score_data.username,
            score_data.score,
            score_data.lines,
            score_data.level,
            datetime.utcnow().isoformat()
        ))
        
        # Get the ID of the inserted record
        score_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Return the created score
        return ScoreResponse(
            id=score_id,
            username=score_data.username,
            score=score_data.score,
            lines=score_data.lines,
            level=score_data.level,
            timestamp=datetime.utcnow().isoformat()
        )
    except Exception as e:
        logger.error(f"Error submitting score: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit score"
        )


@app.get("/tetris/scores", response_model=List[ScoreResponse])
def get_leaderboard(limit: int = 10):
    """Get the top scores from the leaderboard"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Query the top scores, ordered by score descending
        cursor.execute('''
            SELECT id, username, score, lines, level, timestamp
            FROM scores
            ORDER BY score DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        # Convert to response models
        scores = [
            ScoreResponse(
                id=row[0],
                username=row[1],
                score=row[2],
                lines=row[3],
                level=row[4],
                timestamp=row[5]
            )
            for row in rows
        ]
        
        return scores
    except Exception as e:
        logger.error(f"Error fetching leaderboard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch leaderboard"
        )


if __name__ == "__main__":
    import uvicorn
    # Initialize database on startup
    init_db()
    # Run the server
    uvicorn.run(app, host="0.0.0.0", port=8000)