#!/usr/bin/env bash
# Multi-AI Orchestrium - Unified Logger
# Version: 1.0.0
#
# Provides a unified logging interface for review results and AI outputs.
# Uses date-first directory structure: data/logs/reviews/{YYYYMMDD}/{ai}/
#
# Usage:
#   source "$PROJECT_ROOT/platform/logging/unified-logger.sh"
#
#   # Log a review result
#   log_review_result "claude" "$review_content" '{"commit": "abc123"}'
#
#   # Get log directory path
#   get_review_log_dir "claude"

set -euo pipefail

# Ensure PROJECT_ROOT is set
if [[ -z "${PROJECT_ROOT:-}" ]]; then
    PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
fi

# Base directory for review logs
REVIEW_LOGS_BASE="${PROJECT_ROOT}/data/logs/reviews"

# Colors for console output
readonly LOG_GREEN='\033[0;32m'
readonly LOG_YELLOW='\033[1;33m'
readonly LOG_RED='\033[0;31m'
readonly LOG_NC='\033[0m' # No Color

# ==============================================================================
# Core Logging Functions
# ==============================================================================

# Get the log directory for a specific AI and date
# Arguments:
#   $1 - AI name (e.g., "claude", "gemini")
#   $2 - Date (optional, defaults to today in YYYYMMDD format)
# Returns:
#   Path to log directory (creates if not exists)
get_review_log_dir() {
    local ai_name="$1"
    local date_str="${2:-$(date +%Y%m%d)}"

    local log_dir="${REVIEW_LOGS_BASE}/${date_str}/${ai_name}"

    # Create directory if it doesn't exist
    if [[ ! -d "$log_dir" ]]; then
        mkdir -p "$log_dir"
    fi

    echo "$log_dir"
}

# Log a review result
# Arguments:
#   $1 - AI name (e.g., "claude", "gemini")
#   $2 - Review content (markdown text)
#   $3 - Metadata (optional, JSON string)
# Returns:
#   Path to created log file
log_review_result() {
    local ai_name="$1"
    local content="$2"
    local metadata="${3:-{}}"

    local date_str
    date_str=$(date +%Y%m%d)
    local timestamp
    timestamp=$(date +%Y%m%d-%H%M%S)
    local log_dir
    log_dir=$(get_review_log_dir "$ai_name" "$date_str")

    # Generate unique filename
    local log_file="${log_dir}/${timestamp}.md"

    # If file already exists, add milliseconds
    if [[ -f "$log_file" ]]; then
        local ms
        ms=$(date +%N | cut -c1-3)
        log_file="${log_dir}/${timestamp}-${ms}.md"
    fi

    # Write content with optional YAML frontmatter
    {
        if [[ "$metadata" != "{}" ]]; then
            echo "---"
            echo "timestamp: $(date -Iseconds)"
            echo "ai: $ai_name"
            # Parse and output metadata as YAML (simple key: value)
            echo "$metadata" | jq -r 'to_entries | .[] | "\(.key): \(.value)"' 2>/dev/null || echo "raw_metadata: $metadata"
            echo "---"
            echo ""
        fi
        echo "$content"
    } > "$log_file"

    echo "$log_file"
}

# Log a review error
# Arguments:
#   $1 - AI name
#   $2 - Error message
#   $3 - Additional context (optional)
log_review_error() {
    local ai_name="$1"
    local error_message="$2"
    local context="${3:-}"

    local date_str
    date_str=$(date +%Y%m%d)
    local timestamp
    timestamp=$(date +%Y%m%d-%H%M%S)
    local log_dir
    log_dir=$(get_review_log_dir "$ai_name" "$date_str")

    local log_file="${log_dir}/${timestamp}-error.md"

    {
        echo "---"
        echo "timestamp: $(date -Iseconds)"
        echo "ai: $ai_name"
        echo "type: error"
        echo "---"
        echo ""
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

    echo -e "${LOG_RED}[ERROR]${LOG_NC} Logged error to: $log_file" >&2
    echo "$log_file"
}

# ==============================================================================
# Utility Functions
# ==============================================================================

# List log files for a specific AI
# Arguments:
#   $1 - AI name
#   $2 - Date (optional, defaults to today)
# Returns:
#   List of log files (one per line)
list_review_logs() {
    local ai_name="$1"
    local date_str="${2:-$(date +%Y%m%d)}"

    local log_dir="${REVIEW_LOGS_BASE}/${date_str}/${ai_name}"

    if [[ -d "$log_dir" ]]; then
        find "$log_dir" -name "*.md" -type f | sort
    fi
}

# Get the latest log file for an AI
# Arguments:
#   $1 - AI name
#   $2 - Date (optional, defaults to today)
# Returns:
#   Path to latest log file, or empty if none
get_latest_review_log() {
    local ai_name="$1"
    local date_str="${2:-$(date +%Y%m%d)}"

    list_review_logs "$ai_name" "$date_str" | tail -1
}

# Count log files for a specific date
# Arguments:
#   $1 - Date (optional, defaults to today)
# Returns:
#   Count of log files
count_review_logs() {
    local date_str="${1:-$(date +%Y%m%d)}"

    local log_dir="${REVIEW_LOGS_BASE}/${date_str}"

    if [[ -d "$log_dir" ]]; then
        find "$log_dir" -name "*.md" -type f | wc -l
    else
        echo "0"
    fi
}

# Clean up old log files
# Arguments:
#   $1 - Days to keep (default: 30)
cleanup_old_logs() {
    local days_to_keep="${1:-30}"

    local cutoff_date
    cutoff_date=$(date -d "-${days_to_keep} days" +%Y%m%d 2>/dev/null || date -v-${days_to_keep}d +%Y%m%d)

    local deleted=0
    while IFS= read -r dir; do
        local dir_date
        dir_date=$(basename "$dir")
        if [[ "$dir_date" =~ ^[0-9]{8}$ ]] && [[ "$dir_date" < "$cutoff_date" ]]; then
            rm -rf "$dir"
            ((deleted++))
        fi
    done < <(find "$REVIEW_LOGS_BASE" -mindepth 1 -maxdepth 1 -type d 2>/dev/null)

    echo "Deleted $deleted log directories older than $days_to_keep days"
}

# ==============================================================================
# Legacy Compatibility Layer
# ==============================================================================

# Get legacy log directory (for backwards compatibility)
# Arguments:
#   $1 - AI name
# Returns:
#   Path to legacy log directory
get_legacy_log_dir() {
    local ai_name="$1"
    echo "${PROJECT_ROOT}/logs/${ai_name}-reviews"
}

# Export functions for use in other scripts
export -f get_review_log_dir
export -f log_review_result
export -f log_review_error
export -f list_review_logs
export -f get_latest_review_log
export -f count_review_logs
export -f cleanup_old_logs
export -f get_legacy_log_dir
