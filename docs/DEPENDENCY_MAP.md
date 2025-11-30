# Multi-AI Orchestrium Dependency Map

Generated: 2025-11-30 18:16:11

This document shows the source dependencies between shell scripts.
Use this to understand the impact of moving files during refactoring.

## Summary

| Directory | Shell Scripts | Total Lines |
|-----------|---------------|-------------|
| bin/ | 11 | 3148 |
| scripts/ | 121 | 50447 |
| src/ | 14 | 6541 |

## Dependency Graph

### bin/ (CLI Layer)

```
=== agents-utils.sh ===
  (no dependencies)

=== amp-wrapper.sh ===
  → $SCRIPT_DIR/common-wrapper-lib.sh (dynamic)

=== claude-wrapper.sh ===
  → $SCRIPT_DIR/common-wrapper-lib.sh (dynamic)

=== coderabbit-smart.sh ===
  (no dependencies)

=== codex-wrapper.sh ===
  → $SCRIPT_DIR/common-wrapper-lib.sh (dynamic)

=== common-wrapper-lib.sh ===
  → $SCRIPT_DIR/agents-utils.sh (dynamic)
  → $SCRIPT_DIR/vibe-logger-lib.sh (dynamic)
  → ${SCRIPT_DIR}/../src/core/circuit-breaker.sh 2>/dev/null || true (dynamic)
  → ${SCRIPT_DIR}/../src/core/circuit-breaker.sh 2>/dev/null || true (dynamic)

=== cursor-wrapper.sh ===
  → $SCRIPT_DIR/common-wrapper-lib.sh (dynamic)

=== droid-wrapper.sh ===
  → $SCRIPT_DIR/common-wrapper-lib.sh (dynamic)

=== gemini-wrapper.sh ===
  → $SCRIPT_DIR/common-wrapper-lib.sh (dynamic)

=== qwen-wrapper.sh ===
  → $SCRIPT_DIR/common-wrapper-lib.sh (dynamic)

=== vibe-logger-lib.sh ===
  (no dependencies)

```

### scripts/ (Engine Layer)

```
=== scripts/amp-review.sh ===
  → $SCRIPT_DIR/lib/sanitize.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/benchmark-parallel-worktrees.sh ===
  → scripts/orchestrate/lib/worktree-core.sh
  → scripts/orchestrate/lib/worktree-core.sh
  → scripts/orchestrate/lib/worktree-core.sh

=== scripts/benchmark-yaml-caching.sh ===
  → $PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-core.sh (dynamic)
  → $PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-config.sh (dynamic)

=== scripts/check-multi-ai-tools.sh ===
  → $module_path || { (dynamic)

=== scripts/claude-review.sh ===
  → $SCRIPT_DIR/lib/sanitize.sh (dynamic)
  → $SCRIPT_DIR/lib/markdown-parser.sh (dynamic)

=== scripts/claude-security-review.sh ===
  → $SCRIPT_DIR/lib/sanitize.sh (dynamic)
  → $SCRIPT_DIR/lib/markdown-parser.sh (dynamic)

=== scripts/coderabbit-review.sh ===
  (no dependencies)

=== scripts/codex-review.sh ===
  → $CODEX_REVIEW_SCRIPT_DIR/lib/markdown-parser.sh (dynamic)
  → $CODEX_REVIEW_SCRIPT_DIR/lib/codex-fallback.sh (dynamic)

=== scripts/collect-review-metrics.sh ===
  (no dependencies)

=== scripts/cursor-review.sh ===
  → $SCRIPT_DIR/lib/sanitize.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/debug-quad-review.sh ===
  (no dependencies)

=== scripts/droid-review.sh ===
  → $SCRIPT_DIR/lib/sanitize.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/execute-naming-integration-discussion.sh ===
  → $PROJECT_ROOT/scripts/orchestrate/orchestrate-multi-ai.sh (dynamic)

=== scripts/execute-quad-review.sh ===
  → scripts/orchestrate/orchestrate-multi-ai.sh

=== scripts/execute-refactoring-discussion.sh ===
  → $PROJECT_ROOT/scripts/orchestrate/orchestrate-multi-ai.sh (dynamic)

=== scripts/execute-worktree-test.sh ===
  → scripts/orchestrate/orchestrate-multi-ai.sh
  → scripts/orchestrate/orchestrate-multi-ai.sh

=== scripts/gemini-review.sh ===
  → $SCRIPT_DIR/lib/sanitize.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/generate-metrics-dashboard.sh ===
  → $SCRIPT_DIR/orchestrate/lib/worktree-metrics.sh (dynamic)

=== scripts/generate-worktree-history-report.sh ===
  → $SCRIPT_DIR/orchestrate/lib/worktree-history.sh (dynamic)
  → $SCRIPT_DIR/orchestrate/lib/multi-ai-core.sh (dynamic)

=== scripts/lib/agent-matcher.sh ===
  (no dependencies)

=== scripts/lib/asyncthink-integration.sh ===
  → $AT_ENV_FILE (dynamic)

=== scripts/lib/backpressure.sh ===
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/lib/cache-manager.sh ===
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/lib/codex-fallback.sh ===
  (no dependencies)

=== scripts/lib/collaborative-review.sh ===
  → $CR_LIB_DIR/markdown-parser.sh (dynamic)

=== scripts/lib/dependency-analyzer.sh ===
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)
  → as $state | (dynamic)
  → as $neighbor | (dynamic)

=== scripts/lib/dependency-visualizer.sh ===
  → $PROJECT_ROOT/scripts/lib/dependency-analyzer.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/lib/error-classifier.sh ===
  → ${PROJECT_ROOT}/scripts/lib/sanitize.sh 2>/dev/null || true (dynamic)
  → ${PROJECT_ROOT}/bin/vibe-logger-lib.sh 2>/dev/null || true (dynamic)
  → ${PROJECT_ROOT}/src/core/error-cache.sh 2>/dev/null || true (dynamic)

=== scripts/lib/error-recovery.sh ===
  → $SCRIPT_DIR/lib/task-state.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/lib/error-classifier.sh (dynamic)
  → $SCRIPT_DIR/lib/retry-policy.sh (dynamic)
  → $SCRIPT_DIR/lib/partial-result-handler.sh (dynamic)
  → $SCRIPT_DIR/lib/graceful-degradation.sh (dynamic)

=== scripts/lib/feature-flags.sh ===
  (no dependencies)

=== scripts/lib/graceful-degradation.sh ===
  → ${PROJECT_ROOT}/scripts/lib/sanitize.sh 2>/dev/null || true (dynamic)
  → ${PROJECT_ROOT}/bin/vibe-logger-lib.sh 2>/dev/null || true (dynamic)

=== scripts/lib/integration.sh ===
  → $CONFIG_FILE (dynamic)
  → $LIB_DIR/task-state.sh (dynamic)
  → $LIB_DIR/task-router.sh (dynamic)
  → $LIB_DIR/task-executor.sh (dynamic)
  → $LIB_DIR/error-recovery.sh (dynamic)
  → $LIB_DIR/agent-matcher.sh (dynamic)
  → $LIB_DIR/collaborative-review.sh (dynamic)
  → $LIB_DIR/asyncthink-integration.sh (dynamic)

=== scripts/lib/markdown-parser.sh ===
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/lib/partial-result-handler.sh ===
  → ${PROJECT_ROOT}/scripts/lib/sanitize.sh 2>/dev/null || true (dynamic)
  → ${PROJECT_ROOT}/bin/vibe-logger-lib.sh 2>/dev/null || true (dynamic)

=== scripts/lib/retry-policy.sh ===
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/lib/sanitize.sh ===
  (no dependencies)

=== scripts/lib/task-executor.sh ===
  → $SCRIPT_DIR/lib/task-state.sh (dynamic)
  → $SCRIPT_DIR/lib/error-recovery.sh (dynamic)
  → $SCRIPT_DIR/lib/task-router.sh (dynamic)
  → $SCRIPT_DIR/lib/agent-matcher.sh (dynamic)
  → $PROJECT_ROOT/scripts/worktree-manager-enhanced.sh (dynamic)

=== scripts/lib/task-parser.sh ===
  (no dependencies)

=== scripts/lib/task-router.sh ===
  (no dependencies)

=== scripts/lib/task-state.sh ===
  (no dependencies)

=== scripts/lib/tdd-multi-ai-common.sh ===
  (no dependencies)

=== scripts/lib/worker-pool.sh ===
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/lib/worktree-metrics.sh ===
  (no dependencies)

=== scripts/lite-mode/lite-mode-checker.sh ===
  (no dependencies)

=== scripts/lite-mode/lite-mode-orchestrator.sh ===
  → $LITE_SCRIPT_DIR/lite-mode-checker.sh (dynamic)
  → $LITE_ROOT_DIR/bin/vibe-logger-lib.sh (dynamic)

=== scripts/lite-mode/setup-wizard.sh ===
  → $WIZARD_SCRIPT_DIR/lite-mode-checker.sh (dynamic)

=== scripts/manual-quad-review.sh ===
  (no dependencies)

=== scripts/migration/analyze-dependencies.sh ===
  (no dependencies)

=== scripts/migration/check-migration-health.sh ===
  (no dependencies)

=== scripts/migration/rollback-to-v3.2.sh ===
  (no dependencies)

=== scripts/multi-ai-review.sh ===
  → $REVIEW_COMMON (dynamic)

=== scripts/orchestrate/lib/critical-path.sh ===
  → $script_dir/dag-builder.sh (dynamic)

=== scripts/orchestrate/lib/dag-builder.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/fork-join-parser.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/fork-join-visualizer.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/incremental-cache.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/ir-to-yaml.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/join-policy.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/multi-ai-ai-interface-refactored.sh ===
  → $temp_file (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/workflow-optimizer/failure-retry.sh (dynamic)

=== scripts/orchestrate/lib/multi-ai-ai-interface.sh ===
  → $AGENTS_UTILS (dynamic)
  → $temp_file (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/workflow-optimizer/failure-retry.sh (dynamic)

=== scripts/orchestrate/lib/multi-ai-config.sh ===
  → $(dirname ${BASH_SOURCE[0]})/workflow-optimizer/parallelism-eta.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/workflow-optimizer/config-optimizer.sh (dynamic)
  → $INCREMENTAL_CACHE_LIB || { (dynamic)
  → $PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-core.sh >/dev/null 2>&1 (dynamic)
  → $PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-ai-interface.sh >/dev/null 2>&1 (dynamic)

=== scripts/orchestrate/lib/multi-ai-core.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/multi-ai-doctor-simple.sh ===
  → $(dirname ${BASH_SOURCE[0]})/worktree-core.sh (dynamic)

=== scripts/orchestrate/lib/multi-ai-doctor.sh ===
  → $(dirname ${BASH_SOURCE[0]})/worktree-core.sh (dynamic)

=== scripts/orchestrate/lib/multi-ai-workflows.sh ===
  → $WORKFLOWS_LIB_DIR/workflows-core.sh (dynamic)
  → $WORKFLOWS_LIB_DIR/workflows-discussion.sh (dynamic)
  → $WORKFLOWS_LIB_DIR/workflows-coa.sh (dynamic)
  → $WORKFLOWS_LIB_DIR/workflows-review.sh (dynamic)
  → $WORKFLOWS_LIB_DIR/workflows-review-quad.sh (dynamic)

=== scripts/orchestrate/lib/multi-ai-worktrees-status.sh ===
  → $(dirname ${BASH_SOURCE[0]})/worktree-core.sh (dynamic)

=== scripts/orchestrate/lib/multi-ai-worktrees-tutorial.sh ===
  → $PROJECT_ROOT/scripts/orchestrate/lib/worktree-core.sh (dynamic)

=== scripts/orchestrate/lib/resource-limiter.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/spec-analyzer.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/workflows-coa.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/workflows-core.sh ===
  → $SCRIPT_DIR/multi-ai-core.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/worktree-manager.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/worktree-parallel.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/lib/join-policy.sh 2>/dev/null || log_warning JOIN Policy library not found (dynamic)
  → $SCRIPT_DIR/lib/resource-limiter.sh 2>/dev/null || log_warning Resource Limiter library not found (dynamic)

=== scripts/orchestrate/lib/workflows-discussion.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/workflows-review-quad.sh ===
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-core.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-ai-interface.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-core.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-ai-interface.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-core.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-ai-interface.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-core.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-ai-interface.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-core.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-ai-interface.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-core.sh (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/multi-ai-ai-interface.sh (dynamic)

=== scripts/orchestrate/lib/workflows-review.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/worktree-cache.sh ===
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/orchestrate/lib/worktree-cleanup.sh ===
  → $SCRIPT_DIR/worktree-core.sh (dynamic)

=== scripts/orchestrate/lib/worktree-core.sh ===
  → $SCRIPT_DIR/../../../bin/vibe-logger-lib.sh (dynamic)
  → $METRICS_LIB (dynamic)
  → $cache_lib (dynamic)
  → $(dirname ${BASH_SOURCE[0]})/worktree-cache.sh (dynamic)

=== scripts/orchestrate/lib/worktree-errors.sh ===
  (no dependencies)

=== scripts/orchestrate/lib/worktree-execution.sh ===
  → $SCRIPT_DIR/worktree-core.sh (dynamic)

=== scripts/orchestrate/lib/worktree-history.sh ===
  → $SCRIPT_DIR/../../../bin/vibe-logger-lib.sh (dynamic)
  → $SCRIPT_DIR/worktree-state.sh (dynamic)

=== scripts/orchestrate/lib/worktree-manager.sh ===
  → $SCRIPT_DIR/../../bin/vibe-logger-lib.sh 2>/dev/null || true (dynamic)
  → $SCRIPT_DIR/../lib/sanitize.sh 2>/dev/null || true (dynamic)

=== scripts/orchestrate/lib/worktree-merge.sh ===
  → $SCRIPT_DIR/worktree-core.sh (dynamic)

=== scripts/orchestrate/lib/worktree-metrics.sh ===
  → $SCRIPT_DIR/../../../bin/vibe-logger-lib.sh (dynamic)
  → $SCRIPT_DIR/worktree-history.sh (dynamic)

=== scripts/orchestrate/lib/worktree-parallel.sh ===
  → $SCRIPT_DIR/worktree-manager.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/orchestrate/lib/worktree-state.sh ===
  → $SCRIPT_DIR/../../../bin/vibe-logger-lib.sh (dynamic)
  → $SCRIPT_DIR/worktree-errors.sh (dynamic)

=== scripts/orchestrate/orchestrate-multi-ai.sh ===
  → $SCRIPT_DIR/../lib/sanitize.sh (dynamic)
  → $LIB_DIR/multi-ai-core.sh (dynamic)
  → $LIB_DIR/multi-ai-ai-interface.sh (dynamic)
  → $LIB_DIR/multi-ai-config.sh (dynamic)
  → $LIB_DIR/multi-ai-workflows.sh (dynamic)
  → $version_checker (dynamic)

=== scripts/qwen-review.sh ===
  → $SCRIPT_DIR/lib/sanitize.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/review-dispatcher.sh ===
  (no dependencies)

=== scripts/review/enterprise-review.sh ===
  → $REVIEW_LIB (dynamic)
  → $DROID_ADAPTER (dynamic)
  → $CLAUDE_ADAPTER (dynamic)

=== scripts/review/lib/review-adapters/adapter-base.sh ===
  (no dependencies)

=== scripts/review/lib/review-adapters/adapter-claude-security.sh ===
  → $SCRIPT_DIR/adapter-base.sh (dynamic)

=== scripts/review/lib/review-adapters/adapter-claude.sh ===
  → $MARKDOWN_PARSER_PATH (dynamic)

=== scripts/review/lib/review-adapters/adapter-droid.sh ===
  → $ADAPTER_BASE (dynamic)
  → $REVIEW_PROMPT_LOADER (dynamic)

=== scripts/review/lib/review-adapters/adapter-gemini.sh ===
  → $ADAPTER_BASE (dynamic)
  → $REVIEW_PROMPT_LOADER (dynamic)

=== scripts/review/lib/review-adapters/adapter-qwen.sh ===
  → $ADAPTER_BASE (dynamic)
  → $REVIEW_PROMPT_LOADER (dynamic)

=== scripts/review/lib/review-common.sh ===
  → $REVIEW_PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)
  → $REVIEW_PROJECT_ROOT/scripts/lib/sanitize.sh (dynamic)

=== scripts/review/lib/review-prompt-loader.sh ===
  (no dependencies)

=== scripts/review/quality-review.sh ===
  → $REVIEW_LIB (dynamic)
  → $CLAUDE_ADAPTER (dynamic)

=== scripts/review/security-review.sh ===
  → $REVIEW_LIB (dynamic)
  → $GEMINI_ADAPTER (dynamic)
  → $CLAUDE_SECURITY_ADAPTER (dynamic)

=== scripts/run-all-worktree-tests.sh ===
  (no dependencies)

=== scripts/run-quad-review-safe.sh ===
  → $PROJECT_ROOT/scripts/orchestrate/lib/multi-ai-core.sh (dynamic)
  → $PROJECT_ROOT/scripts/orchestrate/lib/workflows-review-quad.sh (dynamic)

=== scripts/run-quad-review.sh ===
  → scripts/orchestrate/orchestrate-multi-ai.sh

=== scripts/setup-permissions.sh ===
  (no dependencies)

=== scripts/specialist-agent-integration.sh ===
  → $SCRIPT_DIR/lib/task-state.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/lib/error-recovery.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/lib/task-executor.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/lib/agent-matcher.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/worktree-manager.sh 2>/dev/null || { (dynamic)
  → $SCRIPT_DIR/specialist-agent.sh 2>/dev/null || { (dynamic)

=== scripts/specialist-agent.sh ===
  → $SCRIPT_DIR/lib/task-state.sh 2>/dev/null || { (dynamic)
  → $PROJECT_ROOT/config/ai-env.sh 2>/dev/null || true (dynamic)

=== scripts/tdd/tdd-multi-ai-phases.sh ===
  → $SCRIPT_DIR/../lib/tdd-multi-ai-common.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/tdd/tdd-multi-ai.sh ===
  → $SCRIPT_DIR/../lib/tdd-multi-ai-common.sh (dynamic)
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh (dynamic)

=== scripts/test-all-worktree-workflows.sh ===
  → scripts/orchestrate/orchestrate-multi-ai.sh

=== scripts/test-metrics-integration.sh ===
  → $SCRIPT_DIR/orchestrate/lib/worktree-metrics.sh (dynamic)

=== scripts/test-parallel-performance.sh ===
  → scripts/orchestrate/lib/worktree-core.sh
  → scripts/orchestrate/orchestrate-multi-ai.sh

=== scripts/test-worktree-debug.sh ===
  (no dependencies)

=== scripts/test-worktree-direct.sh ===
  → scripts/orchestrate/orchestrate-multi-ai.sh

=== scripts/test-worktree-merge.sh ===
  → scripts/orchestrate/lib/worktree-merge.sh

=== scripts/test-worktree-parallelism.sh ===
  → $SCRIPT_DIR/orchestrate/lib/worktree-cleanup.sh (dynamic)
  → $SCRIPT_DIR/orchestrate/lib/worktree-core.sh (dynamic)

=== scripts/test-worktree-recovery.sh ===
  → $PROJECT_ROOT/scripts/orchestrate/lib/worktree-core.sh (dynamic)
  → $PROJECT_ROOT/scripts/orchestrate/lib/worktree-cleanup.sh (dynamic)
  → $PROJECT_ROOT/scripts/orchestrate/lib/worktree-execution.sh (dynamic)

=== scripts/test-worktree-state-management.sh ===
  → scripts/orchestrate/lib/worktree-state.sh
  → scripts/orchestrate/lib/worktree-history.sh
  → scripts/orchestrate/lib/worktree-metrics.sh

=== scripts/validate-config.sh ===
  → scripts/orchestrate/lib/multi-ai-core.sh

=== scripts/worktree-benchmark.sh ===
  → $PROJECT_ROOT/scripts/orchestrate/lib/worktree-core.sh (dynamic)

=== scripts/worktree-diagnose.sh ===
  → $PROJECT_ROOT/bin/vibe-logger-lib.sh 2>/dev/null || true (dynamic)

=== scripts/worktree-mvp-validation.sh ===
  (no dependencies)

=== scripts/worktree-preflight-check.sh ===
  (no dependencies)

```

### src/ (Platform Layer)

```
=== src/core/cache.sh ===
  → ${_MODULE_DIR}/interfaces.sh 2>/dev/null || true (dynamic)

=== src/core/cli-tools.sh ===
  → ${_MODULE_DIR}/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/version-checker.sh 2>/dev/null || true (dynamic)

=== src/core/config.sh ===
  → ${_MODULE_DIR}/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true (dynamic)

=== src/core/interfaces.sh ===
  (no dependencies)

=== src/core/npm-tools.sh ===
  → ${_MODULE_DIR}/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/cache.sh 2>/dev/null || true (dynamic)

=== src/core/version-checker.sh ===
  (no dependencies)

=== src/install/installer.sh ===
  → ${_MODULE_DIR}/../core/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../core/npm-tools.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../core/cli-tools.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/rollback.sh 2>/dev/null || true (dynamic)

=== src/install/notifier.sh ===
  → ${_MODULE_DIR}/../core/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true (dynamic)

=== src/install/rollback.sh ===
  → ${_MODULE_DIR}/../core/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true (dynamic)

=== src/install/updater.sh ===
  → ${_MODULE_DIR}/../core/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../core/npm-tools.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../core/cli-tools.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../core/version-checker.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/rollback.sh 2>/dev/null || true (dynamic)

=== src/ui/interactive.sh ===
  → ${_MODULE_DIR}/../core/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/output.sh 2>/dev/null || true (dynamic)

=== src/ui/output.sh ===
  → ${_MODULE_DIR}/../core/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../core/version-checker.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true (dynamic)

=== src/ui/reports.sh ===
  → ${_MODULE_DIR}/../core/interfaces.sh 2>/dev/null || true (dynamic)
  → ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true (dynamic)

=== src/utils/helpers.sh ===
  (no dependencies)

```

## Critical Dependencies

Files that are sourced by many others (high impact if moved):

```
     16 $PROJECT_ROOT/bin/vibe-logger-lib.sh
      8 ${_MODULE_DIR}/../utils/helpers.sh 2>/dev/null || true
      7 scripts/orchestrate/orchestrate-multi-ai.sh
      7 ${_MODULE_DIR}/../core/interfaces.sh 2>/dev/null || true
      7 $SCRIPT_DIR/lib/sanitize.sh
      7 $SCRIPT_DIR/common-wrapper-lib.sh
      6 $(dirname ${BASH_SOURCE[0]})/multi-ai-core.sh
      6 $(dirname ${BASH_SOURCE[0]})/multi-ai-ai-interface.sh
      4 scripts/orchestrate/lib/worktree-core.sh
      4 ${_MODULE_DIR}/interfaces.sh 2>/dev/null || true
      4 $SCRIPT_DIR/../../../bin/vibe-logger-lib.sh
      3 ${PROJECT_ROOT}/scripts/lib/sanitize.sh 2>/dev/null || true
      3 ${PROJECT_ROOT}/bin/vibe-logger-lib.sh 2>/dev/null || true
      3 $SCRIPT_DIR/worktree-core.sh
      3 $SCRIPT_DIR/lib/task-state.sh 2>/dev/null || {
      3 $REVIEW_PROMPT_LOADER
      3 $REVIEW_LIB
      3 $PROJECT_ROOT/scripts/orchestrate/lib/worktree-core.sh
      3 $ADAPTER_BASE
      3 $(dirname ${BASH_SOURCE[0]})/worktree-core.sh
```

## Migration Impact Analysis

### bin/ → cli/ Migration

Files that need updating when bin/ moves to cli/:

```
bin/agents-utils.sh
bin/amp-wrapper.sh
bin/claude-wrapper.sh
bin/coderabbit-smart.sh
bin/codex-wrapper.sh
bin/common-wrapper-lib.sh
bin/cursor-wrapper.sh
bin/droid-wrapper.sh
bin/gemini-wrapper.sh
bin/qwen-wrapper.sh
bin/vibe-logger-lib.sh
scripts/amp-review.sh
scripts/benchmark-parallel-worktrees.sh
scripts/benchmark-yaml-caching.sh
scripts/check-multi-ai-tools.sh
scripts/claude-review.sh
scripts/claude-security-review.sh
scripts/coderabbit-review.sh
scripts/codex-review.sh
scripts/collect-review-metrics.sh
scripts/cursor-review.sh
scripts/debug-quad-review.sh
scripts/droid-review.sh
scripts/execute-naming-integration-discussion.sh
scripts/execute-quad-review.sh
scripts/execute-refactoring-discussion.sh
scripts/execute-worktree-test.sh
scripts/gemini-review.sh
scripts/generate-metrics-dashboard.sh
scripts/generate-worktree-history-report.sh
```

### scripts/ → engine/ Migration

Files that need updating when scripts/ moves to engine/:

```
bin/vibe-logger-lib.sh
scripts/benchmark-parallel-worktrees.sh
scripts/benchmark-yaml-caching.sh
scripts/claude-review.sh
scripts/claude-security-review.sh
scripts/coderabbit-review.sh
scripts/debug-quad-review.sh
scripts/execute-naming-integration-discussion.sh
scripts/execute-quad-review.sh
scripts/execute-refactoring-discussion.sh
scripts/execute-worktree-test.sh
scripts/lib/asyncthink-integration.sh
scripts/lib/dependency-visualizer.sh
scripts/lib/error-classifier.sh
scripts/lib/feature-flags.sh
scripts/lib/graceful-degradation.sh
scripts/lib/integration.sh
scripts/lib/markdown-parser.sh
scripts/lib/partial-result-handler.sh
scripts/lib/task-executor.sh
scripts/lite-mode/lite-mode-checker.sh
scripts/lite-mode/lite-mode-orchestrator.sh
scripts/lite-mode/setup-wizard.sh
scripts/manual-quad-review.sh
scripts/migration/analyze-dependencies.sh
scripts/migration/check-migration-health.sh
scripts/migration/rollback-to-v3.2.sh
scripts/orchestrate/lib/join-policy.sh
scripts/orchestrate/lib/multi-ai-ai-interface-refactored.sh
scripts/orchestrate/lib/multi-ai-ai-interface.sh
```

---

Generated by: scripts/migration/analyze-dependencies.sh
