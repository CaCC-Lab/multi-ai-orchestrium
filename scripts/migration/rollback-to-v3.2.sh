#!/usr/bin/env bash
# Multi-AI Orchestrium - Rollback Script
# Rolls back to v3.2-pre-refactor if refactoring causes issues
#
# Usage: bash scripts/migration/rollback-to-v3.2.sh [--force]
#
# Options:
#   --force    Skip confirmation prompt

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

# Check if we're in a git repository
if ! git rev-parse --is-inside-work-tree &>/dev/null; then
    log_error "Not a git repository"
    exit 1
fi

# Check if the tag exists
if ! git rev-parse v3.2-pre-refactor &>/dev/null; then
    log_error "Tag v3.2-pre-refactor not found"
    log_error "Cannot rollback - backup tag does not exist"
    exit 1
fi

# Check for uncommitted changes
if [[ -n "$(git status --porcelain)" ]]; then
    log_warn "You have uncommitted changes:"
    git status --short
    echo ""
    log_warn "These changes will be lost during rollback!"
fi

# Confirmation prompt
if [[ "${1:-}" != "--force" ]]; then
    echo ""
    log_warn "This will rollback to v3.2-pre-refactor"
    log_warn "All changes after this point will be on a detached HEAD"
    echo ""
    read -p "Are you sure you want to rollback? (y/N) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "Rollback cancelled"
        exit 0
    fi
fi

# Create a backup branch of current state
CURRENT_BRANCH=$(git branch --show-current)
BACKUP_BRANCH="backup-before-rollback-$(date +%Y%m%d-%H%M%S)"
log_info "Creating backup branch: $BACKUP_BRANCH"
git branch "$BACKUP_BRANCH"

# Perform rollback
log_info "Rolling back to v3.2-pre-refactor..."
git checkout v3.2-pre-refactor

log_info "Rollback complete!"
echo ""
log_info "You are now on v3.2-pre-refactor (detached HEAD)"
log_info "Your previous state is saved in branch: $BACKUP_BRANCH"
echo ""
log_info "To return to main branch: git checkout main"
log_info "To recover your work: git checkout $BACKUP_BRANCH"
