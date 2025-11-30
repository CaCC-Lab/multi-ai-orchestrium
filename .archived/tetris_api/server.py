#!/usr/bin/env python3
"""
Simple Tetris API Server
This server provides endpoints for the Eva Tetris game to submit scores and fetch leaderboards.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import time

# Initialize FastAPI app
app = FastAPI(title="Eva Tetris API", version="1.0.0")

# Security scheme for Bearer token
security = HTTPBearer()

# In-memory storage for scores (in production, use a database)
scores_db = []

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

# Authentication validation (for demo purposes, accept any non-empty token)
def validate_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    token = credentials.credentials
    # In a real implementation, validate against a database or other secure store
    if not token or token != "dummy_token_for_demo":  # Match the token in eva_tetris.py
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token

@app.get("/")
def read_root():
    """Health check endpoint"""
    return {"message": "Eva Tetris API is running", "status": "ok"}

@app.post("/tetris/scores", status_code=201)
def submit_score(
    score_data: ScoreSubmission,
    token: str = Depends(validate_token)
):
    """
    Submit a score to the leaderboard
    """
    try:
        # Create score record with timestamp
        score_record = ScoreResponse(
            username=score_data.username,
            score=score_data.score,
            lines=score_data.lines,
            level=score_data.level,
            timestamp=time.time()
        )
        
        # Add to in-memory database
        scores_db.append(score_record)
        
        # Sort scores by score in descending order (highest first)
        scores_db.sort(key=lambda x: x.score, reverse=True)
        
        # Keep only top 100 scores to prevent memory issues
        if len(scores_db) > 100:
            scores_db[:] = scores_db[:100]
        
        return {
            "message": "Score submitted successfully",
            "score_id": len(scores_db)  # Simple ID based on position
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error submitting score: {str(e)}"
        )

@app.get("/tetris/scores", response_model=List[ScoreResponse])
def get_leaderboard(
    limit: int = 10
):
    """
    Get the top scores from the leaderboard
    No authentication required for this demo
    """
    try:
        # Return top N scores (or all if fewer exist)
        return scores_db[:min(limit, len(scores_db))]
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching leaderboard: {str(e)}"
        )

@app.delete("/tetris/scores")
def reset_scores(token: str = Depends(validate_token)):
    """
    Reset all scores (admin function for testing)
    """
    global scores_db
    scores_db.clear()
    return {"message": "All scores have been reset"}

if __name__ == "__main__":
    print("Starting Eva Tetris API server...")
    print("Visit http://localhost:8000/docs for API documentation")
    uvicorn.run(app, host="0.0.0.0", port=8000)