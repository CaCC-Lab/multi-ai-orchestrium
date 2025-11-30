#!/bin/bash
# RESTful API エンドポイントテスト実行スクリプト
# Cursor AI - Test Execution & Coverage Measurement
# Date: 2025-11-27

set -e  # エラーで即座に終了

# カラー定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'  # No Color

# ログ関数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# プロジェクトルートディレクトリ
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

echo "======================================"
echo "  RESTful API テスト実行スクリプト"
echo "======================================"
echo ""

# ステップ1: 環境確認
log_info "ステップ1: 環境確認"
if ! command -v python3 &> /dev/null; then
    log_error "python3 が見つかりません。Pythonをインストールしてください。"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
log_success "Python検出: $PYTHON_VERSION"

if ! command -v pytest &> /dev/null; then
    log_warning "pytest が見つかりません。インストールを試みます..."
    pip install pytest pytest-cov
fi

log_success "pytest検出: $(pytest --version | head -n 1)"
echo ""

# ステップ2: 依存関係確認
log_info "ステップ2: 依存関係確認"
if [ -f "requirements.txt" ]; then
    log_info "requirements.txtから依存関係をインストール中..."
    pip install -r requirements.txt --quiet
    log_success "依存関係のインストール完了"
else
    log_warning "requirements.txt が見つかりません"
fi
echo ""

# ステップ3: テストファイル確認
log_info "ステップ3: テストファイル確認"
TEST_FILE="test_restful_api_endpoints.py"
if [ ! -f "$TEST_FILE" ]; then
    log_error "テストファイル $TEST_FILE が見つかりません"
    exit 1
fi
log_success "テストファイル検出: $TEST_FILE"
echo ""

# ステップ4: テスト実行モード選択
log_info "ステップ4: テスト実行モード"
echo "実行モードを選択してください:"
echo "  1) 基本テスト実行（カバレッジなし）"
echo "  2) カバレッジ付きテスト実行"
echo "  3) 詳細カバレッジレポート生成（HTML + JSON + XML）"
echo "  4) 特定のテストクラスのみ実行"
echo "  5) 失敗テストのみ再実行"
echo ""

# デフォルトモード（非対話時）
MODE=${1:-2}

if [ -z "$1" ]; then
    read -p "モード番号を入力 [2]: " MODE
    MODE=${MODE:-2}
fi

echo ""

# ステップ5: テスト実行
log_info "ステップ5: テスト実行開始"
START_TIME=$(date +%s)

case $MODE in
    1)
        log_info "モード1: 基本テスト実行"
        pytest "$TEST_FILE" -v
        ;;
    2)
        log_info "モード2: カバレッジ付きテスト実行"
        pytest "$TEST_FILE" \
            --cov=src/api \
            --cov-report=term-missing \
            --cov-report=html \
            -v
        ;;
    3)
        log_info "モード3: 詳細カバレッジレポート生成"
        pytest "$TEST_FILE" \
            --cov=src/api \
            --cov-report=html:htmlcov \
            --cov-report=term-missing \
            --cov-report=json:coverage.json \
            --cov-report=xml:coverage.xml \
            -v
        ;;
    4)
        log_info "モード4: 特定のテストクラス実行"
        echo "利用可能なテストクラス:"
        echo "  - TestHealthCheckEndpoint"
        echo "  - TestRootEndpoint"
        echo "  - TestUserRegistrationEndpoint"
        echo "  - TestUserLoginEndpoint"
        echo "  - TestProtectedEndpoints"
        echo "  - TestAPIKeyProtectedEndpoint"
        echo "  - TestUserManagementEndpoints"
        echo "  - TestUserDeletionEndpoint"
        echo "  - TestActivityLogEndpoints"
        echo "  - TestUsersEndpointWithFilters"
        echo ""
        read -p "テストクラス名を入力: " TEST_CLASS
        pytest "$TEST_FILE::$TEST_CLASS" \
            --cov=src/api \
            --cov-report=term-missing \
            -v
        ;;
    5)
        log_info "モード5: 失敗テストのみ再実行"
        pytest "$TEST_FILE" \
            --lf \
            --cov=src/api \
            --cov-report=term-missing \
            -v
        ;;
    *)
        log_error "無効なモード番号: $MODE"
        exit 1
        ;;
esac

TEST_EXIT_CODE=$?
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

echo ""
echo "======================================"

# ステップ6: 結果サマリー
if [ $TEST_EXIT_CODE -eq 0 ]; then
    log_success "全テストが成功しました！"
else
    log_error "テストが失敗しました（終了コード: $TEST_EXIT_CODE）"
fi

log_info "実行時間: ${DURATION}秒"
echo "======================================"
echo ""

# ステップ7: カバレッジレポート確認
if [ $MODE -ge 2 ]; then
    log_info "カバレッジレポート:"
    if [ -f "htmlcov/index.html" ]; then
        log_success "HTMLカバレッジレポート: htmlcov/index.html"
        echo "          ブラウザで開く: open htmlcov/index.html (macOS) または xdg-open htmlcov/index.html (Linux)"
    fi
    if [ -f "coverage.json" ]; then
        log_success "JSONカバレッジレポート: coverage.json"
    fi
    if [ -f "coverage.xml" ]; then
        log_success "XMLカバレッジレポート: coverage.xml"
    fi
    echo ""
fi

# ステップ8: 追加アクション提案
if [ $TEST_EXIT_CODE -ne 0 ]; then
    log_warning "テスト失敗時のデバッグ方法:"
    echo "  1) 詳細ログを確認: pytest $TEST_FILE -v --tb=long"
    echo "  2) 特定のテストのみ実行: pytest $TEST_FILE::<TestClass>::<test_method> -v -s"
    echo "  3) pdbデバッガー使用: pytest $TEST_FILE --pdb"
    echo ""
fi

exit $TEST_EXIT_CODE
