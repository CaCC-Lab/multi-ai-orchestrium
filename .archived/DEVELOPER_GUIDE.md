# Multi-AI Orchestrium - 開発者ガイド

## 目次

1. [はじめに](#はじめに)
2. [開発環境セットアップ](#開発環境セットアップ)
3. [アーキテクチャ概要](#アーキテクチャ概要)
4. [APIクライアントライブラリの使用](#apiクライアントライブラリの使用)
5. [エラーハンドリング](#エラーハンドリング)
6. [テスト実行](#テスト実行)
7. [デバッグとトラブルシューティング](#デバッグとトラブルシューティング)
8. [Orchestration Script Development](#orchestration-script-development)
9. [ベストプラクティス](#ベストプラクティス)

---

## はじめに

Multi-AI Orchestrium API は、エンタープライズグレードの認証・認可システムを提供します。このガイドでは、開発者がAPIを効率的に統合・拡張するための情報を提供します。

### 主要機能

- ✅ JWT トークン認証
- ✅ APIキー認証
- ✅ ロールベースアクセス制御（RBAC）
- ✅ 活動ログとオーディットトレイル
- ✅ 型安全なPythonクライアントライブラリ
- ✅ 統一エラーハンドリング

---

## 開発環境セットアップ

### 自動セットアップ（推奨）

最も簡単な方法は、提供されているセットアップスクリプトを使用することです：

```bash
# セットアップスクリプトを実行
bash scripts/setup-dev-env.sh
```

このスクリプトは以下を自動実行します：
- Python仮想環境の作成
- 依存パッケージのインストール
- 環境変数ファイルの生成
- 開発用ディレクトリ構造の作成
- 開発用スクリプトの生成

### 手動セットアップ

手動でセットアップする場合は、以下の手順に従ってください：

#### 1. Python仮想環境の作成

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# または
venv\Scripts\activate  # Windows
```

#### 2. 依存パッケージのインストール

```bash
pip install -r requirements.txt

# 開発用パッケージ
pip install pytest pytest-cov pytest-asyncio httpx black flake8 mypy
```

#### 3. 環境変数の設定

`.env` ファイルを作成：

```bash
# .env
JWT_SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
ORCHESTRIUM_API_KEY=your-api-key-here
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true
```

**重要**: 本番環境では必ず強力なシークレットキーを設定してください！

```python
# シークレットキーの生成例
import secrets
print(secrets.token_urlsafe(32))
```

#### 4. API サーバーの起動

```bash
# 開発モード（自動リロード有効）
./start-api-dev.sh

# または直接uvicornを起動
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

#### 5. API ドキュメントへのアクセス

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## アーキテクチャ概要

### ディレクトリ構造

```
src/api/
├── auth.py          # 認証・認可ロジック
├── main.py          # FastAPI アプリケーション
├── errors.py        # 統一エラーハンドリング
└── client.py        # Pythonクライアントライブラリ

tests/
├── test_auth_api.py          # 認証API テスト
├── test_user_management.py   # ユーザー管理テスト
├── test_user_roles.py        # ロール・権限テスト
├── test_user_search.py       # 検索・フィルタリングテスト
├── test_user_integration.py  # 統合テスト
└── test_api_client.py        # クライアントライブラリテスト

scripts/
└── setup-dev-env.sh  # 開発環境セットアップスクリプト
```

### レイヤー構造

```
┌─────────────────────────────────────┐
│   FastAPI エンドポイント (main.py)   │
├─────────────────────────────────────┤
│   認証・認可ロジック (auth.py)       │
├─────────────────────────────────────┤
│   エラーハンドリング (errors.py)     │
├─────────────────────────────────────┤
│   データモデル (Pydantic)            │
└─────────────────────────────────────┘
```

### 認証フロー

```
1. ユーザー登録
   POST /register
   └─> パスワードハッシュ化
       └─> ユーザーDB保存
           └─> JWTトークン生成
               └─> トークン返却

2. ログイン
   POST /login
   └─> 認証情報検証
       └─> JWTトークン生成
           └─> トークン返却

3. 保護されたエンドポイントへのアクセス
   GET /users/me (Authorization: Bearer <token>)
   └─> トークン検証
       └─> ユーザー情報取得
           └─> レスポンス返却
```

---

## Orchestration Script Development

The `scripts/orchestrate/` directory contains the core logic for the Multi-AI orchestration system. When developing new workflows or scripts, you should utilize the **Multi-AI Core Library**.

### Core Library (`multi-ai-core.sh`)

The `scripts/orchestrate/lib/multi-ai-core.sh` library provides essential utilities:
- **VibeLogger**: Structured JSON logging.
- **Sanitization**: Secure input handling.
- **Semaphores**: Concurrency control.
- **Trap Management**: Robust cleanup handling.

For detailed documentation, see [docs/MULTI_AI_CORE_LIBRARY.md](docs/MULTI_AI_CORE_LIBRARY.md).

---

## APIクライアントライブラリの使用

### 基本的な使用方法

```python
from src.api.client import OrchestiumClient, UserRole

# クライアント初期化
client = OrchestiumClient("http://localhost:8000")

# ユーザー登録
token = client.register(
    username="john_doe",
    email="john@example.com",
    password="secure_password_123",
    role=UserRole.USER
)

# ログイン
token = client.login("john_doe", "secure_password_123")

# 現在のユーザー情報取得
user = client.get_current_user()
print(f"Logged in as: {user.username} ({user.role.value})")
```

### ユーザー管理

```python
# ユーザー一覧取得（フィルタリング）
admin_users = client.list_users(
    role=UserRole.ADMIN,
    search="john",
    limit=50
)

# 特定ユーザーの取得
user = client.get_user("john_doe")

# ユーザー情報の更新
updated_user = client.update_user(
    username="john_doe",
    email="newemail@example.com"
)

# ユーザー削除（ADMIN権限が必要）
client.delete_user("john_doe")
```

### 活動ログの取得

```python
# 自分の活動ログ
my_logs = client.get_my_activity_logs(limit=50)

for log in my_logs:
    print(f"{log.timestamp}: {log.action}")

# 全ユーザーの活動ログ（MANAGER権限が必要）
all_logs = client.get_activity_logs(
    username="john_doe",
    action="user_logged_in",
    limit=100
)

# 活動統計（MANAGER権限が必要）
stats = client.get_activity_stats()
print(f"Total activities: {stats['total_activities']}")
print(f"Top users: {stats['top_users']}")
```

### エラーハンドリング

```python
from src.api.client import APIError

try:
    user = client.get_user("nonexistent")
except APIError as e:
    print(f"Error Code: {e.error_code}")
    print(f"Message: {e.message}")
    print(f"Status: {e.status_code}")
    if e.details:
        print(f"Details: {e.details}")
```

### 高度な使用例

#### ページネーション

```python
# 全ユーザーを50件ずつ取得
offset = 0
limit = 50

while True:
    users = client.list_users(limit=limit, offset=offset)
    if not users:
        break
    
    for user in users:
        print(f"- {user.username}")
    
    offset += limit
```

#### 検索とフィルタリングの組み合わせ

```python
# 無効化されていないADMINユーザーを検索
active_admins = client.list_users(
    role=UserRole.ADMIN,
    disabled=False,
    search="john"
)
```

---

## エラーハンドリング

### エラーコード体系

APIは構造化されたエラーコードを使用します：

| プレフィックス | カテゴリ | 範囲 |
|--------------|---------|------|
| `AUTH_1xxx` | 認証エラー | 1001-1999 |
| `PERM_2xxx` | 権限エラー | 2001-2999 |
| `USER_3xxx` | ユーザーエラー | 3001-3999 |
| `VAL_4xxx` | バリデーションエラー | 4001-4999 |
| `SYS_5xxx` | システムエラー | 5001-5999 |

### 主要なエラーコード

#### 認証エラー
- `AUTH_1001`: 認証情報が無効
- `AUTH_1002`: トークンの有効期限切れ
- `AUTH_1003`: トークンが無効
- `AUTH_1004`: APIキーが無効

#### 権限エラー
- `PERM_2001`: 権限不足
- `PERM_2002`: ロール変更権限なし
- `PERM_2003`: 自己削除の拒否

#### ユーザーエラー
- `USER_3001`: ユーザーが見つからない
- `USER_3002`: ユーザーが既に存在
- `USER_3003`: ユーザーが無効化されている

### エラーレスポンス形式

```json
{
  "error_code": "AUTH_1001",
  "message": "ユーザー名またはパスワードが正しくありません",
  "details": {
    "username": "john_doe"
  },
  "help_url": "https://docs.multi-ai-orchestrium.com/errors/AUTH_1001"
}
```

### Python でのエラーハンドリング

```python
from src.api.client import APIError

try:
    token = client.login("user", "wrong_password")
except APIError as e:
    if e.error_code == "AUTH_1001":
        print("認証に失敗しました。パスワードを確認してください。")
    elif e.error_code == "AUTH_1002":
        print("セッションが期限切れです。再度ログインしてください。")
    else:
        print(f"予期しないエラー: {e.message}")
```

### cURL でのエラー例

```bash
# 無効な認証情報
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"user","password":"wrong"}'

# レスポンス:
# {
#   "error_code": "AUTH_1001",
#   "message": "ユーザー名またはパスワードが正しくありません",
#   ...
# }
```

---

## テスト実行

### 全テストの実行

```bash
# テストスクリプトを使用
./run-tests.sh

# または直接pytest
pytest test_*.py -v
```

### カバレッジレポート付き

```bash
pytest test_*.py -v --cov=src --cov-report=html --cov-report=term

# HTMLレポート確認
open htmlcov/index.html
```

### 特定のテストのみ実行

```bash
# 認証テストのみ
pytest test_auth_api.py -v

# クライアントライブラリテストのみ
pytest test_api_client.py -v

# 特定のテストクラス
pytest test_user_roles.py::TestRoleBasedAccess -v
```

### テストの並列実行

```bash
# pytest-xdist をインストール
pip install pytest-xdist

# 4プロセスで並列実行
pytest test_*.py -n 4
```

---

## デバッグとトラブルシューティング

### デバッグモードの有効化

```python
# src/api/main.py に追加
import logging

logging.basicConfig(level=logging.DEBUG)
```

### ログの確認

```bash
# API サーバーのログ
tail -f logs/api/api.log

# テストログ
tail -f logs/tests/test.log
```

### よくある問題

#### 1. ImportError: No module named 'src'

**原因**: PYTHONPATHが設定されていない

**解決策**:
```bash
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

または `conftest.py` に追加：
```python
import sys
import os
sys.path.insert(0, os.path.abspath('.'))
```

#### 2. トークンの有効期限切れエラー

**原因**: JWTトークンが30分で期限切れ

**解決策**: 新しいトークンを取得
```python
token = client.login(username, password)
```

#### 3. 権限不足エラー

**原因**: 操作に必要な権限がない

**解決策**: 適切なロールのユーザーでログイン
```python
# ADMIN権限が必要な操作
admin_client = OrchestiumClient(BASE_URL)
admin_client.register("admin", "admin@example.com", "pass", UserRole.ADMIN)
admin_client.delete_user("some_user")
```

#### 4. データベースがリセットされない

**原因**: テスト間でデータが残っている

**解決策**: `conftest.py` でフィクスチャを確認
```python
@pytest.fixture(autouse=True)
def reset_users_db():
    users_db.clear()
    yield
    users_db.clear()
```

---

## ベストプラクティス

### セキュリティ

1. **環境変数でシークレット管理**
   ```bash
   # .env ファイル（Gitにコミットしない）
   JWT_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
   ```

2. **HTTPS の使用**
   - 本番環境では必ずHTTPSを使用
   - Let's Encrypt などで証明書を取得

3. **レート制限の実装**
   ```python
   # 将来の実装例
   from slowapi import Limiter
   
   limiter = Limiter(key_func=get_remote_address)
   app.state.limiter = limiter
   ```

4. **入力バリデーション**
   - Pydantic モデルで自動バリデーション
   - 追加の手動バリデーションも検討

### パフォーマンス

1. **データベース接続プール**
   ```python
   # 将来の実装（PostgreSQL使用時）
   from databases import Database
   database = Database("postgresql://...")
   ```

2. **キャッシング**
   ```python
   # Redis を使用したキャッシング例
   import redis
   cache = redis.Redis(host='localhost', port=6379)
   ```

3. **非同期処理**
   ```python
   # 既にFastAPIは非同期対応
   async def some_async_operation():
       result = await db.fetch_one(query)
       return result
   ```

### コード品質

1. **型ヒントの使用**
   ```python
   from typing import List, Optional
   
   def get_users(limit: int = 100) -> List[User]:
       ...
   ```

2. **ドキュメント文字列**
   ```python
   def register_user(username: str, email: str) -> Token:
       """
       新規ユーザーを登録
       
       Args:
           username: ユーザー名
           email: メールアドレス
       
       Returns:
           Token: アクセストークン
       
       Raises:
           UserAlreadyExistsError: ユーザーが既に存在
       """
       ...
   ```

3. **リンターとフォーマッター**
   ```bash
   # Black でフォーマット
   black src/
   
   # Flake8 でリント
   flake8 src/
   
   # Mypy で型チェック
   mypy src/
   ```

### テスト

1. **テストカバレッジ80%以上を維持**
   ```bash
   pytest --cov=src --cov-report=term-missing --cov-fail-under=80
   ```

2. **テストの独立性**
   - 各テストは独立して実行可能
   - データベースのリセットを忘れずに

3. **意味のあるテスト名**
   ```python
   def test_user_can_update_own_profile():
       """ユーザーは自分のプロフィールを更新できる"""
       ...
   ```

### CI/CD

1. **GitHub Actions 設定例**
   ```yaml
   # .github/workflows/test.yml
   name: Tests
   on: [push, pull_request]
   jobs:
     test:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v2
         - uses: actions/setup-python@v2
           with:
             python-version: '3.9'
         - run: pip install -r requirements.txt
         - run: pytest test_*.py -v --cov=src
   ```

---

## 参考リソース

### ドキュメント
- [AUTH_API.md](AUTH_API.md) - 認証API仕様
- [USER_MANAGEMENT.md](USER_MANAGEMENT.md) - ユーザー管理システム
- [SIMPLE_API_DESIGN.md](SIMPLE_API_DESIGN.md) - API設計思想

### 外部リンク
- [FastAPI公式ドキュメント](https://fastapi.tiangolo.com/)
- [Pydantic公式ドキュメント](https://pydantic-docs.helpmanual.io/)
- [JWT.io](https://jwt.io/) - JWT デバッガー

### サポート

問題が発生した場合：
1. このガイドを確認
2. API ドキュメント（/docs）を確認
3. テストコードを参考にする
4. GitHub Issues で報告

---

**最終更新**: 2025-11-27  
**バージョン**: 1.0.0  
**著者**: Multi-AI Orchestrium Team
