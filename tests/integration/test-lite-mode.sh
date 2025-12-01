#!/usr/bin/env bash
# Lite Mode Integration Test
# Tests the Lite Mode functionality for Multi-AI Orchestrium
#
# Usage: bash tests/integration/test-lite-mode.sh

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$PROJECT_ROOT"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

# Test counters
TESTS_RUN=0
TESTS_PASSED=0
TESTS_FAILED=0

log_info() { echo -e "${CYAN}[INFO]${NC} $*"; }
log_pass() { echo -e "${GREEN}[PASS]${NC} $*"; }
log_fail() { echo -e "${RED}[FAIL]${NC} $*"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $*"; }

run_test() {
    local test_name="$1"
    local test_cmd="$2"
    local expected_pattern="${3:-}"

    ((TESTS_RUN++)) || true

    log_info "Testing: $test_name"

    local output
    output=$(eval "$test_cmd" 2>&1)
    local exit_code=$?

    if [[ $exit_code -eq 0 ]]; then
        if [[ -n "$expected_pattern" ]]; then
            if echo "$output" | grep -q "$expected_pattern"; then
                ((TESTS_PASSED++)) || true
                log_pass "$test_name"
                return 0
            else
                ((TESTS_FAILED++)) || true
                log_fail "$test_name - Pattern not found: $expected_pattern"
                return 1
            fi
        else
            ((TESTS_PASSED++)) || true
            log_pass "$test_name"
            return 0
        fi
    else
        ((TESTS_FAILED++)) || true
        log_fail "$test_name (exit code: $exit_code)"
        return 1
    fi
}

main() {
    echo ""
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}  Lite Mode Integration Tests${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    # ========================================
    # Test 1: New engine structure exists
    # ========================================
    echo -e "${YELLOW}=== Structure Tests ===${NC}"

    run_test "engine/lite-mode/checker.sh exists" \
        "[[ -f engine/lite-mode/checker.sh ]]"

    run_test "engine/lite-mode/orchestrator.sh exists" \
        "[[ -f engine/lite-mode/orchestrator.sh ]]"

    run_test "engine/lite-mode/setup-wizard.sh exists" \
        "[[ -f engine/lite-mode/setup-wizard.sh ]]"

    # ========================================
    # Test 2: Legacy structure still exists
    # ========================================
    run_test "scripts/lite-mode/ directory exists" \
        "[[ -d scripts/lite-mode ]]"

    run_test "Legacy lite-mode-checker.sh exists" \
        "[[ -f scripts/lite-mode/lite-mode-checker.sh ]]"

    # ========================================
    # Test 3: run script integration
    # ========================================
    echo ""
    echo -e "${YELLOW}=== Run Script Integration Tests ===${NC}"

    run_test "run lite check works" \
        "bash run lite check 2>&1" \
        "AI Tools Availability Check"

    run_test "run lite mode output" \
        "bash run lite mode 2>&1" \
        ""

    run_test "run lite list output" \
        "bash run lite list 2>&1" \
        ""

    run_test "run lite json output" \
        "bash run lite json 2>&1" \
        "mode"

    # ========================================
    # Test 4: Checker functions
    # ========================================
    echo ""
    echo -e "${YELLOW}=== Checker Function Tests ===${NC}"

    run_test "lite_check_all_ais function" \
        "source engine/lite-mode/checker.sh && lite_check_all_ais 2>&1" \
        "Total:"

    run_test "lite_get_available_mode function" \
        "source engine/lite-mode/checker.sh && lite_check_all_ais 2>/dev/null && lite_get_available_mode"

    run_test "lite_get_ai_count function" \
        "source engine/lite-mode/checker.sh && lite_check_all_ais 2>/dev/null && lite_get_ai_count"

    # ========================================
    # Test 5: JSON output validation
    # ========================================
    echo ""
    echo -e "${YELLOW}=== JSON Output Tests ===${NC}"

    run_test "JSON contains mode field" \
        "bash run lite json 2>&1" \
        '"mode":'

    run_test "JSON contains ai_count field" \
        "bash run lite json 2>&1" \
        '"ai_count":'

    run_test "JSON contains available_ais field" \
        "bash run lite json 2>&1" \
        '"available_ais":'

    # ========================================
    # Test 6: Legacy mode compatibility
    # ========================================
    echo ""
    echo -e "${YELLOW}=== Legacy Compatibility Tests ===${NC}"

    run_test "Legacy checker direct execution" \
        "bash scripts/lite-mode/lite-mode-checker.sh check 2>&1" \
        "AI Tools Availability Check"

    run_test "Legacy ENABLE_LEGACY_ENGINE works" \
        "ENABLE_LEGACY_ENGINE=true bash run lite check 2>&1" \
        "AI Tools Availability Check"

    # ========================================
    # Results Summary
    # ========================================
    echo ""
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}  Test Results Summary${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "Total Tests: ${TESTS_RUN}"
    echo -e "${GREEN}Passed: ${TESTS_PASSED}${NC}"
    echo -e "${RED}Failed: ${TESTS_FAILED}${NC}"
    echo ""

    local success_rate=$((TESTS_PASSED * 100 / TESTS_RUN))
    echo -e "Success Rate: ${success_rate}%"
    echo ""

    if [[ $TESTS_FAILED -eq 0 ]]; then
        log_pass "All tests passed!"
        exit 0
    else
        log_fail "${TESTS_FAILED} tests failed"
        exit 1
    fi
}

main "$@"
