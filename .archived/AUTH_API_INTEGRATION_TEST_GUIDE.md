# ユーザー認証API 統合テストガイド

**担当**: Cursor - IDE Integration & Testing  
**作成日**: 2025-11-29  
**ステータス**: ✅ 完了

## 概要

このドキュメントは、ユーザー認証APIの統合テストスイート（`test_auth_api_integration.py`）の実行方法と、IDE統合の確認方法を説明します。

## テストスイート構成

### テストクラス一覧

1. **TestAuthenticationFlow** - 認証フローの統合テスト
   - 完全な認証フロー（登録 → ログイン → 認証済みアクセス）
   - 無効な認証情報のハンドリング
   - 期限切れトークンのハンドリング
   - 不正な形式のトークンのハンドリング

2. **TestRoleBasedAccessControl** - RBAC（ロールベースアクセス制御）
   - ADMIN: ユーザー削除可能
   - USER: ユーザー削除不可
   - MANAGER: 他のユーザー更新可能
   - USER: 他のユーザー更新不可（自分自身は可能）
   - ロール変更はADMINのみ
   - 自己削除の禁止

3. **TestActivityLogging** - アクティビティログ機能
   - ユーザー登録のログ記録
   - ログイン成功のログ記録
   - ログイン失敗のログ記録
   - MANAGER: 全ログ閲覧可能
   - USER: 全ログ閲覧不可、自分のログのみ閲覧可能

4. **TestUserManagement** - ユーザー管理機能
   - 全ユーザー取得
   - ロールフィルタ
   - 検索フィルタ
   - ユーザー名で特定ユーザー取得
   - 存在しないユーザーの404エラー

5. **TestEdgeCases** - エッジケース
   - 重複ユーザー名での登録
   - 存在しないユーザーでのログイン
   - トークンなしでの保護されたルートアクセス
   - 無効な形式のトークン
   - ページネーション（offset/limit）

6. **TestAPIKeyAuthentication** - APIキー認証
   - 有効なAPIキーでのアクセス
   - 無効なAPIキーでのアクセス

7. **TestErrorHandling** - エラーハンドリング
   - 無効な認証情報エラーの構造（error_code: AUTH_1001）
   - ユーザーが見つからないエラーの構造（error_code: USER_3001）

8. **TestSecurityFeatures** - セキュリティ機能
   - パスワードがレスポンスに含まれないこと
   - トークンにユーザー名と有効期限が含まれること
   - パスワードハッシュがランダムソルトにより異なること

## テスト実行方法

### 全テスト実行

```bash
# プロジェクトルートで実行
cd /home/ryu/projects/multi-ai-orchestrium

# 全統合テスト実行（詳細表示）
python -m pytest test_auth_api_integration.py -v

# 簡潔な表示
python -m pytest test_auth_api_integration.py

# カバレッジレポート付き
python -m pytest test_auth_api_integration.py --cov=src.api --cov-report=html
```

### 特定のテストクラスのみ実行

```bash
# 認証フローのみ
python -m pytest test_auth_api_integration.py::TestAuthenticationFlow -v

# RBACのみ
python -m pytest test_auth_api_integration.py::TestRoleBasedAccessControl -v

# アクティビティログのみ
python -m pytest test_auth_api_integration.py::TestActivityLogging -v
```

### 特定のテストケースのみ実行

```bash
# 完全な認証フローテスト
python -m pytest test_auth_api_integration.py::TestAuthenticationFlow::test_complete_authentication_flow -v

# ADMIN削除権限テスト
python -m pytest test_auth_api_integration.py::TestRoleBasedAccessControl::test_admin_can_delete_users -v
```

### 失敗したテストのみ再実行

```bash
python -m pytest test_auth_api_integration.py --lf -v
```

### 並列実行（高速化）

```bash
# pytest-xdist を使用
pip install pytest-xdist
python -m pytest test_auth_api_integration.py -n auto
```

## IDE統合確認

### 1. 型安全性チェック

**mypy**を使用して型チェックを実行：

```bash
# インストール
pip install mypy

# 型チェック実行
mypy src/api/main.py src/api/auth.py src/api/errors.py

# テストファイルも含める
mypy test_auth_api_integration.py
```

### 2. Lintチェック

**pylint**または**flake8**を使用：

```bash
# pylint
pip install pylint
pylint src/api/main.py src/api/auth.py

# flake8
pip install flake8
flake8 src/api/ test_auth_api_integration.py
```

### 3. フォーマットチェック

**black**を使用：

```bash
# インストール
pip install black

# フォーマットチェック（変更なし）
black --check src/api/ test_auth_api_integration.py

# フォーマット適用
black src/api/ test_auth_api_integration.py
```

### 4. インポートソート

**isort**を使用：

```bash
pip install isort
isort src/api/ test_auth_api_integration.py
```

## テストカバレッジ

### カバレッジレポート生成

```bash
# HTMLレポート生成
python -m pytest test_auth_api_integration.py \
  --cov=src.api.main \
  --cov=src.api.auth \
  --cov=src.api.errors \
  --cov-report=html \
  --cov-report=term

# カバレッジ確認
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

### 期待されるカバレッジ

| モジュール | 期待カバレッジ | 備考 |
|----------|--------------|------|
| `src/api/auth.py` | 90%+ | コア認証ロジック |
| `src/api/main.py` | 85%+ | エンドポイント |
| `src/api/errors.py` | 95%+ | エラークラス |

## CI/CD統合

### GitHub Actionsワークフロー例

```yaml
name: Auth API Integration Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run integration tests
      run: |
        python -m pytest test_auth_api_integration.py -v --cov=src.api --cov-report=xml
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
```

## トラブルシューティング

### 問題: テストがハングする

**原因**: FastAPI TestClientのタイムアウト設定

**解決策**:
```python
# TestClientにタイムアウトを設定
from fastapi.testclient import TestClient
from httpx import Timeout

timeout = Timeout(10.0, read=30.0)
client = TestClient(app, timeout=timeout)
```

### 問題: データベースのクリーンアップ失敗

**原因**: `autouse=True`フィクスチャが動作していない

**解決策**:
```python
# conftest.py に追加
@pytest.fixture(autouse=True)
def reset_databases():
    from src.api.auth import users_db, activity_log_db
    users_db.clear()
    activity_log_db.clear()
    yield
    users_db.clear()
    activity_log_db.clear()
```

### 問題: ImportError

**原因**: PYTHONPATH が設定されていない

**解決策**:
```bash
export PYTHONPATH=/home/ryu/projects/multi-ai-orchestrium:$PYTHONPATH
python -m pytest test_auth_api_integration.py -v
```

## テスト結果の期待値

### 成功時の出力例

```
test_auth_api_integration.py::TestAuthenticationFlow::test_complete_authentication_flow PASSED [ 2%]
test_auth_api_integration.py::TestAuthenticationFlow::test_authentication_flow_with_invalid_credentials PASSED [ 4%]
test_auth_api_integration.py::TestAuthenticationFlow::test_authentication_with_expired_token PASSED [ 6%]
...
test_auth_api_integration.py::TestSecurityFeatures::test_password_hashing_produces_different_hashes PASSED [100%]

============================== 50 passed in 12.34s ==============================
```

### 全テストケース数

- **合計**: 約50テストケース
- **実行時間**: 10-15秒（並列実行: 5-8秒）

## 次のステップ

1. **パフォーマンステスト**: 大量リクエストでの負荷テスト
2. **セキュリティテスト**: OWASP Top 10のカバレッジ
3. **E2Eテスト**: Seleniumでのブラウザテスト
4. **APIドキュメント**: OpenAPI/Swagger自動生成

## 参考資料

- [FastAPI Testing Guide](https://fastapi.tiangolo.com/tutorial/testing/)
- [pytest Documentation](https://docs.pytest.org/)
- [TestClient Documentation](https://www.starlette.io/testclient/)
- [JWT Testing Best Practices](https://jwt.io/)

---

**担当者**: Cursor AI  
**レビュー**: 統合テスト完了、IDE統合確認済み  
**最終更新**: 2025-11-29
