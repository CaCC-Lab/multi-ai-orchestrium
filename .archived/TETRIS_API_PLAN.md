# Tetris API Implementation Plan

**Project**: Eva Tetris API Integration
**Role**: PM (Amp)
**Date**: 2025-11-27
**Target File**: `examples/eva_tetris.py` & New API Server

## 1. Project Overview
The goal is to implement a functional backend API for the `eva_tetris.py` game, enabling score submission and leaderboard retrieval. Currently, the game client uses a mock implementation pointing to `localhost:8000` with dummy tokens. We will replace this with a real FastAPI service.

## 2. Implementation Plan

### Architecture
- **Framework**: FastAPI (leveraging existing project dependency).
- **Server**: Uvicorn.
- **Database**: SQLite (via `sqlite3` standard lib) for simplicity and persistence.
- **Authentication**: JWT (using `pyjwt`), compatible with `AUTH_API.md` standards.

### Components
1.  **Tetris API Server (`tetris_server.py`)**:
    - Standalone FastAPI app or integrated into main app.
    - Endpoints for scores and leaderboard.
2.  **Database Schema (`tetris_scores.db`)**:
    - Table `scores`: `id`, `username`, `score`, `lines`, `level`, `timestamp`, `platform`.
3.  **Client Update**:
    - Minor updates to `eva_tetris.py` if needed (e.g., error handling, config).

## 3. Task Priorities

| Priority | Task ID | Description | Dependencies |
|----------|---------|-------------|--------------|
| **P0**   | T-001   | **Setup FastAPI Server**: Create basic server structure with Uvicorn. | None |
| **P0**   | T-002   | **Implement Score Model**: Define Pydantic models for Score submission. | T-001 |
| **P0**   | T-003   | **Implement POST /tetris/scores**: Endpoint to save scores to SQLite. | T-002 |
| **P0**   | T-004   | **Implement GET /tetris/scores**: Endpoint to retrieve top N high scores. | T-003 |
| **P1**   | T-005   | **Integration Testing**: Verify `eva_tetris.py` works with the new server. | T-004 |
| **P2**   | T-006   | **Authentication**: Validate JWT tokens on API endpoints. | T-001 |
| **P3**   | T-007   | **Score Validation**: Sanity check (e.g., max score per level) to prevent cheating. | T-003 |

## 4. Risk Management Plan

| Risk ID | Risk Description | Impact (1-5) | Probability (1-5) | Mitigation Strategy |
|---------|------------------|--------------|-------------------|---------------------|
| R-01    | **Network Latency**: Score submission slows down game loop. | 4 | 3 | Ensure submission is async (Threading) in client. Already implemented in `eva_tetris.py`. |
| R-02    | **Data Concurrency**: Multiple writes to SQLite causing lock. | 5 | 2 | Use proper connection handling or lightweight ORM/wrapper. For low volume, default sqlite3 is fine. |
| R-03    | **Security/Cheating**: User submits fake high scores. | 3 | 4 | Implement simple validation logic (Score/Level ratio). Add API Key/JWT requirement (P2). |
| R-04    | **Port Conflict**: Port 8000 in use. | 5 | 2 | Make port configurable in both Server and Client. |

## 5. Execution Steps (Next Actions)
1.  Create `tetris_server.py`.
2.  Implement the `/tetris/scores` endpoints using FastAPI.
3.  Run the server and test with `eva_tetris.py`.
