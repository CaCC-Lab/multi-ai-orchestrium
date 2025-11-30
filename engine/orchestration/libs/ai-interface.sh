#!/usr/bin/env bash
# Multi-AI AI Interface Library
# Purpose: AI tool invocation and availability checking
# Responsibilities:
#   - AI availability checking with installation hints (check_ai_with_details, check_ai_available)
#   - Unified AI call wrapper with timeout and sanitization (call_ai)
#   - Fallback mechanism for AI failures (call_ai_with_fallback)
#   - Multi-AI tools availability check (check-multi-ai-tools)
#
# Security Notice: When fallback mechanism is enabled, sensitive context data
# may be sent to alternative AI providers. Ensure all configured fallback AIs
# meet your security and data handling requirements before enabling with sensitive data.
#
# Dependencies:
#   - lib/7ai-core.sh (logging functions)
#   - scripts/lib/sanitize.sh (sanitize_prompt function)
#   - bin/agents-utils.sh (dynamic timeout functions - Phase 0)

set -euo pipefail

# Phase 0: Load dynamic timeout utilities
# Source agents-utils.sh if available
AGENTS_UTILS="${PROJECT_ROOT:-$(pwd)}/bin/agents-utils.sh"
if [[ -f "$AGENTS_UTILS" ]]; then
    source "$AGENTS_UTILS"
fi

# ============================================================================
# Configuration Loading
# Purpose: Load AI profiles and settings from configuration file
# ============================================================================

# Function to load fallback map from YAML configuration
# This approach externalizes configuration from code as recommended
# Uses simple text processing to avoid dependency on external YAML parsers
# SECURITY NOTICE: Fallback mechanism sends context to alternative AI providers.
# Review all fallback mappings to ensure data handling compliance.
load_fallback_map_from_config() {
    local config_file="${PROJECT_ROOT:-.}/config/multi-ai-profiles.yaml"

    if [[ -f "$config_file" ]]; then
        # Parse the YAML file to extract fallback mappings
        # Using sed and grep to extract key-value pairs from YAML
        # This approach works with basic YAML structure and avoids external dependencies
        local fallback_entries
        fallback_entries=$(sed -n '/^ai_fallbacks:/,$p' "$config_file" | \
                         sed '/^ai_settings:/,$d' | \
                         grep -E "^[[:space:]]*[a-z]+:" | \
                         grep -v "ai_fallbacks:" | \
                         sed 's/^[[:space:]]*\([^:]*\): "\([^\"]*\)".*/\1 \2/')

        # Create temporary file to store bash associative array declaration
        local temp_file
        temp_file=$(mktemp)
        echo "declare -gA AI_FALLBACK_MAP=(" > "$temp_file"

        while IFS= read -r line; do
            if [[ -n "$line" && "$line" != *"#"* ]]; then
                local ai_name fallback_ai
                read -r ai_name fallback_ai <<< "$line"
                if [[ -n "$ai_name" && -n "$fallback_ai" ]]; then
                    echo "    [\"$ai_name\"]=\"$fallback_ai\"" >> "$temp_file"
                fi
            fi
        done <<< "$fallback_entries"

        echo ")" >> "$temp_file"

        # Source the temporary file to create the associative array
        source "$temp_file"
        rm -f "$temp_file"

        log_info "Loaded AI fallback mappings from config: $config_file"
    else
        log_warning "Configuration file not found: $config_file, using default fallbacks"

        # Fallback mapping: primary_ai -> fallback_ai
        # Logic: Similar capability, different provider for redundancy
        # SECURITY WARNING: These mappings send sensitive data to alternative providers.
        # Review your data handling policies for each AI before enabling fallbacks.
        declare -gA AI_FALLBACK_MAP=(
            ["codex"]="claude"      # Codex -> Claude (both strong at code review, OpenAI->Anthropic redundancy)
            ["qwen"]="droid"        # Qwen -> Droid (both for implementation, Alibaba->Google redundancy)
            ["droid"]="qwen"        # Droid -> Qwen (reverse fallback, Google->Alibaba redundancy)
            ["cursor"]="claude"     # Cursor -> Claude (IDE integration fallback, Cursor->Anthropic redundancy)
            ["gemini"]="claude"     # Gemini -> Claude (research/security fallback, Google->Anthropic redundancy)
            ["amp"]="gemini"        # Amp -> Gemini (PM/docs fallback, Anthropic->Google redundancy)
            ["claude"]="gemini"     # Claude -> Gemini (strategic fallback, Anthropic->Google redundancy)
        )
    fi
}

# Load fallback mappings from configuration
load_fallback_map_from_config

# ============================================================================
# Cursor Model Fallback Mapping (2025-11-30)
# Uses Cursor-agent's multi-model capability as universal fallback
# ============================================================================

# Global associative array for Cursor model fallback mapping
declare -gA CURSOR_MODEL_FALLBACK_MAP

# Load Cursor model fallback mapping from YAML config
load_cursor_model_fallback_from_config() {
    local config_file="${PROJECT_ROOT:-.}/config/multi-ai-profiles.yaml"

    if [[ -f "$config_file" ]]; then
        # Parse cursor_model_fallback section from YAML
        local model_entries
        model_entries=$(sed -n '/^cursor_model_fallback:/,/^[^[:space:]]/p' "$config_file" | \
                       grep -E "^[[:space:]]*[a-z]+:" | \
                       grep -v "cursor_model_fallback:" | \
                       sed 's/^[[:space:]]*\([^:]*\):[[:space:]]*"\([^"]*\)".*/\1 \2/')

        # Populate the global map
        while IFS= read -r line; do
            if [[ -n "$line" && "$line" != *"#"* ]]; then
                local ai_name cursor_model
                read -r ai_name cursor_model <<< "$line"
                if [[ -n "$ai_name" && -n "$cursor_model" ]]; then
                    CURSOR_MODEL_FALLBACK_MAP["$ai_name"]="$cursor_model"
                fi
            fi
        done <<< "$model_entries"

        if [[ ${#CURSOR_MODEL_FALLBACK_MAP[@]} -gt 0 ]]; then
            log_info "Loaded Cursor model fallback mappings: ${!CURSOR_MODEL_FALLBACK_MAP[*]}"
        fi
    fi
}

# Get Cursor model for a given AI (for model-based fallback)
# Returns: cursor model name or empty string if not configured
get_cursor_model_for_ai() {
    local ai_name="$1"
    echo "${CURSOR_MODEL_FALLBACK_MAP[$ai_name]:-}"
}

# Execute task using Cursor with specified model as fallback
# This is the "last resort" fallback when all native AI CLIs fail
execute_cursor_model_fallback() {
    local original_ai="$1"
    local prompt="$2"
    local timeout="$3"
    local output_file="$4"

    local cursor_model
    cursor_model=$(get_cursor_model_for_ai "$original_ai")

    if [[ -z "$cursor_model" ]]; then
        log_debug "[$original_ai] No Cursor model fallback configured"
        return 1
    fi

    log_info "[$original_ai] Attempting Cursor model fallback: cursor-agent --model $cursor_model"

    # Set the model via environment variable and call cursor
    local old_model="${CURSOR_DEFAULT_MODEL:-}"
    export CURSOR_DEFAULT_MODEL="$cursor_model"

    # Call cursor directly (avoid recursive fallback)
    call_ai "cursor" "$prompt" "$timeout" "$output_file"
    local exit_code=$?

    # Restore original model setting
    if [[ -n "$old_model" ]]; then
        export CURSOR_DEFAULT_MODEL="$old_model"
    else
        unset CURSOR_DEFAULT_MODEL
    fi

    if [[ $exit_code -eq 0 ]]; then
        log_info "[$original_ai] Cursor model fallback succeeded (model: $cursor_model)"
    else
        log_warning "[$original_ai] Cursor model fallback failed (model: $cursor_model, exit_code: $exit_code)"
    fi

    return $exit_code
}

# Load Cursor model fallback mappings on init
load_cursor_model_fallback_from_config

# Get all fallback AIs for a given primary AI as a space-separated list
# Returns empty string if no fallback defined
get_fallback_ais() {
    local primary_ai="$1"
    echo "${AI_FALLBACK_MAP[$primary_ai]:-}"
}

# Get the first fallback AI for a given primary AI
# Returns empty string if no fallback defined
get_fallback_ai() {
    local primary_ai="$1"
    local fallback_ais
    fallback_ais=$(get_fallback_ais "$primary_ai")

    # Extract first fallback AI from the space-separated list
    if [[ -n "$fallback_ais" ]]; then
        echo "$fallback_ais" | awk '{print $1}'
    else
        echo ""
    fi
}

# Load configuration settings from the same config file
load_config_settings() {
    local config_file="${PROJECT_ROOT:-.}/config/multi-ai-profiles.yaml"

    if [[ -f "$config_file" ]]; then
        # Extract the enable_fallback setting from the config
        local fallback_setting
        fallback_setting=$(sed -n '/^ai_settings:/,/^[^[:space:]]/p' "$config_file" | \
                         sed '$d' | \
                         grep -E "^[[:space:]]*enable_fallback:" | \
                         sed 's/^[[:space:]]*enable_fallback:[[:space:]]*\([^#]*\).*/\1/' | \
                         tr -d "\"'" | \
                         sed 's/[[:space:]]*$//')

        if [[ -n "$fallback_setting" ]]; then
            ENABLE_AI_FALLBACK="$fallback_setting"
        else
            ENABLE_AI_FALLBACK="${ENABLE_AI_FALLBACK:-true}"
        fi
    else
        ENABLE_AI_FALLBACK="${ENABLE_AI_FALLBACK:-true}"
    fi
}

# Load configuration settings
load_config_settings

# Enable/disable auto-fallback
export ENABLE_AI_FALLBACK

# Source workflow optimizer modules if feature flags are enabled
if [[ "${ENABLE_FAILURE_RETRY:-false}" == "true" ]] || [[ "${ENABLE_PARALLELISM_ETA:-false}" == "true" ]] || [[ "${ENABLE_CONFIG_OPTIMIZER:-false}" == "true" ]]; then
    # Source failure-retry.sh for failure retry policy
    if [[ -f "$(dirname "${BASH_SOURCE[0]}")/workflow-optimizer/failure-retry.sh" ]]; then
        source "$(dirname "${BASH_SOURCE[0]}")/workflow-optimizer/failure-retry.sh"
    fi
fi

# ============================================================================
# Phase 4: API Rate Limiting (2025-11-08)
# ============================================================================

# API rate limit configuration
# Conservative limit: 80% of typical API rate limits (GitHub: 5000/hour)
API_RATE_LIMIT="${API_RATE_LIMIT:-4000}"
API_CALL_LOG_DIR="${PROJECT_ROOT:-.}/.cache"
API_CALL_LOG="${API_CALL_LOG_DIR}/api-calls-$(date +%Y%m%d).log"

# ============================================================================
# Phase 1: AI-specific Rate Limits (Task 1.1 - 7AI Consensus)
# Added: 2025-11-29
# ============================================================================

# AI-specific rate limits (calls per hour)
# Based on typical API quotas for each provider
declare -gA AI_RATE_LIMITS=(
    ["claude"]="5000"    # Anthropic API
    ["gemini"]="10000"   # Google AI (generous limit)
    ["qwen"]="999999"    # Alibaba Cloud (virtually unlimited)
    ["droid"]="5000"     # Standard enterprise limit
    ["codex"]="3000"     # OpenAI Codex
    ["cursor"]="5000"    # Cursor AI
    ["amp"]="5000"       # Amp standard limit
)

# Threshold for triggering preemptive rate limit handling (70%)
# Phase 1: Lowered from 100% to 70% for more headroom
API_RATE_LIMIT_THRESHOLD="${API_RATE_LIMIT_THRESHOLD:-70}"

# Get rate limit for specific AI
# Args: ai_name (optional)
# Returns: rate limit value
get_ai_rate_limit() {
    local ai="${1:-}"

    if [[ -n "$ai" && -n "${AI_RATE_LIMITS[$ai]:-}" ]]; then
        echo "${AI_RATE_LIMITS[$ai]}"
    else
        echo "$API_RATE_LIMIT"
    fi
}

# Initialize API call log directory
# Security: Creates directory with 700 permissions (owner-only access)
init_api_call_log() {
    # Create directory with secure permissions (700 = rwx------)
    mkdir -p -m 700 "$API_CALL_LOG_DIR" 2>/dev/null || {
        log_warning "Failed to create API call log directory: $API_CALL_LOG_DIR"
        return 1
    }

    # Fix permissions on existing directory if it was created without secure permissions
    # This ensures backward compatibility for directories created before this security enhancement
    chmod 700 "$API_CALL_LOG_DIR" 2>/dev/null || {
        log_warning "Failed to set secure permissions (700) on: $API_CALL_LOG_DIR"
    }

    return 0
}

# Check if API rate limit is approaching or exceeded
# Phase 1 Update (2025-11-29): Added AI-specific limits and 70% threshold
# Args:
#   $1 - AI name (optional, for AI-specific limits)
# Returns:
#   0 - Rate limit OK (under threshold)
#   1 - Rate limit approaching/exceeded (trigger backoff)
check_api_rate_limit() {
    local ai="${1:-}"
    local current_hour
    current_hour=$(date +%Y%m%d-%H)

    # Ensure log file exists
    touch "$API_CALL_LOG" 2>/dev/null || return 0

    # Use file locking to prevent race conditions
    local lock_file="$API_CALL_LOG.lock"
    exec 200>"$lock_file"
    flock -x 200  # Exclusive lock

    # Count API calls in current hour (optionally filter by AI)
    local calls_this_hour
    if [[ -n "$ai" ]]; then
        # Count AI-specific calls
        calls_this_hour=$(grep -c "^$current_hour.*$ai" "$API_CALL_LOG" 2>/dev/null || echo "0")
    else
        # Count all calls
        calls_this_hour=$(grep -c "^$current_hour" "$API_CALL_LOG" 2>/dev/null || echo "0")
    fi

    # Robust whitespace removal (handle empty strings gracefully)
    calls_this_hour=$(echo "$calls_this_hour" | tr -d '\n\r\t ' | grep -E '^[0-9]+$' || echo "0")

    # Ensure numeric value (fallback to 0)
    calls_this_hour="${calls_this_hour:-0}"

    # Get AI-specific or default rate limit
    local rate_limit
    rate_limit=$(get_ai_rate_limit "$ai")

    # Phase 1: Calculate threshold (70% of limit for preemptive handling)
    local threshold=$((rate_limit * API_RATE_LIMIT_THRESHOLD / 100))

    # Check if approaching limit (>= threshold) using arithmetic context
    local is_over_limit=0
    if (( calls_this_hour >= threshold )); then
        is_over_limit=1
        log_warning "[$ai] API rate limit approaching ($calls_this_hour/$rate_limit, threshold: ${API_RATE_LIMIT_THRESHOLD}%)"
    else
        log_debug "[$ai] API rate limit OK: $calls_this_hour/$rate_limit (threshold: ${API_RATE_LIMIT_THRESHOLD}%)"
    fi

    flock -u 200  # Release lock
    exec 200>&-   # Close lock file descriptor

    return $is_over_limit
}

# Ensure API rate limit compliance with exponential backoff
# Phase 0 Update (2025-11-29): Changed from fixed linear backoff to exponential backoff
# NEW: 2s, 4s, 8s, 16s, 32s + Jitter (exponential, 7AI consensus)
# Phase 1 Update (2025-11-30): Added parallel execution resilience with minimum wait
#
# Returns: 0 if OK to proceed, 1 if limit exceeded and retries exhausted
ensure_rate_limit_compliance() {
    local retry_count=0
    local max_retries="${RATE_LIMIT_MAX_RETRIES:-3}"  # Reduced default retries for faster failure detection
    local ai_name="${1:-}"  # Accept AI name parameter for AI-specific handling

    # If check_api_rate_limit returns false, try with exponential backoff
    while ! check_api_rate_limit "$ai_name"; do
        retry_count=$((retry_count + 1))

        if [ $retry_count -gt $max_retries ]; then
            log_warning "API rate limit exceeded, maximum retries ($max_retries) reached. Attempting to proceed with reduced guarantees."
            # Instead of failing completely, allow the call to proceed if absolutely necessary
            # This prevents complete workflow failure due to rate limiting
            break
        fi

        # Phase 0: Exponential backoff with Jitter (7AI consensus)
        # Base: 2^retry_count seconds, Jitter: 0-2 seconds random to reduce collision
        local wait_time=$((2 ** retry_count))
        local jitter=$((RANDOM % 3))  # Reduced jitter range to speed up
        wait_time=$((wait_time + jitter))

        log_info "API rate limit approaching. Waiting ${wait_time}s for cooldown (retry $retry_count/$max_retries, exponential backoff)"
        sleep "$wait_time"
    done

    return 0
}

# ============================================================================
# Phase 0: Exponential Backoff Retry (7AI Consensus Implementation)
# Added: 2025-11-29
# ============================================================================

# Check if error is a rate limit error (for retry decision)
# Arguments:
#   $1 - Exit code
#   $2 - Output file (optional)
# Returns:
#   0 - Is a rate limit error (should retry)
#   1 - Not a rate limit error (should not retry)
is_rate_limit_error() {
    local exit_code="$1"
    local output_file="${2:-}"

    # Timeout (124) is not a rate limit error
    [[ "$exit_code" == "124" ]] && return 1

    # Check output content for rate limit patterns
    if [ -n "$output_file" ] && [ -f "$output_file" ]; then
        if grep -qiE "rate.?limit|resource.?exhausted|429|quota.?exceeded|too.?many.?requests|usage.?limit" "$output_file" 2>/dev/null; then
            return 0
        fi
    fi

    # Exit code 1 with specific patterns might be rate limit
    # Conservative: only return 0 if we have positive evidence
    return 1
}

# Exponential backoff retry wrapper for AI calls
# Implements 7AI consensus: 1s→2s→4s→8s→16s with Jitter
#
# Arguments:
#   $1 - AI name
#   $2 - Prompt/context
#   $3 - Timeout (seconds)
#   $4 - Output file (optional)
#   $5 - Max retries (optional, default: 5)
#
# Returns:
#   Exit code from AI execution (0 on success)
#
# Features:
#   - Exponential backoff: 2^retry_count seconds
#   - Jitter: Random 0-3 seconds added to prevent thundering herd
#   - Rate limit detection via is_rate_limit_error()
#   - Non-rate-limit errors fail fast (no retry)
#
exponential_backoff_retry() {
    local ai="$1"
    local prompt="$2"
    local timeout="$3"
    local output_file="${4:-}"
    local max_retries="${5:-5}"
    local retry_count=0
    local exit_code=0

    while [ $retry_count -lt $max_retries ]; do
        # Call AI using internal function (bypasses fallback to prevent double-retry)
        call_ai_with_context_internal "$ai" "$prompt" "$timeout" "$output_file"
        exit_code=$?

        # Success - return immediately
        if [ $exit_code -eq 0 ]; then
            return 0
        fi

        # Check if this is a rate limit error
        if ! is_rate_limit_error "$exit_code" "$output_file"; then
            # Not a rate limit error - fail fast, don't retry
            log_warning "[$ai] Non-rate-limit error (exit_code=$exit_code), not retrying"
            return $exit_code
        fi

        # Rate limit error - apply exponential backoff with Jitter
        retry_count=$((retry_count + 1))

        if [ $retry_count -ge $max_retries ]; then
            log_error "[$ai] Max retries ($max_retries) exhausted after rate limit errors"
            return $exit_code
        fi

        # Calculate wait time: 2^retry_count + random jitter (0-3 seconds)
        local wait_time=$((2 ** retry_count))
        local jitter=$((RANDOM % 4))  # 0-3 seconds
        wait_time=$((wait_time + jitter))

        log_warning "[$ai] Rate limit hit (exit_code=$exit_code), retry $retry_count/$max_retries after ${wait_time}s"
        sleep "$wait_time"
    done

    log_error "[$ai] All retry attempts failed"
    return $exit_code
}

# Export for subshells
export -f is_rate_limit_error
export -f exponential_backoff_retry
export -f get_ai_rate_limit
export -f check_api_rate_limit

# ============================================================================
# Phase 1: Circuit Breaker Pattern (Task 1.3 - 7AI Consensus)
# Added: 2025-11-29
#
# States:
#   CLOSED - Normal operation, all calls allowed
#   OPEN - Circuit tripped, calls blocked
#   HALF-OPEN - Recovery testing, single call allowed
#
# Configuration:
#   CIRCUIT_BREAKER_FAILURE_THRESHOLD - Failures before OPEN (default: 5)
#   CIRCUIT_BREAKER_WINDOW_SECONDS - Window for counting failures (default: 300s = 5min)
#   CIRCUIT_BREAKER_RECOVERY_SECONDS - Time before HALF-OPEN (default: 600s = 10min)
# ============================================================================

# Circuit Breaker Configuration
CIRCUIT_BREAKER_DIR="${CIRCUIT_BREAKER_DIR:-${PROJECT_ROOT:-.}/.cache/circuit-breaker}"
CIRCUIT_BREAKER_FAILURE_THRESHOLD="${CIRCUIT_BREAKER_FAILURE_THRESHOLD:-5}"
CIRCUIT_BREAKER_WINDOW_SECONDS="${CIRCUIT_BREAKER_WINDOW_SECONDS:-300}"
CIRCUIT_BREAKER_RECOVERY_SECONDS="${CIRCUIT_BREAKER_RECOVERY_SECONDS:-600}"

# Initialize circuit breaker directory
init_circuit_breaker() {
    if [[ ! -d "$CIRCUIT_BREAKER_DIR" ]]; then
        mkdir -p "$CIRCUIT_BREAKER_DIR"
        chmod 700 "$CIRCUIT_BREAKER_DIR"
    fi
}

# Check if circuit breaker allows call
# Returns:
#   0 - Call allowed (CLOSED or HALF-OPEN)
#   1 - Call blocked (OPEN)
circuit_breaker_check() {
    local ai="$1"
    init_circuit_breaker

    local state_file="${CIRCUIT_BREAKER_DIR}/.cb_state_${ai}"
    local failures_file="${CIRCUIT_BREAKER_DIR}/.cb_failures_${ai}"
    local now
    now=$(date +%s)

    # Check if circuit is OPEN
    if [[ -f "$state_file" ]]; then
        local open_time
        open_time=$(cat "$state_file" 2>/dev/null || echo "0")

        local elapsed=$((now - open_time))
        if (( elapsed < CIRCUIT_BREAKER_RECOVERY_SECONDS )); then
            log_warning "[$ai] Circuit breaker OPEN (${elapsed}s/${CIRCUIT_BREAKER_RECOVERY_SECONDS}s), skipping"
            return 1
        else
            # Transition to HALF-OPEN: remove state file, allow single test call
            rm -f "$state_file"
            log_info "[$ai] Circuit breaker HALF-OPEN after ${CIRCUIT_BREAKER_RECOVERY_SECONDS}s recovery, attempting test call"
        fi
    fi

    return 0
}

# Record a failure for circuit breaker
# Opens circuit if threshold exceeded
circuit_breaker_record_failure() {
    local ai="$1"
    init_circuit_breaker

    local failures_file="${CIRCUIT_BREAKER_DIR}/.cb_failures_${ai}"
    local state_file="${CIRCUIT_BREAKER_DIR}/.cb_state_${ai}"
    local lock_file="${CIRCUIT_BREAKER_DIR}/.cb_lock_${ai}"
    local now
    now=$(date +%s)
    local window_start=$((now - CIRCUIT_BREAKER_WINDOW_SECONDS))

    # Append current failure timestamp (atomic operation via flock)
    {
        flock -x 200 2>/dev/null

        # Append current failure timestamp
        echo "$now" >> "$failures_file"

        # Count failures within window
        local failures_in_window=0
        if [[ -f "$failures_file" ]]; then
            # Read failures and filter by window
            local temp_file
            temp_file=$(mktemp)
            while IFS= read -r timestamp; do
                if [[ "$timestamp" =~ ^[0-9]+$ ]] && (( timestamp >= window_start )); then
                    echo "$timestamp" >> "$temp_file"
                    failures_in_window=$((failures_in_window + 1))
                fi
            done < "$failures_file"
            # Replace failures file with filtered entries
            mv "$temp_file" "$failures_file"
        fi

        # Check if threshold exceeded
        if (( failures_in_window >= CIRCUIT_BREAKER_FAILURE_THRESHOLD )); then
            echo "$now" > "$state_file"
            log_error "[$ai] Circuit breaker OPEN after $failures_in_window failures in ${CIRCUIT_BREAKER_WINDOW_SECONDS}s"
        else
            log_debug "[$ai] Failure recorded ($failures_in_window/${CIRCUIT_BREAKER_FAILURE_THRESHOLD} within window)"
        fi
    } 200>"$lock_file"
}

# Record a success for circuit breaker
# Closes circuit if in HALF-OPEN state
circuit_breaker_record_success() {
    local ai="$1"
    init_circuit_breaker

    local failures_file="${CIRCUIT_BREAKER_DIR}/.cb_failures_${ai}"
    local state_file="${CIRCUIT_BREAKER_DIR}/.cb_state_${ai}"

    # If we were in HALF-OPEN (no state file but had failures), reset failures
    if [[ -f "$failures_file" ]]; then
        rm -f "$failures_file"
        log_info "[$ai] Circuit breaker CLOSED after successful recovery"
    fi
}

# Get circuit breaker status for an AI
# Returns: "CLOSED", "OPEN", or "HALF-OPEN"
circuit_breaker_status() {
    local ai="$1"
    local state_file="${CIRCUIT_BREAKER_DIR}/.cb_state_${ai}"
    local failures_file="${CIRCUIT_BREAKER_DIR}/.cb_failures_${ai}"
    local now
    now=$(date +%s)

    if [[ -f "$state_file" ]]; then
        local open_time
        open_time=$(cat "$state_file" 2>/dev/null || echo "0")
        local elapsed=$((now - open_time))
        if (( elapsed < CIRCUIT_BREAKER_RECOVERY_SECONDS )); then
            echo "OPEN"
        else
            echo "HALF-OPEN"
        fi
    else
        echo "CLOSED"
    fi
}

# Reset circuit breaker for an AI (manual recovery)
circuit_breaker_reset() {
    local ai="$1"
    init_circuit_breaker

    local state_file="${CIRCUIT_BREAKER_DIR}/.cb_state_${ai}"
    local failures_file="${CIRCUIT_BREAKER_DIR}/.cb_failures_${ai}"

    rm -f "$state_file" "$failures_file"
    log_info "[$ai] Circuit breaker manually reset to CLOSED"
}

# Export circuit breaker functions
export -f init_circuit_breaker
export -f circuit_breaker_check
export -f circuit_breaker_record_failure
export -f circuit_breaker_record_success
export -f circuit_breaker_status
export -f circuit_breaker_reset

# ============================================================================
# Phase 2: Mock Mode Implementation (Task 2.1 - 2025-11-29)
# ============================================================================

# Mock mode configuration
MULTI_AI_MOCK_MODE="${MULTI_AI_MOCK_MODE:-false}"
MOCK_RESPONSES_DIR="${MOCK_RESPONSES_DIR:-${PROJECT_ROOT:-$(pwd)}/tests/fixtures/mock-responses}"
MOCK_DELAY_MS="${MOCK_DELAY_MS:-100}"  # Simulate realistic response time

# Check if mock mode is enabled
is_mock_mode_enabled() {
    [[ "${MULTI_AI_MOCK_MODE}" == "true" ]]
}

# Get mock response file path for an AI
# Arguments:
#   $1 - AI name
#   $2 - Response type (optional, default: "default")
get_mock_response_path() {
    local ai="$1"
    local response_type="${2:-default}"
    echo "${MOCK_RESPONSES_DIR}/${ai}/${response_type}.md"
}

# Call AI using mock response
# Arguments:
#   $1 - AI name
#   $2 - Prompt (ignored in mock mode, used for logging)
#   $3 - Output file path
#   $4 - Response type (optional, default: "default")
# Returns:
#   0 on success, 1 if mock response not found
call_ai_mock() {
    local ai="$1"
    local prompt="$2"
    local output_file="$3"
    local response_type="${4:-default}"

    local mock_file
    mock_file=$(get_mock_response_path "$ai" "$response_type")

    # Simulate response delay for realistic timing
    if [[ "${MOCK_DELAY_MS}" -gt 0 ]]; then
        sleep "0.$(printf '%03d' "$MOCK_DELAY_MS")"
    fi

    if [[ -f "$mock_file" ]]; then
        cat "$mock_file" > "$output_file"
        log_info "[MOCK] $ai: Success (cached response from ${response_type}.md)"
        return 0
    else
        log_warning "[MOCK] $ai: No mock response found at $mock_file"
        # Try default if specific response type not found
        if [[ "$response_type" != "default" ]]; then
            local default_mock
            default_mock=$(get_mock_response_path "$ai" "default")
            if [[ -f "$default_mock" ]]; then
                cat "$default_mock" > "$output_file"
                log_info "[MOCK] $ai: Success (fallback to default.md)"
                return 0
            fi
        fi
        log_error "[MOCK] $ai: No mock response available"
        return 1
    fi
}

# Initialize mock mode
init_mock_mode() {
    if is_mock_mode_enabled; then
        log_info "[MOCK] Mock mode enabled. Responses from: $MOCK_RESPONSES_DIR"
        if [[ ! -d "$MOCK_RESPONSES_DIR" ]]; then
            log_warning "[MOCK] Mock responses directory does not exist: $MOCK_RESPONSES_DIR"
            return 1
        fi
    fi
    return 0
}

# List available mock responses
list_mock_responses() {
    local ai="${1:-}"
    if [[ -n "$ai" ]]; then
        ls -1 "${MOCK_RESPONSES_DIR}/${ai}/" 2>/dev/null || echo "No mock responses for $ai"
    else
        for ai_dir in "${MOCK_RESPONSES_DIR}"/*/; do
            local ai_name
            ai_name=$(basename "$ai_dir")
            echo "=== $ai_name ==="
            ls -1 "$ai_dir" 2>/dev/null || echo "(empty)"
        done
    fi
}

# Export mock functions
export -f is_mock_mode_enabled
export -f get_mock_response_path
export -f call_ai_mock
export -f init_mock_mode
export -f list_mock_responses

# Log API call with timestamp
# Arguments:
#   $1 - AI name
#   $2 - Operation description (optional)
log_api_call() {
    local ai="$1"
    local operation="${2:-API call}"
    local timestamp
    timestamp=$(date +%Y%m%d-%H:%M:%S)

    # Initialize log directory if needed
    init_api_call_log

    # Use file locking to prevent race conditions when logging
    local lock_file="$API_CALL_LOG.lock"
    exec 201>"$lock_file"
    flock -x 201  # Exclusive lock

    # Log call atomically
    echo "$timestamp $ai $operation" >> "$API_CALL_LOG" 2>/dev/null || {
        log_warning "Failed to log API call to: $API_CALL_LOG"
        flock -u 201  # Release lock before returning
        exec 201>&-   # Close lock file descriptor
        return 1
    }

    flock -u 201  # Release lock
    exec 201>&-   # Close lock file descriptor
}

# ============================================================================
# AI Availability Functions (2 functions)
# ============================================================================

# Check AI availability (simple check)
check_ai_available() {
    local ai=$1
    case $ai in
        gemini)
            command -v gemini >/dev/null 2>&1
            ;;
        qwen)
            command -v qwen >/dev/null 2>&1
            ;;
        codex)
            command -v codex >/dev/null 2>&1
            ;;
        cursor)
            command -v cursor-agent >/dev/null 2>&1
            ;;
        amp)
            command -v amp >/dev/null 2>&1
            ;;
        droid)
            command -v droid >/dev/null 2>&1
            ;;
        claude)
            # Claude is integrated in this CLI
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}

# Check AI availability with installation details
check_ai_with_details() {
    local ai=$1

    if ! check_ai_available "$ai"; then
        log_error "AI tool '$ai' not found"
        log_info "Installation: "
        case $ai in
            gemini) echo "  pip install google-generativeai-cli" ;;
            qwen) echo "  pip install qwen-cli" ;;
            codex) echo "  npm install -g @openai/codex-cli" ;;
            cursor) echo "  npm install -g cursor-agent" ;;
            amp) echo "  npm install -g @anthropic/amp-cli" ;;
            droid) echo "  pip install droid-cli" ;;
            claude) echo "  # Claude is integrated in this CLI" ;;
        esac
        return 1
    fi
    return 0
}

# Check all Multi-AI tools
check-multi-ai-tools() {
    log_info "Checking Multi-AI Tool Availability..."
    echo ""

    local all_available=true

    for ai in $ALL_AIS; do
        echo -n "  $ai: "
        if check_ai_available "$ai"; then
            echo -e "${GREEN}✓ Available${NC}"
        else
            echo -e "${RED}✗ Not found${NC}"
            all_available=false
        fi
    done

    echo ""
    if $all_available; then
        log_success "All 7 AI tools are available!"
        return 0
    else
        log_warning "Some AI tools are missing. Install them for full Multi-AI functionality."
        return 1
    fi
}

# ============================================================================
# AI Invocation Functions (2 functions)
# ============================================================================

# Unified AI call wrapper (backward compatibility layer)
# Phase 1.3 Update: Now uses call_ai_with_context() internally
# Phase 4 Update: Added API rate limiting with exponential backoff
# This function maintains backward compatibility with existing code
call_ai() {
    local ai=$1
    local prompt=$2
    local timeout=${3:-300}
    local output_file=${4:-}

    # Availability check
    check_ai_with_details "$ai" || return 1

    # Phase 4: API rate limit check and logging are now handled in call_ai_with_context
    # This ensures consistency across all calling patterns

    # Delegate to new context-aware function
    # This automatically handles:
    # - Size-based routing (command-line vs file-based)
    # - Secure temporary file creation
    # - Automatic cleanup
    # - Fallback mechanisms
    # - API rate limiting and logging
    # Note: The 5th parameter (is_fallback_call) defaults to false for primary calls
    call_ai_with_context "$ai" "$prompt" "$timeout" "$output_file"
}

# AI failure fallback mechanism
call_ai_with_fallback() {
    local primary_ai=$1
    local fallback_ai=$2
    local prompt=$3
    local timeout=$4
    local output_file=$5

    if call_ai "$primary_ai" "$prompt" "$timeout" "$output_file"; then
        return 0
    fi

    log_warning "[$primary_ai] failed, falling back to [$fallback_ai]"
    if call_ai "$fallback_ai" "$prompt" "$timeout" "$output_file"; then
        return 0
    fi

    # If standard fallback failed and we're not already trying cursor or claude,
    # try Cursor model fallback as last resort
    if [[ "$primary_ai" != "cursor" ]] && [[ "$primary_ai" != "claude" ]] && \
       [[ "$fallback_ai" != "cursor" ]]; then
        log_info "[$primary_ai] Standard fallback to [$fallback_ai] failed, attempting Cursor model fallback..."
        if execute_cursor_model_fallback "$primary_ai" "$prompt" "$timeout" "$output_file"; then
            return 0
        fi
    fi

    return 1
}

# ============================================================================
# File-Based Prompt System (Phase 1.1 - Core Functions)
# Purpose: Handle large prompts (>1KB) via secure temporary files
# Added: 2025-10-23 - File-Based Prompt System Implementation
# ============================================================================

# Check if AI tool supports file-based input
#
# Arguments:
#   $1 - AI name (claude, gemini, qwen, codex, cursor, amp, droid)
#
# Returns:
#   0 - Supports file input (--file or --input flag)
#   1 - Does not support, fallback to stdin redirect
#
# Usage:
#   if supports_file_input "claude"; then
#       claude-mcp --file "$prompt_file"
#   else
#       claude-mcp < "$prompt_file"
#   fi
#
supports_file_input() {
    local ai_name="$1"

    case "$ai_name" in
        claude|codex|gemini|droid|qwen|cursor|amp)
            # Phase 1.3: All wrappers use stdin redirect (<file) for now
            # Future: Add --prompt-file flag support in Phase 3
            # Returning 1 means "use stdin redirect" (the fallback path)
            return 1
            ;;
        *)
            log_warning "Unknown AI: $ai_name, assuming stdin support"
            return 1
            ;;
    esac
}

# Create secure temporary file for prompt
#
# Arguments:
#   $1 - AI name (for debugging/logging)
#   $2 - Prompt content
#
# Returns:
#   stdout - Path to created file
#   exit 0 on success, 1 on failure
#
# Security:
#   - chmod 600 (owner read/write only)
#   - mktemp for unique filename
#   - AI name in filename for debugging
#
# Usage:
#   prompt_file=$(create_secure_prompt_file "claude" "$large_prompt")
#
create_secure_prompt_file() {
    local ai_name="$1"
    local content="$2"

    # Create temporary file with AI name for debugging
    local prompt_file
    prompt_file=$(mktemp "${TMPDIR:-/tmp}/prompt-${ai_name}-XXXXXX") || {
        log_error "Failed to create temporary file for $ai_name"
        return 1
    }

    # Set secure permissions (owner read/write only)
    chmod 600 "$prompt_file" || {
        log_error "Failed to set permissions on $prompt_file"
        rm -f "$prompt_file"
        return 1
    }

    # Write content to file
    echo "$content" > "$prompt_file" || {
        log_error "Failed to write content to $prompt_file"
        rm -f "$prompt_file"
        return 1
    }

    # Output file path for caller
    echo "$prompt_file"
    return 0
}

# Clean up temporary prompt file
#
# Arguments:
#   $1 - Path to file to delete
#
# Returns:
#   0 on success, 1 on failure (non-critical)
#
# Usage:
#   cleanup_prompt_file "$prompt_file"
#
cleanup_prompt_file() {
    local prompt_file="$1"

    if [ -z "$prompt_file" ]; then
        return 0
    fi

    if [ -f "$prompt_file" ]; then
        rm -f "$prompt_file" 2>/dev/null || {
            log_warning "Failed to delete temporary file: $prompt_file"
            return 1
        }
    fi

    return 0
}

# Helper function to handle AI caching
handle_cache() {
    local ai_name="$1"
    local context="$2"
    local output_file="$3"
    local cache_key=""

    # Phase 3: AI Result Caching
    # Only use cache if output_file is specified
    if [ -n "$output_file" ] && [ "${AI_CACHE_ENABLED:-1}" = "1" ]; then
        cache_key=$(get_cache_key "$ai_name" "$context" 2>/dev/null)

        if [ -n "$cache_key" ] && check_cache "$cache_key"; then
            # Cache hit - load from cache
            if load_from_cache "$cache_key" "$output_file"; then
                log_info "[$ai_name] Using cached result (key: ${cache_key:0:16}...)"
                return 0
            fi
        fi
    fi

    # Output cache key to stderr (not stdout) to avoid polluting command output
    # The caller captures via 2>&1: cache_key=$(handle_cache ... 2>&1)
    echo "$cache_key" >&2
    return 1
}

# Helper function to process large prompts
process_large_prompt() {
    local ai_name="$1"
    local context="$2"
    local timeout_seconds="$3"
    local output_file="$4"
    local cache_key="$5"

    local size_threshold=1024
    local context_size=${#context}

    log_info "[$ai_name] Large prompt detected (${context_size}B > ${size_threshold}B), using file-based input"

    # Create secure temporary file
    local prompt_file
    if ! prompt_file=$(create_secure_prompt_file "$ai_name" "$context"); then
        log_structured_error \
            "[$ai_name] Failed to create temporary file for large prompt" \
            "Disk space, permissions, or /tmp not writable" \
            "Check: df -h /tmp && ls -ld /tmp. Falling back to truncated (${size_threshold}B) prompt"
        # Fallback: Truncate and use command-line
        local truncated="${context:0:$size_threshold}"
        call_ai "$ai_name" "$truncated" "$timeout_seconds" "$output_file"
        return $?
    fi

    # Set up automatic cleanup
    # shellcheck disable=SC2064
    trap "cleanup_prompt_file '$prompt_file'" EXIT INT TERM

    # Determine input method based on AI support
    local wrapper_script="$PROJECT_ROOT/bin/${ai_name}-wrapper.sh"
    local exit_code=0

    if [ -f "$wrapper_script" ]; then
        log_info "[$ai_name] Using wrapper with file input"

        ( # Start a subshell to scope the environment variable
            export WRAPPER_NON_INTERACTIVE="${WRAPPER_NON_INTERACTIVE:-1}"

            if supports_file_input "$ai_name"; then
                # Use --prompt-file if supported
                if [ -n "$output_file" ]; then
                    timeout "$timeout_seconds" "$wrapper_script" --prompt-file "$prompt_file" > "$output_file" 2>&1
                else
                    timeout "$timeout_seconds" "$wrapper_script" --prompt-file "$prompt_file" 2>&1
                fi
            else
                # Fallback to stdin redirect with --stdin flag for explicit handling
                # Set WRAPPER_SKIP_TIMEOUT=1 to let outer timeout manage execution
                if [ -n "$output_file" ]; then
                    WRAPPER_SKIP_TIMEOUT=1 timeout "$timeout_seconds" "$wrapper_script" --stdin < "$prompt_file" > "$output_file" 2>&1
                else
                    WRAPPER_SKIP_TIMEOUT=1 timeout "$timeout_seconds" "$wrapper_script" --stdin < "$prompt_file" 2>&1
                fi
            fi
        )
        exit_code=$? # Capture the exit code from the subshell
    else
        log_warning "[$ai_name] Wrapper not found, using direct CLI with stdin"
        if [ -n "$output_file" ]; then
            timeout "$timeout_seconds" "$ai_name" < "$prompt_file" > "$output_file" 2>&1
            exit_code=$?
        else
            timeout "$timeout_seconds" "$ai_name" < "$prompt_file" 2>&1
            exit_code=$?
        fi
    fi

    # Clean up temporary file
    cleanup_prompt_file "$prompt_file"
    trap - EXIT INT TERM

    # Log routing decision for metrics
    if [ -n "${VIBE_LOGGER_ENABLED:-}" ]; then
            # VibeLogger integration (if available)
            log_info "[$ai_name] File-based routing: size=${context_size}B, exit_code=$exit_code"
    fi

    # Phase 3: Save to cache on success
    if [ $exit_code -eq 0 ] && [ -n "$output_file" ] && [ -n "$cache_key" ] && [ "${AI_CACHE_ENABLED:-1}" = "1" ]; then
        save_to_cache "$cache_key" "$output_file" 2>/dev/null || log_warning "[$ai_name] Failed to save cache"
    fi

    return $exit_code
}

# Helper function to process small prompts
process_small_prompt() {
    local ai_name="$1"
    local context="$2"
    local timeout_seconds="$3"
    local output_file="$4"
    local cache_key="$5"

    local context_size=${#context}

    # Small prompt: Use command-line arguments (direct wrapper call)
    log_info "[$ai_name] Small prompt (${context_size}B), using command-line arguments"

    # Check AI availability first
    check_ai_with_details "$ai_name" || return 1

    # Call wrapper directly to avoid circular dependency
    local wrapper_script="$PROJECT_ROOT/bin/${ai_name}-wrapper.sh"
    local exit_code=0

    if [ -f "$wrapper_script" ]; then
        # Set WRAPPER_SKIP_TIMEOUT=1 to let outer timeout manage execution
        # IMPORTANT: Export context to ensure it's available in subshell
        ( # Start a subshell to scope the environment variable
            export WRAPPER_NON_INTERACTIVE="${WRAPPER_NON_INTERACTIVE:-1}"
            export CONTEXT_VALUE="$context"

            # Debug: Verify context is available
            if [ -z "$CONTEXT_VALUE" ]; then
                echo "ERROR: Context is empty in subshell for $ai_name" >&2
                exit 1
            fi

            if [ -n "$output_file" ]; then
                WRAPPER_SKIP_TIMEOUT=1 timeout "$timeout_seconds" "$wrapper_script" --prompt "$context" > "$output_file" 2>&1
            else
                WRAPPER_SKIP_TIMEOUT=1 timeout "$timeout_seconds" "$wrapper_script" --prompt "$context" 2>&1
            fi
        )
        exit_code=$?
    else
        # Fallback to direct CLI
        log_warning "[$ai_name] Wrapper not found, using direct CLI"
        if [ -n "$output_file" ]; then
            timeout "$timeout_seconds" "$ai_name" --prompt "$context" > "$output_file" 2>&1
        else
            timeout "$timeout_seconds" "$ai_name" --prompt "$context" 2>&1
        fi
        exit_code=$?
    fi

    # Phase 3: Save to cache on success
    if [ $exit_code -eq 0 ] && [ -n "$output_file" ] && [ -n "$cache_key" ] && [ "${AI_CACHE_ENABLED:-1}" = "1" ]; then
        save_to_cache "$cache_key" "$output_file" 2>/dev/null || log_warning "[$ai_name] Failed to save cache"
    fi

    return $exit_code
}

# Validate timeout argument to prevent "invalid time interval" errors
# Ensure timeout is a positive integer
# FIXED: Return 0 (success) even on validation failure to allow graceful fallback
# This prevents "set -euo pipefail" from stopping the entire pipeline
validate_timeout() {
    local timeout_val="$1"
    local ai_name_val="$2"
    local default_timeout="${3:-300}"

    # Extract numeric value if input contains numbers (e.g., "60s" -> "60")
    local numeric_val=""
    if [[ "$timeout_val" =~ ^([0-9]+) ]]; then
        numeric_val="${BASH_REMATCH[1]}"
    fi

    # Validate: must be numeric and within valid range (1-3600 seconds)
    if [[ -n "$numeric_val" ]] && ((numeric_val >= 1 && numeric_val <= 3600)); then
        echo "$numeric_val"
        return 0
    fi

    # Validation failed: log warning and return default value (but return 0 to allow continuation)
    # This is NOT an error - it's a graceful fallback to a safe default
    if command -v log_error >/dev/null 2>&1; then
        log_error "[$ai_name_val] Invalid timeout value: '$timeout_val'. Using default: ${default_timeout}s"
    else
        echo "WARNING: [$ai_name_val] Invalid timeout value: '$timeout_val'. Using default: ${default_timeout}s" >&2
    fi
    echo "$default_timeout"
    return 0  # ✅ Return success to allow pipeline continuation
}

# Internal function for original implementation (extracted for retry policy)
call_ai_with_context_internal() {
    local ai_name="$1"
    local context="$2"
    local timeout_seconds="${3:-300}"
    local output_file="${4:-}"
    # Note: The 5th parameter (fallback_chain) is ignored in this function to prevent fallback recursion

    # FIXED: Validate timeout argument to prevent "invalid time interval" errors
    timeout_seconds=$(validate_timeout "$timeout_seconds" "$ai_name" 300)

    # Handle caching - first call checks for cache hit (suppress stderr to avoid polluting output)
    # Second call (on miss) captures the cache key for later saving
    local cache_key
    if handle_cache "$ai_name" "$context" "$output_file" 2>/dev/null; then
        return 0
    else
        cache_key=$(handle_cache "$ai_name" "$context" "$output_file" 2>&1)
    fi

    # Size threshold: 1KB (1024 bytes)
    local size_threshold=1024
    local context_size=${#context}

    # Decision: Use file-based input for large prompts
    if [ "$context_size" -gt "$size_threshold" ]; then
        process_large_prompt "$ai_name" "$context" "$timeout_seconds" "$output_file" "$cache_key"
    else
        process_small_prompt "$ai_name" "$context" "$timeout_seconds" "$output_file" "$cache_key"
    fi
}

# Original call_ai_with_context implementation (extracted for backward compatibility when retry is disabled)
call_ai_with_context_original() {
    local ai_name="$1"
    local context="$2"
    local timeout_seconds="${3:-300}"
    local output_file="${4:-}"
    # Note: The 5th parameter (fallback_chain) is ignored in this function to prevent fallback recursion

    # FIXED: Validate timeout argument to prevent "invalid time interval" errors
    timeout_seconds=$(validate_timeout "$timeout_seconds" "$ai_name" 300)

    # Handle caching - first call checks for cache hit (suppress stderr to avoid polluting output)
    # Second call (on miss) captures the cache key for later saving
    local cache_key
    if handle_cache "$ai_name" "$context" "$output_file" 2>/dev/null; then
        return 0
    else
        cache_key=$(handle_cache "$ai_name" "$context" "$output_file" 2>&1)
    fi

    # Size threshold: 1KB (1024 bytes)
    local size_threshold=1024
    local context_size=${#context}

    # Decision: Use file-based input for large prompts
    if [ "$context_size" -gt "$size_threshold" ]; then
        process_large_prompt "$ai_name" "$context" "$timeout_seconds" "$output_file" "$cache_key"
    else
        process_small_prompt "$ai_name" "$context" "$timeout_seconds" "$output_file" "$cache_key"
    fi
}

# Call AI with automatic context-aware routing
#
# This is the main function that automatically chooses between:
#   - Command-line arguments (for prompts < 1KB)
#   - File-based input (for prompts >= 1KB)
#
# Arguments:
#   $1 - AI name
#   $2 - Prompt/context
#   $3 - Timeout (optional, default: 300)
#   $4 - Output file (optional)
#   $5 - Fallback chain (optional, default: "", prevents circular fallbacks)
#
# Returns:
#   Exit code from AI execution
#
# Features:
#   - Automatic size detection (1KB threshold)
#   - Secure temporary file handling
#   - Automatic cleanup via trap
#   - Fallback to command-line on file creation failure
#   - VibeLogger integration for routing decisions
#   - Auto-fallback mechanism to improve reliability
#   - Enhanced recursion prevention with fallback chain tracking
#
# Usage:
#   call_ai_with_context "claude" "$large_prompt" 600 "/tmp/output.txt"
#
call_ai_with_context() {
    local ai_name="$1"
    local context="$2"
    local timeout="${3:-300}"
    local output_file="${4:-}"
    local fallback_chain="${5:-}"  # Track the chain of fallbacks to prevent circular loops
    local exit_code=0

    # Phase 0: Dynamic Timeout Implementation (2025-11-29)
    # Adjust timeout based on task classification and AI characteristics
    # Only apply if ENABLE_DYNAMIC_TIMEOUT is true (default: true) and get_dynamic_timeout is available
    if [[ "${ENABLE_DYNAMIC_TIMEOUT:-true}" == "true" ]] && type get_dynamic_timeout &>/dev/null; then
        local dynamic_timeout
        dynamic_timeout=$(get_dynamic_timeout "$context" "$timeout" "$ai_name")
        if [[ -n "$dynamic_timeout" && "$dynamic_timeout" =~ ^[0-9]+$ ]]; then
            log_debug "[$ai_name] Dynamic timeout: $timeout → $dynamic_timeout (based on task/AI)"
            timeout="$dynamic_timeout"
        fi
    fi

    # Phase 2: Mock Mode Implementation (Task 2.1 - 2025-11-29)
    # If mock mode is enabled, return cached mock response instead of calling real API
    if is_mock_mode_enabled; then
        local mock_output_file
        if [[ -n "$output_file" ]]; then
            mock_output_file="$output_file"
        else
            mock_output_file=$(mktemp)
        fi

        if call_ai_mock "$ai_name" "$context" "$mock_output_file"; then
            if [[ -z "$output_file" ]]; then
                cat "$mock_output_file"
                rm -f "$mock_output_file"
            fi
            return 0
        else
            log_warning "[MOCK] $ai_name: Mock failed, skipping to fallback (mock mode does not call real API)"
            [[ -z "$output_file" ]] && rm -f "$mock_output_file"
            # In mock mode, if mock fails, try fallback AI's mock
            if [[ "${ENABLE_AI_FALLBACK:-true}" == "true" ]]; then
                local fallback_ais
                fallback_ais=$(get_ai_fallback "$ai_name" 2>/dev/null || echo "")
                if [[ -n "$fallback_ais" ]]; then
                    for fallback_ai in $fallback_ais; do
                        log_info "[MOCK] Trying fallback: $fallback_ai"
                        if call_ai_mock "$fallback_ai" "$context" "$mock_output_file"; then
                            if [[ -z "$output_file" ]]; then
                                cat "$mock_output_file"
                                rm -f "$mock_output_file"
                            else
                                cp "$mock_output_file" "$output_file"
                            fi
                            return 0
                        fi
                    done
                fi
            fi
            return 1
        fi
    fi

    # Phase 4: API rate limit check with exponential backoff
    # Moved from call_ai to ensure all entry points are protected
    # Get fallback AI for rate limiting scenarios
    local rate_limit_fallback_ai
    rate_limit_fallback_ai=$(get_ai_fallback "$ai_name" 2>/dev/null || echo "")

    if ! ensure_rate_limit_compliance "$ai_name"; then
        # Instead of immediate failure, try fallback if available
        if [[ -n "$rate_limit_fallback_ai" ]]; then
            log_info "[$ai_name] Rate limit exceeded, switching to fallback AI: $rate_limit_fallback_ai"
            # Call the fallback with the same parameters
            call_ai_with_context "$rate_limit_fallback_ai" "$context" "$timeout" "$output_file" "$fallback_chain"
            return $?  # Return the result of the fallback call
        else
            log_warning "[$ai_name] Rate limit exceeded and no fallback available, but attempting to proceed"
            # Continue with original AI but log warning
        fi
    fi

    # Phase 1: Circuit Breaker check (Task 1.3 - 2025-11-29)
    # Skip AI if circuit is OPEN, proceed to fallback
    if [[ "${ENABLE_CIRCUIT_BREAKER:-true}" == "true" ]]; then
        if ! circuit_breaker_check "$ai_name"; then
            # Circuit is OPEN, try fallback if available
            local circuit_breaker_fallback_ai
            circuit_breaker_fallback_ai=$(get_ai_fallback "$ai_name" 2>/dev/null || echo "")

            if [[ -n "$circuit_breaker_fallback_ai" ]]; then
                log_info "[$ai_name] Circuit breaker OPEN, switching to fallback AI: $circuit_breaker_fallback_ai"
                # Call the fallback with the same parameters
                call_ai_with_context "$circuit_breaker_fallback_ai" "$context" "$timeout" "$output_file" "$fallback_chain"
                return $?  # Return the result of the fallback call
            else
                log_warning "[$ai_name] Circuit breaker OPEN and no fallback available, but attempting to proceed"
                # Continue execution instead of blocking completely
            fi
        fi
    fi

    # Only execute AI call if circuit breaker allowed it (exit_code not pre-set)
    if [[ $exit_code -eq 0 ]]; then
        # Log API call (except for fallbacks which are logged separately as warnings)
        if [[ -z "$fallback_chain" ]]; then
            log_api_call "$ai_name" "call_ai_with_context"
        else
            log_api_call "$ai_name" "call_ai_with_context (fallback)"
        fi

        # Phase 0 Implementation (2025-11-29): Exponential Backoff Retry
        # Feature flags:
        #   - ENABLE_EXPONENTIAL_BACKOFF (default: true) - Use 7AI consensus exponential backoff
        #   - ENABLE_FAILURE_RETRY (legacy) - Use old retry policy
        if [[ "${ENABLE_EXPONENTIAL_BACKOFF:-true}" == "true" ]]; then
            # NEW: Use exponential backoff retry (7AI consensus implementation)
            # This replaces the legacy retry policy with optimized backoff: 2s→4s→8s→16s→32s + Jitter
            exponential_backoff_retry "$ai_name" "$context" "$timeout" "$output_file"
            exit_code=$?
        elif [[ "${ENABLE_FAILURE_RETRY:-false}" == "true" ]]; then
            # LEGACY: Use old retry policy (for backward compatibility)
            execute_with_retry_policy "$ai_name" call_ai_with_context_internal "$ai_name" "$context" "$timeout" "$output_file"
            exit_code=$?
        else
            # Original implementation without retry
            call_ai_with_context_original "$ai_name" "$context" "$timeout" "$output_file"
            exit_code=$?
        fi

        # Phase 1: Record result for circuit breaker
        if [[ "${ENABLE_CIRCUIT_BREAKER:-true}" == "true" ]]; then
            if [[ $exit_code -eq 0 ]]; then
                circuit_breaker_record_success "$ai_name"
            else
                circuit_breaker_record_failure "$ai_name"
            fi
        fi
    fi

    # Auto-fallback mechanism (2025-11-27)
    # If primary AI fails and fallback is enabled, try fallback AI(s)
    # Only attempt fallback if this AI hasn't been in the fallback chain already to prevent circular loops
    if [[ $exit_code -ne 0 ]] && [[ "${ENABLE_AI_FALLBACK:-true}" == "true" ]]; then
        local primary_exit_code="$exit_code"  # Store original exit code for logging
        local fallback_ais
        fallback_ais=$(get_fallback_ais "$ai_name")

        if [[ -n "$fallback_ais" ]]; then
            # Convert space-separated list to array
            local fallback_array=($fallback_ais)

            # Check if current AI is already in the fallback chain to prevent circular fallbacks
            if [[ " $fallback_chain " =~ " $ai_name " ]]; then
                log_warning "[$ai_name] Circular fallback detected (chain: $fallback_chain), skipping fallback"
                return $exit_code  # Don't try fallbacks if we've already tried this AI
            fi

            # Add current AI to the fallback chain for subsequent calls
            local updated_fallback_chain="$fallback_chain $ai_name"

            for fallback_ai in "${fallback_array[@]}"; do
                # Defensive check: prevent AI from falling back to itself
                if [[ "$fallback_ai" == "$ai_name" ]]; then
                    log_debug "[$ai_name] Skipping fallback to self, continuing to next fallback option"
                    continue
                fi

                # Defensive check: prevent AI from falling back to a previous AI in the chain
                if [[ " $fallback_chain " =~ " $fallback_ai " ]]; then
                    log_debug "[$ai_name] Skipping fallback to [$fallback_ai] (already in chain: $fallback_chain), continuing to next fallback option"
                    continue
                fi

                log_warning "[$ai_name] Failed (exit_code=$primary_exit_code), falling back to [$fallback_ai] (chain: $updated_fallback_chain)"

                # Call with fallback AI, passing the updated fallback chain to prevent circular fallbacks
                call_ai_with_context "$fallback_ai" "$context" "$timeout" "$output_file" "$updated_fallback_chain"
                exit_code=$?

                if [[ $exit_code -eq 0 ]]; then
                    log_info "[$fallback_ai] Fallback for [$ai_name] succeeded (original failure: $primary_exit_code, chain: $updated_fallback_chain)"
                    break  # Success, exit the fallback loop
                else
                    log_error "[$fallback_ai] Fallback for [$ai_name] failed (exit_code=$exit_code, original failure: $primary_exit_code, chain: $updated_fallback_chain)"
                    # Continue to next fallback in the chain
                fi
            done

            if [[ $exit_code -ne 0 ]]; then
                log_error "All fallback options exhausted for [$ai_name] (chain: $fallback_chain), all fallback AIs failed. Original failure: exit_code=$primary_exit_code"
            else
                log_info "Fallback mechanism successful: [$fallback_ai] completed work for [$ai_name] (original failure: $primary_exit_code, chain: $updated_fallback_chain)"
            fi
        fi
    fi

    return $exit_code
}

# Export functions for use in subshells (required for parallel execution)
export -f ensure_rate_limit_compliance
export -f call_ai_with_context
export -f call_ai_with_context_original
export -f call_ai_with_context_internal
export -f call_ai
export -f create_secure_prompt_file
export -f cleanup_prompt_file
export -f supports_file_input
export -f validate_timeout
export -f handle_cache
export -f process_large_prompt
export -f process_small_prompt
