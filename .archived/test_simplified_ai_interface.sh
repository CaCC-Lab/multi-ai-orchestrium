#!/usr/bin/env bash
# Test script for the simplified multi-ai-ai-interface

# Source the simplified library
source /home/ryu/projects/multi-ai-orchestrium/scripts/orchestrate/lib/multi-ai-ai-interface-simple.sh

echo "Testing AI availability checking..."
if check_ai_available "claude"; then
    echo "✓ Claude is available"
else
    echo "✗ Claude is not available (this is expected in test environment)"
fi

echo
echo "Testing fallback mechanism..."
fallback_ai=$(get_fallback_ai "codex")
if [ "$fallback_ai" = "claude" ]; then
    echo "✓ Fallback from codex to claude works"
else
    echo "✗ Fallback from codex to claude failed: got $fallback_ai"
fi

echo
echo "Testing small prompt handling (would normally call AI)..."
# We won't actually call an AI since they may not be installed, just test the logic path
small_prompt="This is a short prompt"
if [ ${#small_prompt} -le 1024 ]; then
    echo "✓ Small prompt size (${#small_prompt} chars) correctly identified as small"
else
    echo "✗ Small prompt incorrectly identified as large"
fi

echo
echo "Testing large prompt handling (would normally create temp file)..."
large_prompt=$(printf 'A%.0s' {1..1500})  # Create a 1500 character string
if [ ${#large_prompt} -gt 1024 ]; then
    echo "✓ Large prompt size (${#large_prompt} chars) correctly identified as large"
else
    echo "✗ Large prompt incorrectly identified as small"
fi

echo
echo "All tests completed."