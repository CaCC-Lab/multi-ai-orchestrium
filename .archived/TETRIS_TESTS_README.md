# Tetris Game Tests

This directory contains comprehensive tests for the Eva Tetris game implementation (`eva_tetris.py`), following the architecture review recommendations and development plan.

## Test Structure

The test suite is organized into several test classes:

### 1. TestGameConfig
- Tests the `GameConfig` dataclass defaults
- Verifies configuration values match expected constants

### 2. TestNetworkManager
- Tests all NetworkManager functionality including:
  - Initialization and configuration
  - API availability management
  - Score submission (synchronous and asynchronous)
  - Leaderboard retrieval (synchronous and asynchronous)
  - Authentication token handling
  - API fallback mechanisms

### 3. TestTetrisGame
- Tests core Tetris game mechanics:
  - Game initialization and reset
  - Piece generation and rotation
  - Collision detection
  - Line clearing and scoring
  - Game state management
  - Movement controls

### 4. TestGameIntegration
- Tests full game cycle integration
- Validates multiple components working together

### 5. TestHelloWorldFunction
- Tests the system health check function
- Verifies API connectivity detection
- Tests fallback mode functionality

### 6. TestThreadingSafety
- Tests thread safety of NetworkManager
- Verifies concurrent access to shared resources

## Running Tests

To run the tests:

```bash
# From the project root
python -m pytest examples/test_eva_tetris.py -v

# Or from the examples directory
cd examples
python -m pytest test_eva_tetris.py -v
```

## Test Coverage

The test suite covers:

- **Core Game Logic**: All game state transitions, scoring, line clearing, and piece manipulation
- **Network Functionality**: API communication, fallback handling, token management
- **Threading Safety**: Asynchronous operations and concurrent access
- **Error Handling**: API failures, edge cases, and invalid operations
- **Integration**: Multiple components working together

## Architecture Compliance

Tests verify compliance with the architecture review recommendations:
- Thread safety for the futures list
- Proper separation of concerns
- API fallback functionality
- Configuration management
- Performance optimizations (UI element caching)

## Test Philosophy

- Tests are written to validate both normal operation and edge cases
- Mock objects are used to isolate components during testing
- Tests verify error conditions and fallback behavior
- Performance-related functionality is tested (UI caching, thread management)