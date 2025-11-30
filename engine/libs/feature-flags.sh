#!/usr/bin/env bash
# Multi-AI Orchestrium Feature Flags Library
# Version: 1.0.0
#
# Usage:
#   source "$PROJECT_ROOT/scripts/lib/feature-flags.sh"
#
#   if is_feature_enabled "new_log_structure"; then
#       # Use new log structure
#   else
#       # Use legacy log structure
#   fi
#
# Environment variable overrides take precedence over YAML config:
#   ENABLE_NEW_LOG_STRUCTURE=true ./script.sh

# Ensure PROJECT_ROOT is set
if [[ -z "${PROJECT_ROOT:-}" ]]; then
    PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
fi

# Feature flags configuration file
FEATURE_FLAGS_CONFIG="${PROJECT_ROOT}/config/feature-flags.yaml"

# Cache for loaded flags (associative array)
declare -gA _FEATURE_FLAGS_CACHE

# Load feature flags from YAML config
# This is called once when the library is sourced
_load_feature_flags() {
    # Check if yq is available
    if ! command -v yq &>/dev/null; then
        # Fallback: all features disabled if yq not available
        return 0
    fi

    # Check if config file exists
    if [[ ! -f "$FEATURE_FLAGS_CONFIG" ]]; then
        return 0
    fi

    # Load each flag from YAML
    local flags
    flags=$(yq -r '.flags | keys | .[]' "$FEATURE_FLAGS_CONFIG" 2>/dev/null || echo "")

    for flag in $flags; do
        local enabled
        enabled=$(yq -r ".flags.${flag}.enabled" "$FEATURE_FLAGS_CONFIG" 2>/dev/null || echo "false")
        _FEATURE_FLAGS_CACHE["$flag"]="$enabled"
    done
}

# Check if a feature is enabled
# Arguments:
#   $1 - Feature name (e.g., "new_log_structure")
# Returns:
#   0 if enabled, 1 if disabled
is_feature_enabled() {
    local feature_name="$1"

    # Check environment variable override first
    local env_var_name
    case "$feature_name" in
        new_log_structure)
            env_var_name="ENABLE_NEW_LOG_STRUCTURE"
            ;;
        new_cli_layer)
            env_var_name="ENABLE_NEW_CLI_LAYER"
            ;;
        new_engine_layer)
            env_var_name="ENABLE_NEW_ENGINE_LAYER"
            ;;
        unified_review_engine)
            env_var_name="ENABLE_UNIFIED_REVIEW_ENGINE"
            ;;
        unified_ai_wrapper)
            env_var_name="ENABLE_UNIFIED_AI_WRAPPER"
            ;;
        *)
            env_var_name=""
            ;;
    esac

    # Environment variable takes precedence
    if [[ -n "$env_var_name" ]]; then
        local env_value="${!env_var_name:-}"
        if [[ "$env_value" == "true" || "$env_value" == "1" ]]; then
            return 0
        elif [[ "$env_value" == "false" || "$env_value" == "0" ]]; then
            return 1
        fi
    fi

    # Fall back to YAML config
    local cached_value="${_FEATURE_FLAGS_CACHE[$feature_name]:-}"
    if [[ "$cached_value" == "true" ]]; then
        return 0
    fi

    return 1
}

# Get the path for log directory based on feature flag
# Arguments:
#   $1 - AI name (e.g., "claude", "gemini")
# Returns:
#   Path to log directory
get_log_dir() {
    local ai_name="$1"
    local date_str
    date_str=$(date +%Y%m%d)

    if is_feature_enabled "new_log_structure"; then
        echo "${PROJECT_ROOT}/data/logs/reviews/${date_str}/${ai_name}"
    else
        echo "${PROJECT_ROOT}/logs/${ai_name}-reviews"
    fi
}

# Get the path for wrapper script based on feature flag
# Arguments:
#   $1 - AI name (e.g., "claude", "gemini")
# Returns:
#   Path to wrapper script
get_wrapper_path() {
    local ai_name="$1"

    if is_feature_enabled "new_cli_layer"; then
        echo "${PROJECT_ROOT}/cli/wrappers/${ai_name}-wrapper.sh"
    else
        echo "${PROJECT_ROOT}/bin/${ai_name}-wrapper.sh"
    fi
}

# Get the path for orchestration script based on feature flag
# Returns:
#   Path to orchestration script
get_orchestrate_path() {
    if is_feature_enabled "new_engine_layer"; then
        echo "${PROJECT_ROOT}/engine/orchestration/orchestrate.sh"
    else
        echo "${PROJECT_ROOT}/scripts/orchestrate/orchestrate-multi-ai.sh"
    fi
}

# Initialize: Load feature flags when library is sourced
_load_feature_flags

# Export functions
export -f is_feature_enabled
export -f get_log_dir
export -f get_wrapper_path
export -f get_orchestrate_path
