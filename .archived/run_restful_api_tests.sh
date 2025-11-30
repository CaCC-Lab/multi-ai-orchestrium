#!/bin/bash
# RESTful API エンドポイントテストの実行スクリプト

set -e

echo "=========================================="
echo "RESTful API エンドポイントテスト実行"
echo "=========================================="
echo ""

# テスト環境の確認
echo "## テスト環境確認"
echo "Python version: $(python3 --version)"
echo "Pytest version: $(python3 -m pytest --version 2>/dev/null || echo 'pytest not installed')"
echo ""

# 依存関係の確認
echo "## 依存関係確認"
if python3 -c "import pytest" 2>/dev/null; then
    echo "✓ pytest installed"
else
    echo "✗ pytest not installed - Installing..."
    pip3 install pytest pytest-cov fastapi httpx sqlalchemy 2>&1 | tail -5
fi

if python3 -c "import fastapi" 2>/dev/null; then
    echo "✓ fastapi installed"
else
    echo "✗ fastapi not installed"
fi

if python3 -c "import sqlalchemy" 2>/dev/null; then
    echo "✓ sqlalchemy installed"
else
    echo "✗ sqlalchemy not installed"
fi
echo ""

# テストの実行
echo "## テスト実行"
echo "Running: pytest test_restful_api_endpoints.py test_restful_api_failure_scenarios.py -v --tb=short"
echo ""

python3 -m pytest test_restful_api_endpoints.py test_restful_api_failure_scenarios.py \
    -v \
    --tb=short \
    --color=yes \
    2>&1

echo ""
echo "=========================================="
echo "テスト実行完了"
echo "=========================================="
