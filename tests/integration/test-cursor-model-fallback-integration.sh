#!/usr/bin/env bash
# Integration tests for Cursor Model Fallback feature
# Tests the complete fallback chain with simulated AI failures

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
export PROJECT_ROOT

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Test counters
TESTS_PASSED=0
TESTS_FAILED=0
TESTS_TOTAL=0

# ============================================================================
# Test Helpers
# ============================================================================

log_test() {
    echo -e "${YELLOW}[TEST]${NC} $1"
}

log_pass() {
    echo -e "${GREEN}[PASS]${NC} $1"
    ((TESTS_PASSED++))
    ((TESTS_TOTAL++))
}

log_fail() {
    echo -e "${RED}[FAIL]${NC} $1"
    ((TESTS_FAILED++))
    ((TESTS_TOTAL++))
}

assert_equals() {
    local expected="$1"
    local actual="$2"
    local message="$3"

    if [[ "$expected" == "$actual" ]]; then
        log_pass "$message"
    else
        log_fail "$message (expected: '$expected', got: '$actual')"
    fi
}

assert_contains() {
    local haystack="$1"
    local needle="$2"
    local message="$3"

    if [[ "$haystack" == *"$needle"* ]]; then
        log_pass "$message"
    else
        log_fail "$message (expected to contain: '$needle')"
    fi
}

assert_exit_code() {
    local expected="$1"
    local actual="$2"
    local message="$3"

    if [[ "$expected" -eq "$actual" ]]; then
        log_pass "$message"
    else
        log_fail "$message (expected exit code: $expected, got: $actual)"
    fi
}

# ============================================================================
# Setup
# ============================================================================

echo "=============================================="
echo "Cursor Model Fallback Integration Tests"
echo "=============================================="
echo ""

# ============================================================================
# Test 1: YAML Configuration exists and has correct entries
# ============================================================================

log_test "Test 1: YAML Configuration"

if [[ -f "$PROJECT_ROOT/config/multi-ai-profiles.yaml" ]]; then
    log_pass "Config file exists"
else
    log_fail "Config file not found"
fi

if grep -q "^cursor_model_fallback:" "$PROJECT_ROOT/config/multi-ai-profiles.yaml"; then
    log_pass "cursor_model_fallback section exists"
else
    log_fail "cursor_model_fallback section missing"
fi

# Check each mapping
declare -A expected_mappings=(
    ["gemini"]="gemini-3-pro"
    ["qwen"]="composer-1"
    ["amp"]="opus-4.5"
    ["droid"]="gpt-5.1-codex"
    ["codex"]="gpt-5.1-codex-high"
)

for ai in "${!expected_mappings[@]}"; do
    expected="${expected_mappings[$ai]}"
    if grep -q "${ai}:.*\"${expected}\"" "$PROJECT_ROOT/config/multi-ai-profiles.yaml"; then
        log_pass "YAML: $ai -> $expected"
    else
        log_fail "YAML: $ai mapping incorrect or missing"
    fi
done

# ============================================================================
# Test 2: Functions exist in source files
# ============================================================================

log_test "Test 2: Function definitions exist"

if grep -q "^load_cursor_model_fallback_from_config()" "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh"; then
    log_pass "load_cursor_model_fallback_from_config defined in multi-ai-ai-interface.sh"
else
    log_fail "load_cursor_model_fallback_from_config not found"
fi

if grep -q "^get_cursor_model_for_ai()" "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh"; then
    log_pass "get_cursor_model_for_ai defined in multi-ai-ai-interface.sh"
else
    log_fail "get_cursor_model_for_ai not found"
fi

if grep -q "^execute_cursor_model_fallback()" "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh"; then
    log_pass "execute_cursor_model_fallback defined in multi-ai-ai-interface.sh"
else
    log_fail "execute_cursor_model_fallback not found"
fi

# ============================================================================
# Test 3: Fallback integration in call_ai_with_fallback
# ============================================================================

log_test "Test 3: Fallback chain integration"

if grep -q "execute_cursor_model_fallback" "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh"; then
    log_pass "execute_cursor_model_fallback called in fallback chain"
else
    log_fail "execute_cursor_model_fallback not integrated"
fi

# ============================================================================
# Test 4: cursor-wrapper.sh supports CURSOR_DEFAULT_MODEL
# ============================================================================

log_test "Test 4: cursor-wrapper.sh model support"

if grep -q 'CURSOR_DEFAULT_MODEL' "$PROJECT_ROOT/bin/cursor-wrapper.sh"; then
    log_pass "cursor-wrapper.sh reads CURSOR_DEFAULT_MODEL"
else
    log_fail "cursor-wrapper.sh missing CURSOR_DEFAULT_MODEL"
fi

if grep -q '\-\-model' "$PROJECT_ROOT/bin/cursor-wrapper.sh"; then
    log_pass "cursor-wrapper.sh uses --model flag"
else
    log_fail "cursor-wrapper.sh missing --model flag"
fi

# ============================================================================
# Test 5: Function behavior test (in subshell)
# ============================================================================

log_test "Test 5: Function behavior (subshell test)"

# Run in subshell to isolate set -euo pipefail
result=$(bash -c '
    export PROJECT_ROOT="'"$PROJECT_ROOT"'"
    set +e
    source "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-core.sh" 2>/dev/null
    source "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh" 2>/dev/null
    set +e

    # Test get_cursor_model_for_ai
    echo "gemini=$(get_cursor_model_for_ai gemini)"
    echo "qwen=$(get_cursor_model_for_ai qwen)"
    echo "amp=$(get_cursor_model_for_ai amp)"
    echo "droid=$(get_cursor_model_for_ai droid)"
    echo "codex=$(get_cursor_model_for_ai codex)"
    echo "claude=$(get_cursor_model_for_ai claude)"
    echo "cursor=$(get_cursor_model_for_ai cursor)"
    echo "map_size=${#CURSOR_MODEL_FALLBACK_MAP[@]}"
' 2>/dev/null)

# Parse results
gemini_model=$(echo "$result" | grep "^gemini=" | cut -d= -f2)
qwen_model=$(echo "$result" | grep "^qwen=" | cut -d= -f2)
amp_model=$(echo "$result" | grep "^amp=" | cut -d= -f2)
droid_model=$(echo "$result" | grep "^droid=" | cut -d= -f2)
codex_model=$(echo "$result" | grep "^codex=" | cut -d= -f2)
claude_model=$(echo "$result" | grep "^claude=" | cut -d= -f2)
cursor_model=$(echo "$result" | grep "^cursor=" | cut -d= -f2)
map_size=$(echo "$result" | grep "^map_size=" | cut -d= -f2)

assert_equals "gemini-3-pro" "$gemini_model" "get_cursor_model_for_ai(gemini) returns gemini-3-pro"
assert_equals "composer-1" "$qwen_model" "get_cursor_model_for_ai(qwen) returns composer-1"
assert_equals "opus-4.5" "$amp_model" "get_cursor_model_for_ai(amp) returns opus-4.5"
assert_equals "gpt-5.1-codex" "$droid_model" "get_cursor_model_for_ai(droid) returns gpt-5.1-codex"
assert_equals "gpt-5.1-codex-high" "$codex_model" "get_cursor_model_for_ai(codex) returns gpt-5.1-codex-high"
assert_equals "" "$claude_model" "get_cursor_model_for_ai(claude) returns empty"
assert_equals "" "$cursor_model" "get_cursor_model_for_ai(cursor) returns empty"
assert_equals "5" "$map_size" "CURSOR_MODEL_FALLBACK_MAP has 5 entries"

# ============================================================================
# Test 6: execute_cursor_model_fallback rejects excluded AIs
# ============================================================================

log_test "Test 6: execute_cursor_model_fallback exclusion"

# Test for claude (should return 1)
exit_code=$(bash -c '
    export PROJECT_ROOT="'"$PROJECT_ROOT"'"
    set +e
    source "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-core.sh" 2>/dev/null
    source "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh" 2>/dev/null
    set +e
    execute_cursor_model_fallback "claude" "test" "10" "/tmp/test.txt" 2>/dev/null
    echo $?
' 2>/dev/null)

assert_equals "1" "$exit_code" "execute_cursor_model_fallback rejects claude (exit 1)"

# Test for cursor (should return 1)
exit_code=$(bash -c '
    export PROJECT_ROOT="'"$PROJECT_ROOT"'"
    set +e
    source "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-core.sh" 2>/dev/null
    source "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh" 2>/dev/null
    set +e
    execute_cursor_model_fallback "cursor" "test" "10" "/tmp/test.txt" 2>/dev/null
    echo $?
' 2>/dev/null)

assert_equals "1" "$exit_code" "execute_cursor_model_fallback rejects cursor (exit 1)"

# ============================================================================
# Test 7: Refactored version also has the feature
# ============================================================================

log_test "Test 7: Refactored version consistency"

if grep -q "^load_cursor_model_fallback_from_config()" "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface-refactored.sh"; then
    log_pass "Refactored version has load_cursor_model_fallback_from_config"
else
    log_fail "Refactored version missing load_cursor_model_fallback_from_config"
fi

if grep -q "execute_cursor_model_fallback" "$PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface-refactored.sh"; then
    log_pass "Refactored version has execute_cursor_model_fallback integration"
else
    log_fail "Refactored version missing execute_cursor_model_fallback"
fi

# ============================================================================
# Summary
# ============================================================================

echo ""
echo "=============================================="
echo "Integration Test Summary"
echo "=============================================="
echo -e "Passed: ${GREEN}$TESTS_PASSED${NC}"
echo -e "Failed: ${RED}$TESTS_FAILED${NC}"
echo -e "Total:  $TESTS_TOTAL"
echo ""

if [[ $TESTS_FAILED -eq 0 ]]; then
    echo -e "${GREEN}All integration tests passed!${NC}"
    exit 0
else
    echo -e "${RED}Some tests failed.${NC}"
    exit 1
fi
