#!/bin/bash
# Multi-AI Orchestrium - 開発環境セットアップスクリプト
# 認証APIの開発環境を自動構築

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# カラー出力設定
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

# エラーハンドラ
error_exit() {
    log_error "$1"
    exit 1
}

# Python バージョンチェック
check_python_version() {
    log_info "Pythonバージョンを確認中..."
    
    if ! command -v python3 &> /dev/null; then
        error_exit "Python 3 が見つかりません。Python 3.8以上をインストールしてください。"
    fi
    
    python_version=$(python3 --version | awk '{print $2}')
    major_version=$(echo "$python_version" | cut -d. -f1)
    minor_version=$(echo "$python_version" | cut -d. -f2)
    
    if [ "$major_version" -lt 3 ] || { [ "$major_version" -eq 3 ] && [ "$minor_version" -lt 8 ]; }; then
        error_exit "Python 3.8以上が必要です。現在: $python_version"
    fi
    
    log_success "Python $python_version を検出"
}

# 仮想環境作成
setup_virtualenv() {
    log_info "Python仮想環境をセットアップ中..."
    
    cd "$PROJECT_ROOT"
    
    if [ -d "venv" ]; then
        log_warning "既存の仮想環境を検出しました。削除して再作成しますか? (y/N)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            rm -rf venv
            log_info "既存の仮想環境を削除しました"
        else
            log_info "既存の仮想環境を使用します"
            return 0
        fi
    fi
    
    python3 -m venv venv
    log_success "仮想環境を作成しました: venv/"
}

# 依存パッケージインストール
install_dependencies() {
    log_info "依存パッケージをインストール中..."
    
    cd "$PROJECT_ROOT"
    
    # 仮想環境をアクティベート
    source venv/bin/activate
    
    # pipをアップグレード
    pip install --upgrade pip setuptools wheel
    
    # requirements.txtから依存関係をインストール
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
        log_success "依存パッケージをインストールしました"
    else
        log_warning "requirements.txt が見つかりません"
    fi
    
    # 開発用追加パッケージ
    log_info "開発用パッケージをインストール中..."
    pip install pytest pytest-cov pytest-asyncio httpx black flake8 mypy
    log_success "開発用パッケージをインストールしました"
}

# 環境変数ファイル作成
setup_env_file() {
    log_info "環境変数ファイルをセットアップ中..."
    
    cd "$PROJECT_ROOT"
    
    if [ -f ".env" ]; then
        log_warning ".env ファイルが既に存在します。スキップします。"
        return 0
    fi
    
    # ランダムなシークレットキー生成
    jwt_secret=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    api_key=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    
    cat > .env << EOF
# Multi-AI Orchestrium API - Environment Variables
# Generated: $(date)

# JWT Authentication
JWT_SECRET_KEY=${jwt_secret}
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API Key Authentication
ORCHESTRIUM_API_KEY=${api_key}

# Server Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=true

# Development Mode
DEBUG=true
EOF
    
    log_success ".env ファイルを作成しました"
    log_info "生成されたAPIキー: $api_key"
    log_warning "本番環境では必ず .env ファイルのシークレットを変更してください"
}

# ディレクトリ構造作成
setup_directory_structure() {
    log_info "ディレクトリ構造を作成中..."
    
    cd "$PROJECT_ROOT"
    
    mkdir -p logs/{api,tests}
    mkdir -p data/{db,cache}
    mkdir -p tests/{unit,integration,e2e}
    
    log_success "ディレクトリ構造を作成しました"
}

# データベース初期化（将来の拡張用）
setup_database() {
    log_info "データベースセットアップをスキップ（現在はインメモリ）"
    # 将来的にPostgreSQL/MySQLのセットアップをここに追加
}

# 開発用スクリプト作成
create_dev_scripts() {
    log_info "開発用スクリプトを作成中..."
    
    cd "$PROJECT_ROOT"
    
    # API起動スクリプト
    if [ ! -f "start-api-dev.sh" ]; then
        cat > start-api-dev.sh << 'EOF'
#!/bin/bash
# Development API Server Launcher

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

# Load environment variables
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# Activate virtual environment
source venv/bin/activate

# Start API server
echo "Starting Multi-AI Orchestrium API (Development Mode)..."
echo "API Documentation: http://localhost:8000/docs"
echo "ReDoc: http://localhost:8000/redoc"
echo ""

uvicorn src.api.main:app --host ${API_HOST:-0.0.0.0} --port ${API_PORT:-8000} --reload
EOF
        chmod +x start-api-dev.sh
        log_success "start-api-dev.sh を作成しました"
    fi
    
    # テスト実行スクリプト
    if [ ! -f "run-tests.sh" ]; then
        cat > run-tests.sh << 'EOF'
#!/bin/bash
# Test Runner Script

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

# Activate virtual environment
source venv/bin/activate

# Run tests with coverage
echo "Running test suite..."
pytest test_*.py -v --cov=src --cov-report=html --cov-report=term

echo ""
echo "Coverage report generated: htmlcov/index.html"
EOF
        chmod +x run-tests.sh
        log_success "run-tests.sh を作成しました"
    fi
}

# テスト実行
run_tests() {
    log_info "テストを実行中..."
    
    cd "$PROJECT_ROOT"
    source venv/bin/activate
    
    # 基本的なインポートテスト
    python3 -c "from src.api.auth import hash_password; print('✓ auth module')" || error_exit "auth module のインポートに失敗"
    python3 -c "from src.api.main import app; print('✓ main module')" || error_exit "main module のインポートに失敗"
    python3 -c "from src.api.errors import APIError; print('✓ errors module')" || error_exit "errors module のインポートに失敗"
    
    log_success "全モジュールのインポートに成功"
    
    # pytest実行（オプション）
    if command -v pytest &> /dev/null; then
        log_info "pytestでテストを実行しますか? (y/N)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            pytest test_*.py -v || log_warning "一部のテストが失敗しました"
        fi
    fi
}

# セットアップ情報表示
display_setup_info() {
    cat << EOF

${GREEN}┌─────────────────────────────────────────────────────────┐${NC}
${GREEN}│  Multi-AI Orchestrium 開発環境セットアップ完了！          │${NC}
${GREEN}└─────────────────────────────────────────────────────────┘${NC}

${BLUE}次のステップ:${NC}

1. 仮想環境をアクティベート:
   ${YELLOW}source venv/bin/activate${NC}

2. API サーバーを起動:
   ${YELLOW}./start-api-dev.sh${NC}
   
   または:
   ${YELLOW}uvicorn src.api.main:app --reload${NC}

3. API ドキュメントを確認:
   ${YELLOW}http://localhost:8000/docs${NC}

4. テストを実行:
   ${YELLOW}./run-tests.sh${NC}
   
   または:
   ${YELLOW}pytest test_*.py -v${NC}

5. API にアクセス:
   ${YELLOW}curl http://localhost:8000/health${NC}

${BLUE}環境変数ファイル:${NC} .env
${BLUE}ドキュメント:${NC} AUTH_API.md, USER_MANAGEMENT.md

EOF
}

# メイン処理
main() {
    log_info "Multi-AI Orchestrium 開発環境セットアップを開始します..."
    echo ""
    
    check_python_version
    setup_virtualenv
    install_dependencies
    setup_env_file
    setup_directory_structure
    setup_database
    create_dev_scripts
    run_tests
    
    echo ""
    display_setup_info
}

# スクリプト実行
main "$@"
