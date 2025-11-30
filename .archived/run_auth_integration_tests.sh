#!/bin/bash
#
# ユーザー認証API 統合テスト実行スクリプト
# 担当: Cursor - IDE Integration & Testing
#

set -e  # エラー時に即座終了

PROJECT_ROOT="/home/ryu/projects/multi-ai-orchestrium"
cd "$PROJECT_ROOT"

echo "=========================================="
echo "ユーザー認証API 統合テスト"
echo "担当: Cursor - IDE Integration & Testing"
echo "=========================================="
echo ""

# Step 1: IDE統合確認
echo "Step 1/4: IDE統合確認中..."
python check_ide_integration.py
if [ $? -eq 0 ]; then
    echo "✓ IDE統合確認 成功"
else
    echo "✗ IDE統合確認 失敗"
    exit 1
fi
echo ""

# Step 2: 統合テスト実行
echo "Step 2/4: 統合テスト実行中..."
python -m pytest test_auth_api_integration.py -v --tb=short --maxfail=5 2>&1 | tee test_results.log
if [ $? -eq 0 ]; then
    echo "✓ 統合テスト 成功"
else
    echo "✗ 統合テスト 失敗（詳細: test_results.log）"
    exit 1
fi
echo ""

# Step 3: カバレッジレポート生成
echo "Step 3/4: カバレッジレポート生成中..."
if command -v pytest &> /dev/null; then
    python -m pytest test_auth_api_integration.py \
        --cov=src.api.main \
        --cov=src.api.auth \
        --cov=src.api.errors \
        --cov-report=term \
        --cov-report=html \
        --quiet 2>&1 | tail -20
    
    if [ -d "htmlcov" ]; then
        echo "✓ カバレッジレポート生成 成功 (htmlcov/index.html)"
    else
        echo "⚠ カバレッジレポート生成 スキップ (pytest-cov未インストール)"
    fi
else
    echo "⚠ pytest未インストール、カバレッジスキップ"
fi
echo ""

# Step 4: 静的解析（オプション）
echo "Step 4/4: 静的解析（オプション）..."

# mypy
if command -v mypy &> /dev/null; then
    echo "  • mypy 型チェック実行中..."
    mypy src/api/main.py src/api/auth.py src/api/errors.py --ignore-missing-imports 2>&1 | head -20
    echo "  ✓ mypy 完了"
else
    echo "  ⚠ mypy未インストール（推奨: pip install mypy）"
fi

# flake8
if command -v flake8 &> /dev/null; then
    echo "  • flake8 スタイルチェック実行中..."
    flake8 src/api/ test_auth_api_integration.py --max-line-length=120 --extend-ignore=E501 2>&1 | head -20
    echo "  ✓ flake8 完了"
else
    echo "  ⚠ flake8未インストール（推奨: pip install flake8）"
fi

# black
if command -v black &> /dev/null; then
    echo "  • black フォーマットチェック実行中..."
    black --check src/api/ test_auth_api_integration.py 2>&1 | head -20
    echo "  ✓ black 完了"
else
    echo "  ⚠ black未インストール（推奨: pip install black）"
fi

echo ""
echo "=========================================="
echo "✅ すべてのテストと統合確認が完了しました！"
echo "=========================================="
echo ""
echo "生成ファイル:"
echo "  • test_results.log - テスト実行ログ"
if [ -d "htmlcov" ]; then
    echo "  • htmlcov/index.html - カバレッジレポート"
fi
echo ""
echo "次のステップ:"
echo "  • カバレッジレポート確認: xdg-open htmlcov/index.html"
echo "  • 統合テストガイド: AUTH_API_INTEGRATION_TEST_GUIDE.md"
echo ""

exit 0
