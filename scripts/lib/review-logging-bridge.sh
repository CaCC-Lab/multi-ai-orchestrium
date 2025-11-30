#!/usr/bin/env bash
# review-logging-bridge.sh - Bridge between feature flags and unified logger
# Version: 1.0.0
#
# This module provides a unified logging interface that:
# - Checks feature flags to determine log structure
# - Routes to either new unified logger or legacy logging
# - Provides backward-compatible function signatures
#
# Usage:
#   source "$PROJECT_ROOT/scripts/lib/review-logging-bridge.sh"
#
#   # Get log directory (automatically uses correct structure)
#   log_dir=$(get_review_output_dir "claude")
#
#   # Save review result
#   save_review_result "claude" "$content" "$metadata"

set -euo pipefail

# Ensure PROJECT_ROOT is set
if [[ -z "${PROJECT_ROOT:-}" ]]; then
    PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
fi

# Source dependencies
source "$PROJECT_ROOT/scripts/lib/feature-flags.sh"

# Source unified logger only if new structure is enabled (lazy loading)
_UNIFIED_LOGGER_LOADED=false
_load_unified_logger() {
    if [[ "$_UNIFIED_LOGGER_LOADED" == "false" ]]; then
        if [[ -f "$PROJECT_ROOT/platform/logging/unified-logger.sh" ]]; then
            source "$PROJECT_ROOT/platform/logging/unified-logger.sh"
            _UNIFIED_LOGGER_LOADED=true
        fi
    fi
}

# ==============================================================================
# Unified Review Output Directory
# ==============================================================================

# Get the output directory for review logs
# Arguments:
#   $1 - AI name (e.g., "claude", "gemini")
#   $2 - Date (optional, defaults to today in YYYYMMDD format)
# Returns:
#   Path to output directory
get_review_output_dir() {
    local ai_name="$1"
    local date_str="${2:-$(date +%Y%m%d)}"

    if is_feature_enabled "new_log_structure"; then
        _load_unified_logger
        get_review_log_dir "$ai_name" "$date_str"
    else
        # Legacy structure: logs/{ai}-reviews
        local legacy_dir="${PROJECT_ROOT}/logs/${ai_name}-reviews"
        mkdir -p "$legacy_dir"
        echo "$legacy_dir"
    fi
}

# ==============================================================================
# Unified Review Result Saving
# ==============================================================================

# Save a review result
# Arguments:
#   $1 - AI name (e.g., "claude", "gemini")
#   $2 - Review content (markdown text)
#   $3 - Metadata (optional, JSON string)
# Returns:
#   Path to created log file
save_review_result() {
    local ai_name="$1"
    local content="$2"
    local metadata="${3:-{}}"

    if is_feature_enabled "new_log_structure"; then
        _load_unified_logger
        log_review_result "$ai_name" "$content" "$metadata"
    else
        # Legacy saving: simple timestamp-based file
        local log_dir
        log_dir=$(get_review_output_dir "$ai_name")
        local timestamp
        timestamp=$(date +%Y%m%d-%H%M%S)
        local log_file="${log_dir}/${timestamp}.md"

        echo "$content" > "$log_file"
        echo "$log_file"
    fi
}

# Save a review error
# Arguments:
#   $1 - AI name
#   $2 - Error message
#   $3 - Additional context (optional)
# Returns:
#   Path to created log file
save_review_error() {
    local ai_name="$1"
    local error_message="$2"
    local context="${3:-}"

    if is_feature_enabled "new_log_structure"; then
        _load_unified_logger
        log_review_error "$ai_name" "$error_message" "$context"
    else
        # Legacy error logging
        local log_dir
        log_dir=$(get_review_output_dir "$ai_name")
        local timestamp
        timestamp=$(date +%Y%m%d-%H%M%S)
        local log_file="${log_dir}/${timestamp}-error.md"

        {
            echo "# Review Error"
            echo ""
            echo "**AI**: $ai_name"
            echo "**Time**: $(date)"
            echo ""
            echo "## Error Message"
            echo ""
            echo '```'
            echo "$error_message"
            echo '```'
            if [[ -n "$context" ]]; then
                echo ""
                echo "## Context"
                echo ""
                echo '```'
                echo "$context"
                echo '```'
            fi
        } > "$log_file"

        echo "$log_file" >&2
        echo "$log_file"
    fi
}

# ==============================================================================
# Migration Utilities
# ==============================================================================

# Check if we're using the new log structure
# Returns:
#   0 if using new structure, 1 if using legacy
is_new_log_structure() {
    is_feature_enabled "new_log_structure"
}

# Get the current logging mode description
# Returns:
#   "new" or "legacy"
get_logging_mode() {
    if is_feature_enabled "new_log_structure"; then
        echo "new"
    else
        echo "legacy"
    fi
}

# Export functions
export -f get_review_output_dir
export -f save_review_result
export -f save_review_error
export -f is_new_log_structure
export -f get_logging_mode
