# API統合ガイド - クイックスタート

Multi-AI Orchestrium 認証APIの統合を5分で開始できるガイドです。

## 🚀 クイックスタート

### 1. 開発環境のセットアップ（3分）

```bash
# リポジトリをクローン
git clone https://github.com/your-org/multi-ai-orchestrium.git
cd multi-ai-orchestrium

# 自動セットアップ実行
bash scripts/setup-dev-env.sh

# 仮想環境をアクティベート
source venv/bin/activate
```

### 2. API サーバーの起動（1分）

```bash
# 開発サーバーを起動
./start-api-dev.sh

# または
uvicorn src.api.main:app --reload
```

APIは `http://localhost:8000` で起動します。

### 3. Pythonクライアントで接続（1分）

```python
from src.api.client import OrchestiumClient, UserRole

# クライアント初期化
client = OrchestiumClient("http://localhost:8000")

# ユーザー登録
token = client.register(
    username="demo_user",
    email="demo@example.com",
    password="secure_password_123"
)

print(f"登録成功！トークン: {token.access_token[:20]}...")

# 現在のユーザー情報取得
user = client.get_current_user()
print(f"ログイン中: {user.username} ({user.role.value})")
```

## 📚 主要な使用例

### ユーザー管理

```python
# ユーザー一覧取得
users = client.list_users(limit=50)

# ロールでフィルタリング
admins = client.list_users(role=UserRole.ADMIN)

# 検索
results = client.list_users(search="john")

# ユーザー情報更新
client.update_user("username", email="newemail@example.com")
```

### 活動ログ

```python
# 自分の活動ログ
my_logs = client.get_my_activity_logs()

# 統計情報（MANAGER権限必要）
stats = client.get_activity_stats()
print(f"総活動数: {stats['total_activities']}")
```

### エラーハンドリング

```python
from src.api.client import APIError

try:
    user = client.get_user("nonexistent")
except APIError as e:
    print(f"エラー [{e.error_code}]: {e.message}")
```

## 🔑 cURL での使用例

### ユーザー登録

```bash
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepass123"
  }'
```

### ログイン

```bash
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "securepass123"
  }'
```

### 保護されたエンドポイントへのアクセス

```bash
# トークンを変数に保存
TOKEN="your_jwt_token_here"

# 現在のユーザー情報取得
curl -X GET "http://localhost:8000/users/me" \
  -H "Authorization: Bearer $TOKEN"
```

## 📖 ドキュメント

- **詳細な開発者ガイド**: [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)
- **認証API仕様**: [AUTH_API.md](AUTH_API.md)
- **ユーザー管理**: [USER_MANAGEMENT.md](USER_MANAGEMENT.md)
- **API ドキュメント（Swagger）**: http://localhost:8000/docs

## 🧪 テスト実行

```bash
# 全テスト実行
./run-tests.sh

# または
pytest test_*.py -v --cov=src
```

## 🆘 トラブルシューティング

### 問題: ImportError

```bash
# PYTHONPATHを設定
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### 問題: ポート8000が使用中

```bash
# 別のポートで起動
uvicorn src.api.main:app --port 8001 --reload
```

### 問題: 仮想環境が見つからない

```bash
# 再度セットアップ実行
bash scripts/setup-dev-env.sh
```

## 📞 サポート

- **ドキュメント**: [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) を参照
- **API仕様**: http://localhost:8000/docs でインタラクティブに確認
- **Issues**: GitHub Issues で報告

---

**所要時間**: 5分で統合開始可能  
**難易度**: ⭐️ 初級  
**言語**: Python 3.8+
