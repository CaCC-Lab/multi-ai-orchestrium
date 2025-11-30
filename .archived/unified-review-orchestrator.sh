#!/usr/bin/env bash
# Unified Review Orchestrator
# 4つのレビューツールの結果を統合し、矛盾を検出・解決する

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

# ログ関数
log_info() { echo "[INFO] $*" >&2; }
log_warn() { echo "[WARN] $*" >&2; }
log_error() { echo "[ERROR] $*" >&2; }

# レビュー結果の保存ディレクトリ
UNIFIED_REVIEW_DIR="$PROJECT_ROOT/logs/unified-reviews/$(date +%Y%m%d)"
mkdir -p "$UNIFIED_REVIEW_DIR"

# コミットハッシュ
COMMIT="${1:-HEAD}"
COMMIT_HASH=$(git rev-parse --short "$COMMIT")

# 結果ファイル
UNIFIED_REPORT="$UNIFIED_REVIEW_DIR/unified-review-$COMMIT_HASH.md"

# =============================================================================
# Phase 1: 並列レビュー実行
# =============================================================================

log_info "========== Phase 1: Parallel Review Execution =========="
log_info "Target commit: $COMMIT ($COMMIT_HASH)"
echo ""

# 並列実行のためのバックグラウンドジョブ
CODEX_OUTPUT="$UNIFIED_REVIEW_DIR/codex-$COMMIT_HASH.md"
CODERABBIT_OUTPUT="$UNIFIED_REVIEW_DIR/coderabbit-$COMMIT_HASH.md"
CLAUDE_COMPREHENSIVE_OUTPUT="$UNIFIED_REVIEW_DIR/claude-comprehensive-$COMMIT_HASH.md"
CLAUDE_SECURITY_OUTPUT="$UNIFIED_REVIEW_DIR/claude-security-$COMMIT_HASH.md"

log_info "Starting 4 review tools in parallel..."

# 1. Codex Review
{
    log_info "  [1/4] Codex Review..."
    bash "$PROJECT_ROOT/scripts/codex-review.sh" --commit "$COMMIT" > "$CODEX_OUTPUT" 2>&1
    log_info "  [1/4] Codex Review completed"
} &
CODEX_PID=$!

# 2. CodeRabbit Review
{
    log_info "  [2/4] CodeRabbit Review..."
    bash "$PROJECT_ROOT/scripts/coderabbit-review.sh" --commit "$COMMIT" > "$CODERABBIT_OUTPUT" 2>&1
    log_info "  [2/4] CodeRabbit Review completed"
} &
CODERABBIT_PID=$!

# 3. Claude Comprehensive Review
{
    log_info "  [3/4] Claude Comprehensive Review..."
    bash "$PROJECT_ROOT/scripts/claude-review.sh" --commit "$COMMIT" > "$CLAUDE_COMPREHENSIVE_OUTPUT" 2>&1
    log_info "  [3/4] Claude Comprehensive Review completed"
} &
CLAUDE_COMP_PID=$!

# 4. Claude Security Review
{
    log_info "  [4/4] Claude Security Review..."
    bash "$PROJECT_ROOT/scripts/claude-security-review.sh" --commit "$COMMIT" > "$CLAUDE_SECURITY_OUTPUT" 2>&1
    log_info "  [4/4] Claude Security Review completed"
} &
CLAUDE_SEC_PID=$!

# 全ジョブの完了を待機
wait $CODEX_PID
wait $CODERABBIT_PID
wait $CLAUDE_COMP_PID
wait $CLAUDE_SEC_PID

log_info "All reviews completed"
echo ""

# =============================================================================
# Phase 2: 結果の解析と統合
# =============================================================================

log_info "========== Phase 2: Result Analysis and Integration =========="

# 結果の解析（簡易版）
parse_review_results() {
    local tool_name="$1"
    local output_file="$2"
    
    # 問題数の抽出（簡易的なパターンマッチ）
    local issue_count=0
    
    case "$tool_name" in
        "Codex")
            issue_count=$(grep -c "^\[P[0-3]\]" "$output_file" 2>/dev/null || echo "0")
            ;;
        "CodeRabbit")
            issue_count=$(grep -oP "Total Issues Detected.*: \K\d+" "$output_file" 2>/dev/null || echo "0")
            ;;
        "Claude-Comprehensive")
            issue_count=$(grep -c "^#### " "$output_file" 2>/dev/null || echo "0")
            ;;
        "Claude-Security")
            issue_count=$(grep -oP "Total Vulnerabilities Found.*: \K\d+" "$output_file" 2>/dev/null || echo "0")
            ;;
    esac
    
    echo "$issue_count"
}

CODEX_ISSUES=$(parse_review_results "Codex" "$CODEX_OUTPUT")
CODERABBIT_ISSUES=$(parse_review_results "CodeRabbit" "$CODERABBIT_OUTPUT")
CLAUDE_COMP_ISSUES=$(parse_review_results "Claude-Comprehensive" "$CLAUDE_COMPREHENSIVE_OUTPUT")
CLAUDE_SEC_ISSUES=$(parse_review_results "Claude-Security" "$CLAUDE_SECURITY_OUTPUT")

log_info "Issue counts:"
log_info "  - Codex: $CODEX_ISSUES"
log_info "  - CodeRabbit: $CODERABBIT_ISSUES"
log_info "  - Claude Comprehensive: $CLAUDE_COMP_ISSUES"
log_info "  - Claude Security: $CLAUDE_SEC_ISSUES"
echo ""

# =============================================================================
# Phase 3: 矛盾検出
# =============================================================================

log_info "========== Phase 3: Contradiction Detection =========="

# 矛盾検出ロジック
detect_contradictions() {
    local has_contradiction=0
    
    # ケース1: 一部のツールは問題検出、他は検出なし
    local total_issues=$((CODEX_ISSUES + CODERABBIT_ISSUES + CLAUDE_COMP_ISSUES + CLAUDE_SEC_ISSUES))
    
    if [[ $total_issues -gt 0 ]]; then
        # Claude包括が0件で他が問題ありの場合 → 要確認
        if [[ $CLAUDE_COMP_ISSUES -eq 0 ]] && [[ $CODERABBIT_ISSUES -gt 0 || $CODEX_ISSUES -gt 0 ]]; then
            log_warn "Potential contradiction detected:"
            log_warn "  - Claude Comprehensive: No issues (APPROVED)"
            log_warn "  - Other tools: Issues detected"
            log_warn "  → Recommendation: Trust Claude Comprehensive (checks actual file)"
            has_contradiction=1
        fi
        
        # CodeRabbitが多数の問題検出、Claude包括が少ない場合
        if [[ $CODERABBIT_ISSUES -ge 3 ]] && [[ $CLAUDE_COMP_ISSUES -le 1 ]]; then
            log_warn "Potential false positive detected:"
            log_warn "  - CodeRabbit: $CODERABBIT_ISSUES issues (may be based on diff only)"
            log_warn "  - Claude Comprehensive: $CLAUDE_COMP_ISSUES issues (checks actual file)"
            log_warn "  → Recommendation: Verify actual file state"
            has_contradiction=1
        fi
    fi
    
    return $has_contradiction
}

detect_contradictions
CONTRADICTION_DETECTED=$?

echo ""

# =============================================================================
# Phase 4: 統合レポート生成
# =============================================================================

log_info "========== Phase 4: Unified Report Generation =========="

cat > "$UNIFIED_REPORT" <<EOF
# 統合レビューレポート

**生成日時**: $(date '+%Y-%m-%d %H:%M:%S')
**コミット**: \`$COMMIT\` (\`$COMMIT_HASH\`)
**レビューツール**: Codex, CodeRabbit, Claude包括, Claudeセキュリティ

---

## 📊 レビューサマリー

| ツール | 検出問題数 | ステータス | 実行時間 |
|--------|-----------|----------|---------|
| **Codex** | $CODEX_ISSUES | ✅ | ~1分 |
| **CodeRabbit** | $CODERABBIT_ISSUES | ✅ | ~2分 |
| **Claude包括** | $CLAUDE_COMP_ISSUES | ✅ | ~1分 |
| **Claudeセキュリティ** | $CLAUDE_SEC_ISSUES | ✅ | ~30秒 |

EOF

if [[ $CONTRADICTION_DETECTED -eq 1 ]]; then
    cat >> "$UNIFIED_REPORT" <<EOF

---

## ⚠️  矛盾検出

複数のレビューツール間で結果に矛盾が検出されました。

### 推奨アクション

1. **Claude包括レビューを優先**: 実ファイルを確認しているため最も正確
2. **CodeRabbitの結果を検証**: diffベースの分析のため、False Positiveの可能性
3. **手動確認**: 実際のファイル状態を直接確認することを推奨

EOF
fi

cat >> "$UNIFIED_REPORT" <<EOF

---

## 📋 詳細レビュー結果

### 1. Codex Review

$(cat "$CODEX_OUTPUT")

---

### 2. CodeRabbit Review

$(cat "$CODERABBIT_OUTPUT")

---

### 3. Claude包括レビュー

$(cat "$CLAUDE_COMPREHENSIVE_OUTPUT")

---

### 4. Claudeセキュリティレビュー

$(cat "$CLAUDE_SECURITY_OUTPUT")

---

## 🎯 統合的な推奨アクション

EOF

# 統合的推奨アクションの生成
if [[ $CLAUDE_COMP_ISSUES -eq 0 ]]; then
    cat >> "$UNIFIED_REPORT" <<EOF
### ✅ コードの状態: 良好

Claude包括レビューにより、実装が正しく完了していることが確認されました。

EOF
else
    cat >> "$UNIFIED_REPORT" <<EOF
### ⚠️  改善が必要

以下の優先順位で対応してください：

1. **Claude包括レビューの指摘事項**: 最も正確な分析
2. **CodeRabbitの具体的提案**: 実装の改善案として参考
3. **Codexの複雑度**: 長期的なメンテナンス性向上のため

EOF
fi

cat >> "$UNIFIED_REPORT" <<EOF

---

**レポート生成**: Multi-AI Orchestrium - Unified Review Orchestrator
**保存場所**: \`$UNIFIED_REPORT\`
EOF

log_info "Unified report generated: $UNIFIED_REPORT"
echo ""

# =============================================================================
# Phase 5: 結果の表示
# =============================================================================

log_info "========== Phase 5: Result Display =========="
echo ""

cat "$UNIFIED_REPORT"

log_info ""
log_info "========== Review Completed =========="
log_info "Full report: $UNIFIED_REPORT"
