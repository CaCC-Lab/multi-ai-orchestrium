#!/usr/bin/env bash
# failure-retry.sh - Failure retry policy implementation
# Part of Multi-AI Orchestration System

# Ensure the script is sourced, not executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    echo "ERROR: This script should be sourced, not executed directly" >&2
    exit 1
fi

# execute_with_retry_policy - Execute a command with retry policy
#
# Arguments:
#   $1 - AI name (for logging)
#   $2 - Function name to call
#   $3-$N - Arguments to pass to the function
#
# The retry policy implements exponential backoff for API calls that fail due to rate limiting
# or temporary network issues, with a maximum of 3 retries and increasing delays.
execute_with_retry_policy() {
    local ai_name="$1"
    shift  # Remove AI name from arguments
    local func_name="$1"
    shift  # Remove function name from arguments
    
    local max_attempts="${RETRY_MAX_ATTEMPTS:-3}"
    local base_delay="${RETRY_BASE_DELAY:-2}"  # Start with 2 seconds
    local attempt=1
    
    while [[ $attempt -le $max_attempts ]]; do
        if "$func_name" "$@"; then
            # Success - exit the retry loop
            return 0
        else
            local exit_code=$?
            
            if [[ $attempt -eq $max_attempts ]]; then
                # Last attempt failed, exit with the failure code
                return $exit_code
            fi
            
            # Calculate delay using exponential backoff: base_delay * (2^(attempt-1))
            local delay=$((base_delay * (2 ** (attempt - 1))))
            
            log_warning "[$ai_name] attempt $attempt failed (exit code: $exit_code), retrying in ${delay}s..."
            
            # Wait for the calculated delay before the next attempt
            sleep "$delay"
            
            ((attempt++))
        fi
    done
    
    return 1  # Should not reach here if loop works properly
}

# Export the function so it's available to parent shell
export -f execute_with_retry_policy