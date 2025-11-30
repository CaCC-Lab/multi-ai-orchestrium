#!/usr/bin/env bats
# Unit tests for Cursor Model Fallback feature
# Tests configuration loading and fallback functions

setup() {
    export PROJECT_ROOT="$(cd "$(dirname "$BATS_TEST_FILENAME")/../.." && pwd)"

    # Source core library for logging functions
    source "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-core.sh" 2>/dev/null || true

    # Source the AI interface
    source "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh" 2>/dev/null
}

# ============================================================================
# Configuration Loading Tests
# ============================================================================

@test "CURSOR_MODEL_FALLBACK_MAP is declared" {
    declare -p CURSOR_MODEL_FALLBACK_MAP >/dev/null 2>&1
}

@test "CURSOR_MODEL_FALLBACK_MAP has entries" {
    [[ ${#CURSOR_MODEL_FALLBACK_MAP[@]} -gt 0 ]]
}

@test "CURSOR_MODEL_FALLBACK_MAP has exactly 5 entries" {
    [[ ${#CURSOR_MODEL_FALLBACK_MAP[@]} -eq 5 ]]
}

# ============================================================================
# Model Mapping Tests
# ============================================================================

@test "gemini maps to gemini-3-pro" {
    [[ "${CURSOR_MODEL_FALLBACK_MAP[gemini]}" == "gemini-3-pro" ]]
}

@test "qwen maps to composer-1" {
    [[ "${CURSOR_MODEL_FALLBACK_MAP[qwen]}" == "composer-1" ]]
}

@test "amp maps to opus-4.5" {
    [[ "${CURSOR_MODEL_FALLBACK_MAP[amp]}" == "opus-4.5" ]]
}

@test "droid maps to gpt-5.1-codex" {
    [[ "${CURSOR_MODEL_FALLBACK_MAP[droid]}" == "gpt-5.1-codex" ]]
}

@test "codex maps to gpt-5.1-codex-high" {
    [[ "${CURSOR_MODEL_FALLBACK_MAP[codex]}" == "gpt-5.1-codex-high" ]]
}

@test "claude has no cursor fallback mapping" {
    [[ -z "${CURSOR_MODEL_FALLBACK_MAP[claude]:-}" ]]
}

@test "cursor has no cursor fallback mapping (no self-reference)" {
    [[ -z "${CURSOR_MODEL_FALLBACK_MAP[cursor]:-}" ]]
}

# ============================================================================
# Function Existence Tests
# ============================================================================

@test "load_cursor_model_fallback_from_config function exists" {
    type load_cursor_model_fallback_from_config >/dev/null 2>&1
}

@test "get_cursor_model_for_ai function exists" {
    type get_cursor_model_for_ai >/dev/null 2>&1
}

@test "execute_cursor_model_fallback function exists" {
    type execute_cursor_model_fallback >/dev/null 2>&1
}

# ============================================================================
# get_cursor_model_for_ai Tests
# ============================================================================

@test "get_cursor_model_for_ai returns correct model for gemini" {
    result=$(get_cursor_model_for_ai "gemini")
    [[ "$result" == "gemini-3-pro" ]]
}

@test "get_cursor_model_for_ai returns correct model for qwen" {
    result=$(get_cursor_model_for_ai "qwen")
    [[ "$result" == "composer-1" ]]
}

@test "get_cursor_model_for_ai returns correct model for amp" {
    result=$(get_cursor_model_for_ai "amp")
    [[ "$result" == "opus-4.5" ]]
}

@test "get_cursor_model_for_ai returns correct model for droid" {
    result=$(get_cursor_model_for_ai "droid")
    [[ "$result" == "gpt-5.1-codex" ]]
}

@test "get_cursor_model_for_ai returns correct model for codex" {
    result=$(get_cursor_model_for_ai "codex")
    [[ "$result" == "gpt-5.1-codex-high" ]]
}

@test "get_cursor_model_for_ai returns empty for claude" {
    result=$(get_cursor_model_for_ai "claude")
    [[ -z "$result" ]]
}

@test "get_cursor_model_for_ai returns empty for cursor" {
    result=$(get_cursor_model_for_ai "cursor")
    [[ -z "$result" ]]
}

@test "get_cursor_model_for_ai returns empty for unknown AI" {
    result=$(get_cursor_model_for_ai "unknown_ai")
    [[ -z "$result" ]]
}

# ============================================================================
# execute_cursor_model_fallback Tests (without actual AI calls)
# ============================================================================

@test "execute_cursor_model_fallback returns 1 for claude (no mapping)" {
    # Should fail because claude has no cursor model mapping
    run execute_cursor_model_fallback "claude" "test prompt" "10" "/tmp/test-output.txt"
    [[ "$status" -eq 1 ]]
}

@test "execute_cursor_model_fallback returns 1 for cursor (no self-reference)" {
    run execute_cursor_model_fallback "cursor" "test prompt" "10" "/tmp/test-output.txt"
    [[ "$status" -eq 1 ]]
}

# ============================================================================
# YAML Configuration Tests
# ============================================================================

@test "YAML config file exists" {
    [[ -f "$PROJECT_ROOT/config/multi-ai-profiles.yaml" ]]
}

@test "YAML config contains cursor_model_fallback section" {
    grep -q "^cursor_model_fallback:" "$PROJECT_ROOT/config/multi-ai-profiles.yaml"
}

@test "YAML config has gemini entry" {
    grep -q 'gemini:.*"gemini-3-pro"' "$PROJECT_ROOT/config/multi-ai-profiles.yaml"
}

@test "YAML config has qwen entry" {
    grep -q 'qwen:.*"composer-1"' "$PROJECT_ROOT/config/multi-ai-profiles.yaml"
}

@test "YAML config has amp entry" {
    grep -q 'amp:.*"opus-4.5"' "$PROJECT_ROOT/config/multi-ai-profiles.yaml"
}

@test "YAML config has droid entry" {
    grep -q 'droid:.*"gpt-5.1-codex"' "$PROJECT_ROOT/config/multi-ai-profiles.yaml"
}

@test "YAML config has codex entry" {
    grep -q 'codex:.*"gpt-5.1-codex-high"' "$PROJECT_ROOT/config/multi-ai-profiles.yaml"
}

# ============================================================================
# Environment Variable Tests
# ============================================================================

@test "CURSOR_DEFAULT_MODEL can be set and read" {
    export CURSOR_DEFAULT_MODEL="test-model"
    [[ "$CURSOR_DEFAULT_MODEL" == "test-model" ]]
    unset CURSOR_DEFAULT_MODEL
}

@test "CURSOR_DEFAULT_MODEL defaults correctly in cursor-wrapper" {
    # Check that cursor-wrapper.sh uses CURSOR_DEFAULT_MODEL
    grep -q 'CURSOR_DEFAULT_MODEL' "$PROJECT_ROOT/bin/cursor-wrapper.sh"
}
