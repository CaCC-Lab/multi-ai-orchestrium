#!/usr/bin/env bash
# Multi-AI Orchestrium - Migration Health Check
# Checks if migration is healthy, recommends rollback if issues detected
#
# Usage: bash scripts/migration/check-migration-health.sh
#
# Exit codes:
#   0 - Healthy
#   1 - Issues detected, rollback recommended

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() { echo -e "${GREEN}[INFO]${NC} $*"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $*"; }
log_error() { echo -e "${RED}[ERROR]${NC} $*"; }

ISSUES=0
WARNINGS=0

echo "=========================================="
echo "Multi-AI Orchestrium Migration Health Check"
echo "=========================================="
echo ""

# 1. Check if key scripts exist and are executable
log_info "Checking key scripts..."

KEY_SCRIPTS=(
    "bin/claude-wrapper.sh"
    "bin/gemini-wrapper.sh"
    "scripts/orchestrate/orchestrate-multi-ai.sh"
    "scripts/multi-ai-review.sh"
)

for script in "${KEY_SCRIPTS[@]}"; do
    if [[ -f "$PROJECT_ROOT/$script" ]]; then
        echo "  ✅ $script exists"
    else
        # Check if it's in new location
        new_script="${script/bin\//cli/wrappers/}"
        new_script="${new_script/scripts\/orchestrate\//engine/orchestration/}"
        new_script="${new_script/scripts\//engine/review/runners/}"

        if [[ -f "$PROJECT_ROOT/$new_script" ]]; then
            echo "  ✅ $script -> $new_script (migrated)"
        else
            log_error "  ❌ $script NOT FOUND"
            ((ISSUES++))
        fi
    fi
done

echo ""

# 2. Run a quick syntax check on shell scripts
log_info "Checking shell script syntax..."

SYNTAX_ERRORS=0
while IFS= read -r -d '' script; do
    if ! bash -n "$script" 2>/dev/null; then
        log_error "  ❌ Syntax error in: $script"
        ((SYNTAX_ERRORS++))
    fi
done < <(find "$PROJECT_ROOT"/{bin,scripts,engine,cli} -name "*.sh" -type f -print0 2>/dev/null || true)

if [[ $SYNTAX_ERRORS -eq 0 ]]; then
    echo "  ✅ All shell scripts have valid syntax"
else
    log_error "  ❌ $SYNTAX_ERRORS scripts have syntax errors"
    ((ISSUES += SYNTAX_ERRORS))
fi

echo ""

# 3. Check if tests can run
log_info "Checking test infrastructure..."

if [[ -f "$PROJECT_ROOT/tests/run-unit-tests.sh" ]]; then
    echo "  ✅ Unit test runner exists"
else
    log_warn "  ⚠️  Unit test runner not found"
    ((WARNINGS++))
fi

echo ""

# 4. Check YAML config validity
log_info "Checking YAML configurations..."

YAML_FILES=(
    "config/multi-ai-profiles.yaml"
    "config/review-profiles.yaml"
)

for yaml in "${YAML_FILES[@]}"; do
    if [[ -f "$PROJECT_ROOT/$yaml" ]]; then
        if command -v yq &>/dev/null; then
            if yq '.' "$PROJECT_ROOT/$yaml" &>/dev/null; then
                echo "  ✅ $yaml is valid"
            else
                log_error "  ❌ $yaml has invalid syntax"
                ((ISSUES++))
            fi
        else
            echo "  ⚠️  $yaml exists (yq not installed, skipping validation)"
        fi
    else
        log_error "  ❌ $yaml NOT FOUND"
        ((ISSUES++))
    fi
done

echo ""

# Summary
echo "=========================================="
echo "Summary"
echo "=========================================="

if [[ $ISSUES -eq 0 && $WARNINGS -eq 0 ]]; then
    log_info "✅ All checks passed! Migration is healthy."
    exit 0
elif [[ $ISSUES -eq 0 ]]; then
    log_warn "⚠️  $WARNINGS warning(s) detected, but no critical issues."
    exit 0
else
    log_error "❌ $ISSUES critical issue(s) detected!"
    echo ""
    log_error "Recommendation: Consider rolling back with:"
    log_error "  bash scripts/migration/rollback-to-v3.2.sh"
    exit 1
fi
