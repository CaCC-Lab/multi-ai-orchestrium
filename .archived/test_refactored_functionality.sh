#!/bin/bash
# Simple test script to verify refactored functionality

echo "Testing refactored multi-ai-ai-interface functionality..."

# Source the refactored script
source /home/ryu/projects/multi-ai-orchestrium/scripts/orchestrate/lib/multi-ai-ai-interface-refactored.sh

# Test fallback map loading
if [[ -n "${AI_FALLBACK_MAP[codex]:-}" ]]; then
    echo "✓ Fallback map loaded: codex -> ${AI_FALLBACK_MAP[codex]}"
else
    echo "✗ Fallback map not loaded properly"
fi

# Test fallback functions
fallback_ai=$(get_fallback_ais "qwen")
if [[ -n "$fallback_ai" ]]; then
    echo "✓ Fallback for qwen: $fallback_ai"
else
    echo "✗ No fallback found for qwen"
fi

# Test timeout validation
validated_timeout=$(validate_timeout "300" "test" 300)
if [[ "$validated_timeout" == "300" ]]; then
    echo "✓ Timeout validation works: $validated_timeout"
else
    echo "✗ Timeout validation failed"
fi

# Test size threshold check
if should_use_file_input 1500; then
    echo "✓ Large prompt detection works (>1024 bytes)"
else
    echo "✗ Large prompt detection failed"
fi

if ! should_use_file_input 500; then
    echo "✓ Small prompt detection works (<1024 bytes)"
else
    echo "✗ Small prompt detection failed"
fi

echo "All tests completed!"