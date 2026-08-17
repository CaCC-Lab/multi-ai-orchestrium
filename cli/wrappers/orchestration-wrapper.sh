#!/usr/bin/env bash
# Multi-AI Orchestration Wrapper - Security-Enhanced Version
# Version: 1.0.0
# 
# This is a wrapper script that demonstrates the recommended security approach:
# 1. Avoids `source` command for security
# 2. Implements path auto-detection instead of feature flag dependency
# 3. Provides deprecation warnings for legacy usage

set -euo pipefail

# Detect script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

# Show deprecation warning
echo "WARNING: This wrapper is deprecated. Use direct execution:" >&2
echo "  bash engine/orchestration/orchestrate.sh" >&2

# Detect and prefer new engine path with auto-fallback
if [[ -f "$PROJECT_ROOT/engine/orchestration/orchestrate.sh" ]]; then
    # Execute new orchestration script directly (not sourced)
    exec bash "$PROJECT_ROOT/engine/orchestration/orchestrate.sh" "$@"
else
    echo "ERROR: New orchestration script not found at $PROJECT_ROOT/engine/orchestration/orchestrate.sh" >&2
    echo "Falling back to legacy path..." >&2
    
    # Fallback to legacy script if new doesn't exist
    if [[ -f "$PROJECT_ROOT/scripts/orchestrate/orchestrate-multi-ai.sh" ]]; then
        exec bash "$PROJECT_ROOT/scripts/orchestrate/orchestrate-multi-ai.sh" "$@"
    else
        echo "ERROR: Neither new nor legacy orchestration script found!" >&2
        exit 1
    fi
fi