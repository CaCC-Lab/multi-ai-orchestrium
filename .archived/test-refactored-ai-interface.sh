#!/usr/bin/env bash
# Test version of refactored Multi-AI AI Interface Library (without external dependencies)
# Purpose: To verify the refactored structure without external dependencies

set -euo pipefail

# Simple logging functions for testing
log_info() { echo "[INFO] $*" >&2; }
log_warning() { echo "[WARNING] $*" >&2; }
log_error() { echo "[ERROR] $*" >&2; }
log_debug() { echo "[DEBUG] $*" >&2; }
log_structured_error() { 
    echo "[STRUCTURED_ERROR] Title: $1" >&2
    echo "[STRUCTURED_ERROR] Reason: $2" >&2
    echo "[STRUCTURED_ERROR] Resolution: $3" >&2
}
log_success() { echo "[SUCCESS] $*" >&2; }

# Mock functions for cache (since they might not exist)
get_cache_key() { echo "test-cache-key"; }
check_cache() { return 1; }  # Return 1 to simulate cache miss
load_from_cache() { return 1; }  # Return 1 to simulate failure
save_to_cache() { return 0; }  # Return 0 to simulate success

# Mock function for retry policy
execute_with_retry_policy() {
    "$3" "$4" "$5" "$6" "$7"  # Call the original function
    return $?
}

# Define color constants if not available
GREEN="${GREEN:-\033[0;32m}"
RED="${RED:-\033[0;31m}"
NC="${NC:-\033[0m}"

# Define ALL_AIS for testing
ALL_AIS="gemini qwen codex cursor amp droid claude"

# ============================================================================
# Configuration Section
# ============================================================================

# Global configuration variables
readonly SIZE_THRESHOLD=1024  # 1KB threshold for file-based input
readonly API_RATE_LIMIT="${API_RATE_LIMIT:-4000}"
readonly API_CALL_LOG_DIR="${PROJECT_ROOT:-.}/.cache"
API_CALL_LOG="${API_CALL_LOG_DIR}/api-calls-$(date +%Y%m%d).log"
ENABLE_AI_FALLBACK="${ENABLE_AI_FALLBACK:-true}"

# Default fallback mapping
declare -gA AI_FALLBACK_MAP=(
    ["codex"]="claude"
    ["qwen"]="droid"
    ["droid"]="qwen"
    ["cursor"]="claude"
    ["gemini"]="claude"
    ["amp"]="gemini"
    ["claude"]="gemini"
)

# ============================================================================
# Configuration Loading Module
# ============================================================================

load_fallback_map_from_config() {
    local config_file="${PROJECT_ROOT:-.}/config/multi-ai-profiles.yaml"

    if [[ -f "$config_file" ]]; then
        parse_fallback_config "$config_file"
    else
        log_warning "Configuration file not found: $config_file, using default fallbacks"
    fi
}

parse_fallback_config() {
    local config_file="$1"
    local fallback_entries
    fallback_entries=$(extract_fallback_entries "$config_file") || return 0

    local temp_file
    temp_file=$(mktemp)
    echo "declare -gA AI_FALLBACK_MAP=(" > "$temp_file"

    while IFS= read -r line; do
        if [[ -n "$line" && "$line" != *"#"* ]]; then
            process_config_line "$line" "$temp_file"
        fi
    done <<< "$fallback_entries"

    echo ")" >> "$temp_file"
    source "$temp_file"
    rm -f "$temp_file"
    log_info "Loaded AI fallback mappings from config: $config_file"
}

extract_fallback_entries() {
    local config_file="$1"
    sed -n '/^ai_fallbacks:/,$p' "$config_file" | \
    sed '/^ai_settings:/,$d' | \
    grep -E "^[[:space:]]*[a-z]+:" | \
    grep -v "ai_fallbacks:" | \
    sed 's/^[[:space:]]*\([^:]*\): "\([^\"]*\)".*/\1 \2/'
}

process_config_line() {
    local line="$1"
    local temp_file="$2"
    local ai_name fallback_ai
    read -r ai_name fallback_ai <<< "$line"
    if [[ -n "$ai_name" && -n "$fallback_ai" ]]; then
        echo "    [\"$ai_name\"]=\"$fallback_ai\"" >> "$temp_file"
    fi
}

get_fallback_ais() {
    local primary_ai="$1"
    echo "${AI_FALLBACK_MAP[$primary_ai]:-}"
}

get_fallback_ai() {
    local primary_ai="$1"
    local fallback_ais
    fallback_ais=$(get_fallback_ais "$primary_ai")

    if [[ -n "$fallback_ais" ]]; then
        echo "$fallback_ais" | awk '{print $1}'
    else
        echo ""
    fi
}

# ============================================================================
# API Rate Limiting Module
# ============================================================================

init_api_call_log() {
    mkdir -p -m 700 "$API_CALL_LOG_DIR" 2>/dev/null || {
        log_warning "Failed to create API call log directory: $API_CALL_LOG_DIR"
        return 1
    }

    chmod 700 "$API_CALL_LOG_DIR" 2>/dev/null || {
        log_warning "Failed to set secure permissions (700) on: $API_CALL_LOG_DIR"
    }

    return 0
}

check_api_rate_limit() {
    local current_hour
    current_hour=$(date +%Y%m%d-%H)

    touch "$API_CALL_LOG" 2>/dev/null || return 0

    local calls_this_hour
    calls_this_hour=$(grep -c "^$current_hour" "$API_CALL_LOG" 2>/dev/null || echo 0)
    calls_this_hour=$(echo "$calls_this_hour" | tr -d '\n\r ')

    if [ "${calls_this_hour:-0}" -ge "$API_RATE_LIMIT" ]; then
        log_warning "API rate limit approaching ($calls_this_hour/$API_RATE_LIMIT calls this hour)"
        return 1
    fi

    log_debug "API rate limit OK: $calls_this_hour/$API_RATE_LIMIT calls this hour"
    return 0
}

log_api_call() {
    local ai="$1"
    local operation="${2:-API call}"
    local timestamp
    timestamp=$(date +%Y%m%d-%H:%M:%S)

    init_api_call_log
    echo "$timestamp $ai $operation" >> "$API_CALL_LOG" 2>/dev/null || {
        log_warning "Failed to log API call to: $API_CALL_LOG"
    }
}

# ============================================================================
# AI Availability Module
# ============================================================================

check_ai_available() {
    local ai=$1
    case $ai in
        gemini) command -v gemini >/dev/null 2>&1 ;;
        qwen) command -v qwen >/dev/null 2>&1 ;;
        codex) command -v codex >/dev/null 2>&1 ;;
        cursor) command -v cursor-agent >/dev/null 2>&1 ;;
        amp) command -v amp >/dev/null 2>&1 ;;
        droid) command -v droid >/dev/null 2>&1 ;;
        claude) return 0 ;;  # Claude is integrated in this CLI
        *) return 1 ;;
    esac
}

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

check_multi_ai_tools() {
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
# File-Based Prompt Module
# ============================================================================

supports_file_input() {
    local ai_name="$1"
    case "$ai_name" in
        claude|codex|gemini|droid|qwen|cursor|amp)
            return 1  # Use stdin redirect for now
            ;;
        *)
            log_warning "Unknown AI: $ai_name, assuming stdin support"
            return 1
            ;;
    esac
}

create_secure_prompt_file() {
    local ai_name="$1"
    local content="$2"

    local prompt_file
    prompt_file=$(mktemp "${TMPDIR:-/tmp}/prompt-${ai_name}-XXXXXX") || {
        log_error "Failed to create temporary file for $ai_name"
        return 1
    }

    chmod 600 "$prompt_file" || {
        log_error "Failed to set permissions on $prompt_file"
        rm -f "$prompt_file"
        return 1
    }

    echo "$content" > "$prompt_file" || {
        log_error "Failed to write content to $prompt_file"
        rm -f "$prompt_file"
        return 1
    }

    echo "$prompt_file"
    return 0
}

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

# ============================================================================
# Validation Module
# ============================================================================

validate_timeout() {
    local timeout_val="$1"
    local ai_name_val="$2"
    local default_timeout="${3:-300}"

    local numeric_val=""
    if [[ "$timeout_val" =~ ^([0-9]+) ]]; then
        numeric_val="${BASH_REMATCH[1]}"
    fi

    if [[ -n "$numeric_val" ]] && ((numeric_val >= 1 && numeric_val <= 3600)); then
        echo "$numeric_val"
        return 0
    fi

    if command -v log_error >/dev/null 2>&1; then
        log_error "[$ai_name_val] Invalid timeout value: '$timeout_val'. Using default: ${default_timeout}s"
    else
        echo "WARNING: [$ai_name_val] Invalid timeout value: '$timeout_val'. Using default: ${default_timeout}s" >&2
    fi
    echo "$default_timeout"
    return 0
}

# ============================================================================
# AI Calling Module
# ============================================================================

call_ai_with_context() {
    local ai_name="$1"
    local context="$2"
    local timeout="${3:-300}"
    local output_file="${4:-}"
    local is_fallback_call="${5:-false}"
    local exit_code=0

    # Feature Flag check for failure retry
    if [[ "${ENABLE_FAILURE_RETRY:-false}" == "true" ]]; then
        # Use retry policy
        execute_with_retry_policy "$ai_name" call_ai_with_context_internal "$ai_name" "$context" "$timeout" "$output_file"
        exit_code=$?
    else
        # Original implementation without retry
        call_ai_with_context_original "$ai_name" "$context" "$timeout" "$output_file"
        exit_code=$?
    fi

    # Auto-fallback mechanism (2025-11-27)
    # If primary AI fails and fallback is enabled, try fallback AI(s)
    # Only attempt fallback if this is not already a fallback call to prevent infinite loops
    if [[ $exit_code -ne 0 ]] && [[ "${ENABLE_AI_FALLBACK:-true}" == "true" ]] && [[ "$is_fallback_call" == "false" ]]; then
        exit_code=$(handle_fallback "$ai_name" "$context" "$timeout" "$output_file" "$exit_code")
    fi

    return $exit_code
}

handle_fallback() {
    local primary_ai="$1"
    local context="$2"
    local timeout="$3"
    local output_file="$4"
    local original_exit_code="$5"
    local exit_code=$original_exit_code

    local fallback_ais
    fallback_ais=$(get_fallback_ais "$primary_ai")

    if [[ -n "$fallback_ais" ]]; then
        local fallback_array=($fallback_ais)

        for fallback_ai in "${fallback_array[@]}"; do
            log_warning "[$primary_ai] Failed (exit_code=$exit_code), falling back to [$fallback_ai]"
            call_ai_with_context "$fallback_ai" "$context" "$timeout" "$output_file" true
            exit_code=$?

            if [[ $exit_code -eq 0 ]]; then
                log_info "[$fallback_ai] Fallback succeeded"
                break
            else
                log_error "[$fallback_ai] Fallback failed (exit_code=$exit_code)"
            fi
        done

        if [[ $exit_code -ne 0 ]]; then
            log_error "All fallback options exhausted for [$primary_ai], all fallback AIs failed"
        fi
    fi

    return $exit_code
}

# Main AI calling function - processes small prompts (command-line) and large prompts (file-based)
call_ai_with_context_internal() {
    local ai_name="$1"
    local context="$2"
    local timeout_seconds="${3:-300}"
    local output_file="${4:-}"
    
    timeout_seconds=$(validate_timeout "$timeout_seconds" "$ai_name" 300)
    
    # Handle caching if enabled
    if [ -n "$output_file" ] && [ "${AI_CACHE_ENABLED:-1}" = "1" ]; then
        if handle_cache_hit "$ai_name" "$context" "$output_file"; then
            return 0
        fi
    fi

    local context_size=${#context}

    # Route based on context size
    if [ "$context_size" -gt "$SIZE_THRESHOLD" ]; then
        call_large_prompt "$ai_name" "$context" "$timeout_seconds" "$output_file"
    else
        call_small_prompt "$ai_name" "$context" "$timeout_seconds" "$output_file"
    fi
}

call_ai_with_context_original() {
    local ai_name="$1"
    local context="$2"
    local timeout_seconds="${3:-300}"
    local output_file="${4:-}"
    
    timeout_seconds=$(validate_timeout "$timeout_seconds" "$ai_name" 300)
    
    # Handle caching if enabled
    if [ -n "$output_file" ] && [ "${AI_CACHE_ENABLED:-1}" = "1" ]; then
        if handle_cache_hit "$ai_name" "$context" "$output_file"; then
            return 0
        fi
    fi

    local context_size=${#context}

    # Route based on context size
    if [ "$context_size" -gt "$SIZE_THRESHOLD" ]; then
        call_large_prompt "$ai_name" "$context" "$timeout_seconds" "$output_file"
    else
        call_small_prompt "$ai_name" "$context" "$timeout_seconds" "$output_file"
    fi
}

handle_cache_hit() {
    local ai_name="$1"
    local context="$2"
    local output_file="$3"
    
    local cache_key
    cache_key=$(get_cache_key "$ai_name" "$context" 2>/dev/null) || return 1

    if [ -n "$cache_key" ] && check_cache "$cache_key"; then
        if load_from_cache "$cache_key" "$output_file"; then
            log_info "[$ai_name] Using cached result (key: ${cache_key:0:16}...)"
            return 0
        fi
    fi
    return 1
}

call_large_prompt() {
    local ai_name="$1"
    local context="$2"
    local timeout_seconds="$3"
    local output_file="$4"
    local exit_code=0

    log_info "[$ai_name] Large prompt detected (${#context}B > ${SIZE_THRESHOLD}B), using file-based input"

    local prompt_file
    if ! prompt_file=$(create_secure_prompt_file "$ai_name" "$context"); then
        log_structured_error \
            "[$ai_name] Failed to create temporary file for large prompt" \
            "Disk space, permissions, or /tmp not writable" \
            "Check: df -h /tmp && ls -ld /tmp. Falling back to truncated (${SIZE_THRESHOLD}B) prompt"
        
        local truncated="${context:0:$SIZE_THRESHOLD}"
        call_ai "$ai_name" "$truncated" "$timeout_seconds" "$output_file"
        return $?
    fi

    trap "cleanup_prompt_file '$prompt_file'" EXIT INT TERM

    if [ -f "$PROJECT_ROOT/bin/${ai_name}-wrapper.sh" ]; then
        exit_code=$(execute_with_wrapper "$ai_name" "$prompt_file" "$timeout_seconds" "$output_file" "file")
    else
        log_warning "[$ai_name] Wrapper not found, using direct CLI with stdin"
        exit_code=$(execute_direct_cli "$ai_name" "$prompt_file" "$timeout_seconds" "$output_file" "stdin")
    fi

    cleanup_prompt_file "$prompt_file"
    trap - EXIT INT TERM

    # Log routing decision for metrics
    if [ -n "${VIBE_LOGGER_ENABLED:-}" ]; then
        log_info "[$ai_name] File-based routing: size=${#context}B, exit_code=$exit_code"
    fi

    handle_cache_save "$ai_name" "$context" "$output_file" "$exit_code"
    return $exit_code
}

call_small_prompt() {
    local ai_name="$1"
    local context="$2"
    local timeout_seconds="$3"
    local output_file="$4"
    local exit_code=0

    log_info "[$ai_name] Small prompt (${#context}B), using command-line arguments"

    check_ai_with_details "$ai_name" || return 1

    if [ -f "$PROJECT_ROOT/bin/${ai_name}-wrapper.sh" ]; then
        exit_code=$(execute_with_wrapper "$ai_name" "$context" "$timeout_seconds" "$output_file" "prompt")
    else
        log_warning "[$ai_name] Wrapper not found, using direct CLI"
        exit_code=$(execute_direct_cli "$ai_name" "$context" "$timeout_seconds" "$output_file" "prompt")
    fi

    handle_cache_save "$ai_name" "$context" "$output_file" "$exit_code"
    return $exit_code
}

execute_with_wrapper() {
    local ai_name="$1"
    local input_data="$2"  # Either context string or prompt file path
    local timeout_seconds="$3"
    local output_file="$4"
    local input_type="$5"  # "file", "prompt", or "stdin"
    
    local wrapper_script="$PROJECT_ROOT/bin/${ai_name}-wrapper.sh"
    local exit_code=0

    (
        export WRAPPER_NON_INTERACTIVE="${WRAPPER_NON_INTERACTIVE:-1}"
        
        case "$input_type" in
            "file")
                if supports_file_input "$ai_name"; then
                    if [ -n "$output_file" ]; then
                        timeout "$timeout_seconds" "$wrapper_script" --prompt-file "$input_data" > "$output_file" 2>&1
                    else
                        timeout "$timeout_seconds" "$wrapper_script" --prompt-file "$input_data" 2>&1
                    fi
                else
                    if [ -n "$output_file" ]; then
                        WRAPPER_SKIP_TIMEOUT=1 timeout "$timeout_seconds" "$wrapper_script" --stdin < "$input_data" > "$output_file" 2>&1
                    else
                        WRAPPER_SKIP_TIMEOUT=1 timeout "$timeout_seconds" "$wrapper_script" --stdin < "$input_data" 2>&1
                    fi
                fi
                ;;
            "prompt")
                if [ -n "$output_file" ]; then
                    WRAPPER_SKIP_TIMEOUT=1 timeout "$timeout_seconds" "$wrapper_script" --prompt "$input_data" > "$output_file" 2>&1
                else
                    WRAPPER_SKIP_TIMEOUT=1 timeout "$timeout_seconds" "$wrapper_script" --prompt "$input_data" 2>&1
                fi
                ;;
        esac
    )
    exit_code=$?
    return $exit_code
}

execute_direct_cli() {
    local ai_name="$1"
    local input_data="$2"  # Either context string or prompt file path
    local timeout_seconds="$3"
    local output_file="$4"
    local input_type="$5"  # "stdin" or "prompt"
    
    local exit_code=0

    case "$input_type" in
        "stdin")
            if [ -n "$output_file" ]; then
                timeout "$timeout_seconds" "$ai_name" < "$input_data" > "$output_file" 2>&1
            else
                timeout "$timeout_seconds" "$ai_name" < "$input_data" 2>&1
            fi
            ;;
        "prompt")
            if [ -n "$output_file" ]; then
                timeout "$timeout_seconds" "$ai_name" --prompt "$input_data" > "$output_file" 2>&1
            else
                timeout "$timeout_seconds" "$ai_name" --prompt "$input_data" 2>&1
            fi
            ;;
    esac
    exit_code=$?
    return $exit_code
}

handle_cache_save() {
    local ai_name="$1"
    local context="$2"
    local output_file="$3"
    local exit_code="$4"

    if [ "$exit_code" -eq 0 ] && [ -n "$output_file" ] && [ "${AI_CACHE_ENABLED:-1}" = "1" ]; then
        local cache_key
        cache_key=$(get_cache_key "$ai_name" "$context" 2>/dev/null) && [ -n "$cache_key" ] && \
            save_to_cache "$cache_key" "$output_file" 2>/dev/null || log_warning "[$ai_name] Failed to save cache"
    fi
}

# Unified AI call wrapper
call_ai() {
    local ai=$1
    local prompt=$2
    local timeout=${3:-300}
    local output_file=${4:-}

    check_ai_with_details "$ai" || return 1

    # API rate limit check with exponential backoff
    local retry_count=0
    local max_retries=3
    while ! check_api_rate_limit; do
        retry_count=$((retry_count + 1))

        if [ $retry_count -gt $max_retries ]; then
            log_error "API rate limit exceeded, maximum retries ($max_retries) reached"
            return 1
        fi

        local wait_time=$((300 * retry_count))
        log_info "API rate limit approaching. Waiting ${wait_time}s for cooldown (retry $retry_count/$max_retries)"
        sleep "$wait_time"
    done

    log_api_call "$ai" "call_ai"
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
    call_ai "$fallback_ai" "$prompt" "$timeout" "$output_file"
}

# Initialize the configuration
load_fallback_map_from_config

# Export functions for use in subshells
export -f call_ai_with_context
export -f call_ai_with_context_original
export -f call_ai_with_context_internal
export -f call_ai
export -f create_secure_prompt_file
export -f cleanup_prompt_file
export -f supports_file_input
export -f validate_timeout