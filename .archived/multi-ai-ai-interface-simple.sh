#!/usr/bin/env bash
# Simplified Multi-AI AI Interface Library
# Purpose: AI tool invocation and availability checking
# Responsibilities:
#   - AI availability checking (check_ai_available)
#   - Unified AI call wrapper (call_ai)
#   - Simple fallback mechanism for AI failures

set -euo pipefail

# ============================================================================
# Simple AI Fallback Mapping
# ============================================================================

declare -A AI_FALLBACK_MAP=(
    ["codex"]="claude"
    ["qwen"]="droid"
    ["droid"]="qwen"
    ["cursor"]="claude"
    ["gemini"]="claude"
    ["amp"]="gemini"
    ["claude"]="gemini"
)

get_fallback_ai() {
    local primary_ai="$1"
    echo "${AI_FALLBACK_MAP[$primary_ai]:-}"
}

# ============================================================================
# AI Availability Functions
# ============================================================================

check_ai_available() {
    local ai=$1
    case $ai in
        gemini|qwen|codex|claude|droid)
            command -v "$ai" >/dev/null 2>&1
            ;;
        cursor)
            command -v cursor-agent >/dev/null 2>&1
            ;;
        amp)
            command -v amp >/dev/null 2>&1
            ;;
        *)
            return 1
            ;;
    esac
}

check_ai_with_details() {
    local ai=$1

    if ! check_ai_available "$ai"; then
        echo "ERROR: AI tool '$ai' not found" >&2
        echo "Installation: "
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

# ============================================================================
# Simplified AI Call Functions
# ============================================================================

# Main function to call AI with basic functionality
call_ai() {
    local ai=$1
    local prompt=$2
    local timeout=${3:-300}
    local output_file=${4:-}
    
    if ! check_ai_available "$ai"; then
        echo "ERROR: AI tool '$ai' not available" >&2
        return 1
    fi
    
    # Determine if prompt is large and needs file-based input
    local prompt_size=${#prompt}
    local size_threshold=1024
    
    if [ "$prompt_size" -gt "$size_threshold" ]; then
        call_ai_large "$ai" "$prompt" "$timeout" "$output_file"
    else
        call_ai_small "$ai" "$prompt" "$timeout" "$output_file"
    fi
}

# Handle large prompts via temporary file
call_ai_large() {
    local ai="$1"
    local prompt="$2"
    local timeout="$3"
    local output_file="$4"
    
    # Create secure temporary file
    local temp_file
    temp_file=$(mktemp "${TMPDIR:-/tmp}/ai-prompt-XXXXXX") || {
        echo "ERROR: Failed to create temporary file" >&2
        return 1
    }
    
    # Set secure permissions
    chmod 600 "$temp_file" || {
        echo "ERROR: Failed to set permissions on temporary file" >&2
        rm -f "$temp_file"
        return 1
    }
    
    # Write prompt to file
    echo "$prompt" > "$temp_file" || {
        echo "ERROR: Failed to write to temporary file" >&2
        rm -f "$temp_file"
        return 1
    }
    
    # Execute AI call with file input
    local result
    if [ -n "$output_file" ]; then
        result=$(timeout "$timeout" "$ai" < "$temp_file" > "$output_file" 2>&1) || {
            rm -f "$temp_file"
            return 1
        }
    else
        result=$(timeout "$timeout" "$ai" < "$temp_file" 2>&1) || {
            rm -f "$temp_file"
            return 1
        }
    fi
    
    # Clean up
    rm -f "$temp_file"
    return 0
}

# Handle small prompts via command line
call_ai_small() {
    local ai="$1"
    local prompt="$2"
    local timeout="$3"
    local output_file="$4"
    
    if [ -n "$output_file" ]; then
        timeout "$timeout" "$ai" <<< "$prompt" > "$output_file" 2>&1
    else
        timeout "$timeout" "$ai" <<< "$prompt" 2>&1
    fi
}

# Call AI with simple fallback mechanism
call_ai_with_fallback() {
    local primary_ai=$1
    local fallback_ai=$2
    local prompt=$3
    local timeout=$4
    local output_file=$5

    if call_ai "$primary_ai" "$prompt" "$timeout" "$output_file"; then
        return 0
    fi

    echo "WARNING: [$primary_ai] failed, falling back to [$fallback_ai]" >&2
    call_ai "$fallback_ai" "$prompt" "$timeout" "$output_file"
}

# Simplified version with fallback that checks the global fallback map
call_ai_smart_fallback() {
    local ai="$1"
    local prompt="$2"
    local timeout="${3:-300}"
    local output_file="${4:-}"
    
    if call_ai "$ai" "$prompt" "$timeout" "$output_file"; then
        return 0
    fi
    
    # Try fallback AI if available
    local fallback_ai
    fallback_ai=$(get_fallback_ai "$ai")
    if [ -n "$fallback_ai" ]; then
        echo "INFO: [$ai] failed, trying fallback [$fallback_ai]" >&2
        call_ai "$fallback_ai" "$prompt" "$timeout" "$output_file"
    else
        return 1
    fi
}

# Export functions for external use
export -f call_ai
export -f call_ai_with_fallback
export -f call_ai_smart_fallback