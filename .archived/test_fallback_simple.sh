#!/usr/bin/env bash
# Simple test for the defensive check: prevent AI from falling back to itself

# Source the core utilities first (for logging functions)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/scripts/orchestrate/lib/multi-ai-core.sh"

# Source the library to test
source "$SCRIPT_DIR/scripts/orchestrate/lib/multi-ai-ai-interface.sh"

echo "Testing defensive check for self fallback prevention:"

# Test 1: Check the defensive code directly
test_self_fallback_prevention() {
    echo "Test 1: Checking if defensive code exists in call_ai_with_context function"
    
    # Check that the self fallback prevention code is present
    if grep -q "if \[\[ \"\$fallback_ai\" == \"\$ai_name\" \]\]; then" scripts/orchestrate/lib/multi-ai-ai-interface.sh; then
        if grep -q "log_debug \"\[\$ai_name\] Skipping fallback to self" scripts/orchestrate/lib/multi-ai-ai-interface.sh; then
            echo "✓ Test passed: Self fallback prevention code is present"
        else
            echo "✗ Test failed: Missing log_debug for self fallback skip"
        fi
    else
        echo "✗ Test failed: Self fallback prevention code not found"
    fi
}

# Test 2: Check configuration loading
test_config_loading() {
    echo "Test 2: Checking that configuration is loaded from YAML"
    
    if grep -q "load_fallback_map_from_config" scripts/orchestrate/lib/multi-ai-ai-interface.sh; then
        if grep -q "config/multi-ai-profiles.yaml" scripts/orchestrate/lib/multi-ai-ai-interface.sh; then
            echo "✓ Test passed: Configuration loading from YAML implemented"
        else
            echo "✗ Test failed: Missing YAML configuration reference"
        fi
    else
        echo "✗ Test failed: Configuration loading function not found"
    fi
}

# Test 3: Check multi fallback capability
test_multi_fallback() {
    echo "Test 3: Checking multi fallback capability"
    
    if grep -q "get_fallback_ais" scripts/orchestrate/lib/multi-ai-ai-interface.sh; then
        if grep -q "fallback_array=(\$fallback_ais)" scripts/orchestrate/lib/multi-ai-ai-interface.sh; then
            if grep -q "for fallback_ai in \"\${fallback_array" scripts/orchestrate/lib/multi-ai-ai-interface.sh; then
                echo "✓ Test passed: Multi fallback capability implemented"
            else
                echo "✗ Test failed: Missing loop through fallback array"
            fi
        else
            echo "✗ Test failed: Missing fallback array conversion"
        fi
    else
        echo "✗ Test failed: Missing get_fallback_ais function"
    fi
}

# Run tests
test_self_fallback_prevention
echo
test_config_loading
echo
test_multi_fallback
echo

echo "All structural tests completed!"