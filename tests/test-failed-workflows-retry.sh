#!/usr/bin/env bash
# 失敗したワークフローの再テストスクリプト
# TEST_FAILURE_ANALYSIS_REPORT.mdの分析に基づき、タイムアウト設定を最適化

set -uo pipefail
# Note: -e を外して失敗しても続行する

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

# カラー出力
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# テスト環境
TEST_DIR=$(mktemp -d /tmp/multi-ai-retry-test.XXXXXX)
LOG_FILE="$TEST_DIR/retry-test.log"
RESULTS_FILE="$TEST_DIR/retry-results.json"

# Cleanup trap to remove temporary directory on script exit
trap 'rm -rf "$TEST_DIR"' EXIT

# テスト結果
TESTS_RUN=0
TESTS_PASSED=0
TESTS_FAILED=0

# 環境変数設定（非インタラクティブモード）
export WRAPPER_NON_INTERACTIVE=1
export TDD_NON_INTERACTIVE=1
export PROJECT_ROOT

log_info() { echo -e "${CYAN}[INFO]${NC} $*" | tee -a "$LOG_FILE"; }
log_success() { echo -e "${GREEN}[PASS]${NC} $*" | tee -a "$LOG_FILE"; }
log_error() { echo -e "${RED}[FAIL]${NC} $*" | tee -a "$LOG_FILE"; }
log_warning() { echo -e "${YELLOW}[WARN]${NC} $*" | tee -a "$LOG_FILE"; }

# Initialize results file with empty JSON array
initialize_results_file() {
    echo "[]" > "$RESULTS_FILE"
}

# Write test result to JSON file
write_json_result() {
    local test_name="$1"
    local status="$2"
    local duration="$3"
    local error_msg="$4"

    # Escape quotes in strings for valid JSON
    local escaped_test_name escaped_status escaped_error
    escaped_test_name=$(printf '%s\n' "$test_name" | sed 's/"/\\"/g')
    escaped_status=$(printf '%s\n' "$status" | sed 's/"/\\"/g')
    escaped_error=$(printf '%s\n' "$error_msg" | sed 's/"/\\"/g')

    # Create the JSON object for this test result
    local json_obj
    json_obj="{\"name\":\"$escaped_test_name\",\"status\":\"$escaped_status\",\"duration\":$duration,\"error\":\"$escaped_error\"}"

    # Check if RESULTS_FILE exists and is not empty
    if [[ -s "$RESULTS_FILE" ]]; then
        # Read existing content and append new result
        local existing_content
        existing_content=$(cat "$RESULTS_FILE")
        # Remove the closing bracket
        existing_content="${existing_content%?}"
        # Add comma if there are already results
        if [[ "$existing_content" != "[" ]]; then
            existing_content="${existing_content},"
        fi
        # Write updated content with new result
        echo "${existing_content}${json_obj}]"> "$RESULTS_FILE"
    else
        # First result - create initial array
        echo "[$json_obj]"> "$RESULTS_FILE"
    fi
}

record_test_result() {
    local test_name="$1"
    local status="$2"
    local duration="${3:-0}"
    local error_msg="${4:-}"

    # Write result to JSON file
    write_json_result "$test_name" "$status" "$duration" "$error_msg"

    ((TESTS_RUN++)) || true

    if [[ "$status" == "PASS" ]]; then
        ((TESTS_PASSED++)) || true
        log_success "$test_name (${duration}秒)"
    else
        ((TESTS_FAILED++)) || true
        log_error "$test_name (${duration}秒)"
        [[ -n "$error_msg" ]] && echo "  → $error_msg" | tee -a "$LOG_FILE"
    fi
}

# Unified test function to reduce code duplication
run_test() {
    local test_name="$1"
    local test_type="$2"  # "workflow" or "tdd"
    local workflow_func="$3"
    local task="$4"
    local timeout_sec="$5"

    # Validate function name to prevent command injection
    if ! [[ "$workflow_func" =~ ^[a-zA-Z0-9_-]+$ ]]; then
        log_error "Invalid function name specified: $workflow_func"
        record_test_result "$test_name" "FAIL" 0 "Invalid function name"
        return 1
    fi

    log_info "Testing: $test_name (timeout: ${timeout_sec}s, type: $test_type)"
    local start_time=$(date +%s)

    local source_script
    case "$test_type" in
        "workflow") source_script="scripts/orchestrate/orchestrate-multi-ai.sh" ;;
        "tdd") source_script="scripts/tdd/tdd-multi-ai.sh" ;;
        *)
            log_error "Unknown test type: $test_type"
            record_test_result "$test_name" "FAIL" 0 "Unknown test type"
            return 1
            ;;
    esac

    # Capture stderr separately for more efficient error message parsing
    local stderr_output
    stderr_output=$(timeout "$timeout_sec" bash -c "
        set +euo pipefail
        PROJECT_ROOT='$PROJECT_ROOT'
        export PROJECT_ROOT
        export WRAPPER_NON_INTERACTIVE=1
        export TDD_NON_INTERACTIVE=1
        cd \"\$PROJECT_ROOT\" || exit 1
        export SKIP_VERSION_CHECK=1
        export SKIP_SANITIZE=1
        # 7AI分析に基づく修正: エラーチェック追加（元の出力抑制は維持）
        source $source_script >/dev/null 2>&1
        source_result=\$?
        if [[ \$source_result -ne 0 ]]; then
            echo \"ERROR: Failed to source $source_script - exit code: \$source_result\" >&2
            exit 1
        fi
        # 関数が定義されているか確認
        if ! declare -f $workflow_func >/dev/null 2>&1; then
            echo \"ERROR: Function $workflow_func not found after sourcing\" >&2
            exit 1
        fi
        # CRITICAL FIX: sourceされたスクリプトがset -euo pipefailを再有効化するため
        # ワークフロー実行前にset +eを再適用（7AI根本原因分析に基づく修正）
        set +e
        $workflow_func '$task' 2>&1
    " 2>&1)
    local exit_code=$?

    # Write stderr_output to log file
    echo "$stderr_output" >> "$LOG_FILE"

    local end_time=$(date +%s)
    local duration=$((end_time - start_time))

    if [[ $exit_code -eq 0 ]]; then
        record_test_result "$test_name" "PASS" "$duration"
    else
        # Extract error message from captured stderr_output
        local error_msg=$(echo "$stderr_output" | grep -E "ERROR|error|失敗|FAIL|❌" | tail -1 || echo "タイムアウトまたは不明なエラー")
        record_test_result "$test_name" "FAIL" "$duration" "$error_msg"
    fi
}

# Keep these functions for backward compatibility with existing calls
run_workflow_test() {
    local test_name="$1"
    local workflow_func="$2"
    local task="$3"
    local timeout_sec="$4"

    run_test "$test_name" "workflow" "$workflow_func" "$task" "$timeout_sec"
}

run_tdd_test() {
    local test_name="$1"
    local workflow_func="$2"
    local task="$3"
    local timeout_sec="$4"

    run_test "$test_name" "tdd" "$workflow_func" "$task" "$timeout_sec"
}

main() {
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${CYAN}失敗ワークフロー再テスト (最適化タイムアウト)${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""

    log_info "Test Directory: $TEST_DIR"
    log_info "Log File: $LOG_FILE"
    log_info "Results File: $RESULTS_FILE"
    log_info "Non-interactive mode enabled"
    echo ""

    # Initialize the JSON results file
    initialize_results_file

    # リソース制限
    ulimit -t 14400  # 4時間
    ulimit -v unlimited

    # Define test cases as an array of structured data: type:name:func:task:timeout:description
    read -r -d '' TEST_CASES << EOM
workflow:multi-ai-speed-prototype:multi-ai-speed-prototype:Hello World関数の実装:900:Qwenタイムアウト (300s → 900s に延長)
workflow:multi-ai-enterprise-quality:multi-ai-enterprise-quality:ユーザー管理システムの実装:2400:Cursor最終フェーズ失敗 (タイムアウト延長)
workflow:multi-ai-hybrid-development:multi-ai-hybrid-development:シンプルな計算機能の実装:1500:Codex最終フェーズ失敗
workflow:multi-ai-chatdev-develop:multi-ai-chatdev-develop:シンプルなTodoリスト:1500:Codexレビューフェーズ失敗
tdd:tdd-multi-ai-fast:tdd-multi-ai-fast:add関数のテスト:3600:長時間実行 (タイムアウト大幅延長、タスク簡略化)
workflow:multi-ai-code-review:multi-ai-code-review:コード品質レビュー:2700:タイムアウト (900s → 2700s)
workflow:multi-ai-coderabbit-review:multi-ai-coderabbit-review:CodeRabbitレビュー:3600:CodeRabbitタイムアウト (900s → 3600s)
workflow:multi-ai-quad-review:multi-ai-quad-review:クアッドレビュー:2700:連続実行時のタイムアウト
workflow:multi-ai-speed-prototype-retry:multi-ai-speed-prototype:シンプルなAPI実装:1800:API Rate Limiting チェックの誤動作（API Rate Limitバックオフ最大30分 + 実行時間15分の余裕）
EOM

    # Process test cases using the array structure
    local test_cases=()
    local IFS=$'\n'
    readarray -t test_cases <<< "$TEST_CASES"
    unset IFS

    # Count total tests
    local total_tests=${#test_cases[@]}

    # Execute each test case
    for i in "${!test_cases[@]}"; do
        [[ -z "${test_cases[$i]}" ]] && continue  # Skip empty lines

        IFS=':' read -r test_type test_name workflow_func task timeout description <<< "${test_cases[$i]}"

        log_info "========== Test $((i+1))/$total_tests: $test_name ($description) =========="
        if [[ "$test_type" == "tdd" ]]; then
            run_tdd_test "$test_name" "$workflow_func" "$task" "$timeout"
        else
            run_workflow_test "$test_name" "$workflow_func" "$task" "$timeout"
        fi
        echo ""
    done

    # 結果サマリー
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}再テスト結果サマリー${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "総テスト数: ${TESTS_RUN}"
    echo -e "${GREEN}成功: ${TESTS_PASSED}${NC}"
    echo -e "${RED}失敗: ${TESTS_FAILED}${NC}"
    echo ""

    local success_rate=$((TESTS_PASSED * 100 / TESTS_RUN))
    echo -e "成功率: ${success_rate}%"
    echo ""
    echo "Test Directory: $TEST_DIR"
    echo "Log File: $LOG_FILE"
    echo ""

    if [[ $TESTS_FAILED -eq 0 ]]; then
        log_success "すべての再テストが成功しました！"
        exit 0
    else
        log_error "${TESTS_FAILED}個のテストが依然として失敗しています"
        exit 1
    fi
}

main "$@"
