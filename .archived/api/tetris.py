"""
Tetris API Endpoints for Multi-AI Orchestrium
Authors: Claude (Architecture), Gemini (Research), Amp (Project Planning)
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import List
from datetime import datetime
from src.api.auth import get_current_user, UserResponse
import sqlite3
from contextlib import contextmanager

# Router setup
router = APIRouter(prefix="/tetris", tags=["tetris"])

# Database setup
DATABASE_PATH = "tetris_scores.db"

def init_database():
    """Initialize the SQLite database and create scores table if it doesn't exist."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                score INTEGER NOT NULL,
                level INTEGER NOT NULL,
                lines INTEGER NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

# Initialize the database when the module is imported
init_database()

class ScoreCreate(BaseModel):
    """Request model for score submission."""
    username: str
    score: int
    lines: int
    level: int


class ScoreResponse(BaseModel):
    """Response model for score data."""
    id: int
    username: str
    score: int
    level: int
    lines: int
    timestamp: datetime


@router.post("/scores", response_model=ScoreResponse, status_code=201)
async def submit_score(
    score_data: ScoreCreate,
    current_user: UserResponse = Depends(get_current_user)
):
    """
    Submit a new score for a user.
    
    Requires authentication. Validates that score is non-negative.
    The current authenticated user must match the username in the request.
    """
    # Basic validation
    if score_data.score < 0:
        raise HTTPException(status_code=400, detail="Score must be non-negative")
    if score_data.level < 1:
        raise HTTPException(status_code=400, detail="Level must be at least 1")
    if score_data.lines < 0:
        raise HTTPException(status_code=400, detail="Lines cleared must be non-negative")
    
    # Verify that the current user matches the username in the request
    if current_user.username != score_data.username:
        raise HTTPException(
            status_code=403, 
            detail="Cannot submit scores for other users"
        )
    
    # Store score in database
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO scores (username, score, level, lines, timestamp)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """,
            (score_data.username, score_data.score, score_data.level, score_data.lines)
        )
        score_id = cursor.lastrowid
        conn.commit()
        
        # Retrieve the inserted record to return
        cursor.execute(
            """
            SELECT id, username, score, level, lines, timestamp
            FROM scores
            WHERE id = ?
            """,
            (score_id,)
        )
        record = cursor.fetchone()
    
    if record:
        return ScoreResponse(
            id=record[0],
            username=record[1],
            score=record[2],
            level=record[3],
            lines=record[4],
            timestamp=datetime.fromisoformat(record[5])
        )
    
    raise HTTPException(status_code=500, detail="Failed to create score record")


@router.get("/scores", response_model=List[ScoreResponse])
async def get_leaderboard(
    limit: int = Query(10, ge=1, le=100, description="Number of top scores to return"),
    offset: int = Query(0, ge=0, description="Number of scores to skip"),
    current_user: UserResponse = Depends(get_current_user)
):
    """
    Get leaderboard with top scores.
    
    Requires authentication. Returns scores sorted by score in descending order.
    """
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, username, score, level, lines, timestamp
            FROM scores
            ORDER BY score DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset)
        )
        records = cursor.fetchall()
    
    scores = []
    for record in records:
        scores.append(
            ScoreResponse(
                id=record[0],
                username=record[1],
                score=record[2],
                level=record[3],
                lines=record[4],
                timestamp=datetime.fromisoformat(record[5])
            )
        )
    
    return scores


@router.get("/scores/me", response_model=List[ScoreResponse])
async def get_user_scores(
    current_user: UserResponse = Depends(get_current_user),
    limit: int = Query(10, ge=1, le=100, description="Number of scores to return"),
    offset: int = Query(0, ge=0, description="Number of scores to skip")
):
    """
    Get scores for the current authenticated user.
    
    Requires authentication. Returns the user's scores sorted by score in descending order.
    """
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, username, score, level, lines, timestamp
            FROM scores
            WHERE username = ?
            ORDER BY score DESC
            LIMIT ? OFFSET ?
            """,
            (current_user.username, limit, offset)
        )
        records = cursor.fetchall()
    
    scores = []
    for record in records:
        scores.append(
            ScoreResponse(
                id=record[0],
                username=record[1],
                score=record[2],
                level=record[3],
                lines=record[4],
                timestamp=datetime.fromisoformat(record[5])
            )
        )
    
    return scores


@router.get("/stats", response_model=dict)
async def get_tetris_stats(current_user: UserResponse = Depends(get_current_user)):
    """
    Get overall Tetris game statistics.
    
    Requires authentication. Returns various game statistics like total games played,
    highest score, etc.
    """
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        
        # Total number of scores submitted
        cursor.execute("SELECT COUNT(*) FROM scores")
        total_scores = cursor.fetchone()[0]
        
        # Highest score
        cursor.execute("SELECT MAX(score) FROM scores")
        highest_score = cursor.fetchone()[0]
        
        # User with highest score
        cursor.execute("SELECT username FROM scores WHERE score = (SELECT MAX(score) FROM scores) LIMIT 1")
        highest_scorer = cursor.fetchone()
        
        # Total lines cleared
        cursor.execute("SELECT SUM(lines) FROM scores")
        total_lines = cursor.fetchone()[0] or 0
        
        # Average score
        cursor.execute("SELECT AVG(score) FROM scores")
        avg_score = cursor.fetchone()[0]
        
        stats = {
            "total_games_played": total_scores,
            "highest_score": highest_score or 0,
            "highest_scorer": highest_scorer[0] if highest_scorer else None,
            "total_lines_cleared": total_lines,
            "average_score": round(avg_score, 2) if avg_score else 0
        }
        
        # User-specific stats
        cursor.execute("SELECT COUNT(*) FROM scores WHERE username = ?", (current_user.username,))
        user_total_games = cursor.fetchone()[0]
        
        cursor.execute("SELECT MAX(score) FROM scores WHERE username = ?", (current_user.username,))
        user_best_score = cursor.fetchone()[0]
        
        stats["user_stats"] = {
            "games_played": user_total_games,
            "best_score": user_best_score or 0
        }
    
    return stats