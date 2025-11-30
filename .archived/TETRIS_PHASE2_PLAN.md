# Tetris Project Phase 2 Implementation Plan

**Project**: Eva Tetris - Phase 2: Security & Robustness
**Role**: PM (Amp)
**Date**: 2025-11-30
**Status**: Planning
**Reference**: `examples/eva_tetris.py`, `examples/tetris_server.py`, `TETRIS_API_PLAN.md`

## 1. Current Status Analysis

Based on the codebase review, the Phase 1 (Basic Prototype) has been successfully completed.

### ✅ Completed (Phase 1)
- **Client (`eva_tetris.py`)**:
    - Fully functional Tetris game loop with Pygame.
    - Multi-threaded asynchronous API communication (`NetworkManager`).
    - Offline fallback mode (Robust error handling).
    - UI implementation with cached rendering for performance.
- **Server (`tetris_server.py`)**:
    - Basic FastAPI server setup.
    - SQLite database integration.
    - Score submission (`POST /tetris/scores`) and leaderboard retrieval (`GET /tetris/scores`).
- **Testing**:
    - Comprehensive unit tests for client logic (`test_eva_tetris.py`).

### 🚧 Pending / Incomplete
- **Authentication**: 
    - Client accepts token via env var, but Server has mock validation (`pass`).
    - No user registration or login endpoints.
- **Validation**:
    - No server-side score validation (vulnerable to cheating).
    - No rate limiting.
- **Integration**:
    - No automated end-to-end integration test script (Server + Client).

## 2. Phase 2 Objectives

The goal of Phase 2 is to transform the prototype into a secure, production-ready application.

1.  **Secure the API**: Replace mock auth with real JWT validation.
2.  **Ensure Fair Play**: Implement server-side score logic validation.
3.  **Automate Operations**: Create scripts for easy deployment and testing.

## 3. Task Priorities & Schedule

| Priority | Task ID | Task Name | Description | Est. Effort | Dependencies |
|----------|---------|-----------|-------------|-------------|--------------|
| **P0** | **T-SEC-01** | **JWT Auth Implementation** | Implement proper JWT decoding and validation in `tetris_server.py`. Reject requests without valid tokens. | Medium | None |
| **P0** | **T-OPS-01** | **E2E Test Script** | Create `run_tetris_integration.sh` to launch server, run client tests, and cleanup. | Low | None |
| **P1** | **T-VAL-01** | **Score Validation Logic** | Verify if the submitted score is mathematically possible given the level and lines. `score <= lines * max_points_per_line`. | Medium | T-SEC-01 |
| **P1** | **T-DB-01** | **DB Optimization** | Enable SQLite WAL (Write-Ahead Logging) mode for better concurrency. | Low | None |
| **P2** | **T-FEAT-01** | **User Management API** | Add `POST /auth/register` and `POST /auth/login` endpoints to issue real JWTs. | High | T-SEC-01 |
| **P3** | **T-DOC-01** | **API Documentation** | Update README with API usage examples and auth flow. | Low | All above |

## 4. Detailed Implementation Plan

### T-SEC-01: JWT Authentication
- **Library**: `pyjwt`
- **Secret Management**: Load `JWT_SECRET` from environment variable.
- **Middleware**: Create a FastAPI dependency `get_current_user` that decodes the Bearer token.

### T-VAL-01: Score Validation strategy
The server should reject impossible scores.
- **Rule 1**: `level` must match `lines` progress (approx `lines // 10 + 1`).
- **Rule 2**: `score` cannot exceed `lines * 800` (maximum possible points per line is 800 for a Tetris).
- **Action**: If validation fails, return `400 Bad Request` with "Invalid Score".

### T-OPS-01: E2E Test Script
A bash script that:
1. Starts `tetris_server.py` in background.
2. Waits for health check.
3. Runs `test_eva_tetris.py`.
4. Kills the server process on exit.

## 5. Risk Management Plan

| Risk ID | Risk Description | Impact | Probability | Mitigation Strategy |
|---------|------------------|--------|-------------|---------------------|
| **R-SEC-01** | **Token Leakage** | Critical | Low | Do not log tokens. Use environment variables. Add `.gitignore` checks. |
| **R-PERF-01** | **SQLite Lock** | High | Medium | Enable WAL mode. Set timeout for connection. Keep transactions short. |
| **R-GAME-01** | **Validation False Positive** | Medium | Low | Set validation thresholds slightly loose to account for lag/edge cases. Log rejected scores for review. |
| **R-DEP-01** | **Port Conflict** | Low | Medium | Make server port configurable via env var (default 8000). |

## 6. Next Actions (Immediate)

1.  **PM**: Approve Phase 2 Plan.
2.  **Dev**: Execute **T-OPS-01** (E2E Script) to establish a baseline baseline.
3.  **Dev**: Execute **T-SEC-01** (JWT Auth) to secure the backend.
