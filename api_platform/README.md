# Multi-AI Orchestrium - Authentication API

## 概要

Multi-AI Orchestrium の認証APIは、エンタープライズグレードのユーザー管理・認証システムを提供します。

### 主要機能

- ✅ **ユーザー登録・認証**: セキュアなパスワード検証とJWT認証
- ✅ **トークン管理**: アクセストークン・リフレッシュトークンのサポート
- ✅ **パスワード管理**: パスワード変更・リセット機能
- ✅ **RBAC**: ロールベースアクセス制御（Admin/Manager/User/Viewer）
- ✅ **セキュリティ機能**: レート制限・アカウントロック・アクティビティログ
- ✅ **パスワード強度検証**: 複雑性要件の強制

## アーキテクチャ

```
api_platform/
├── api/
│   ├── main.py              # FastAPIアプリケーション
│   ├── database.py          # データベース接続
│   ├── models.py            # SQLAlchemyモデル
│   ├── schemas.py           # Pydanticスキーマ
│   ├── security.py          # 認証・暗号化ロジック
│   ├── dependencies.py      # 依存性注入
│   ├── exceptions.py        # カスタム例外
│   └── routers/
│       └── auth.py          # 認証エンドポイント
└── logging/
    └── unified-logger.sh    # 統一ロガー
```

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数の設定（オプション）

```bash
export SECRET_KEY="your-secret-key-here"
export REFRESH_SECRET_KEY="your-refresh-secret-key"
export DATABASE_URL="sqlite:///./sql_app.db"  # または PostgreSQL URL
```

### 3. サーバーの起動

```bash
cd api_platform
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. APIドキュメントへのアクセス

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API エンドポイント

### 認証エンドポイント

| エンドポイント | メソッド | 説明 | 認証 |
|--------------|---------|------|------|
| `/api/v1/auth/register` | POST | ユーザー登録 | 不要 |
| `/api/v1/auth/token` | POST | ログイン（トークン取得） | 不要 |
| `/api/v1/auth/refresh` | POST | トークン更新 | 不要 |
| `/api/v1/auth/logout` | POST | ログアウト | 必要 |
| `/api/v1/auth/users/me` | GET | 現在のユーザー情報取得 | 必要 |
| `/api/v1/auth/users/me` | PUT | ユーザープロフィール更新 | 必要 |
| `/api/v1/auth/change-password` | POST | パスワード変更 | 必要 |
| `/api/v1/auth/password-reset-request` | POST | パスワードリセット要求 | 不要 |
| `/api/v1/auth/password-reset` | POST | パスワードリセット実行 | 不要 |
| `/api/v1/auth/activity-log` | GET | アクティビティログ取得 | 必要 |
| `/api/v1/auth/users` | GET | ユーザー一覧取得（管理者のみ） | Admin |
| `/api/v1/auth/users/{user_id}` | PUT | ユーザー更新（管理者のみ） | Admin |

### ヘルスチェック

| エンドポイント | メソッド | 説明 |
|--------------|---------|------|
| `/` | GET | ウェルカムメッセージ |
| `/health` | GET | ヘルスチェック |

## 使用例

### 1. ユーザー登録

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "StrongPassword123!",
    "role": "user"
  }'
```

### 2. ログイン

```bash
curl -X POST "http://localhost:8000/api/v1/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=StrongPassword123!"
```

レスポンス例:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. 認証が必要なエンドポイントへのアクセス

```bash
curl -X GET "http://localhost:8000/api/v1/auth/users/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4. トークンの更新

```bash
curl -X POST "http://localhost:8000/api/v1/auth/refresh" \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "YOUR_REFRESH_TOKEN"}'
```

### 5. パスワード変更

```bash
curl -X POST "http://localhost:8000/api/v1/auth/change-password" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "StrongPassword123!",
    "new_password": "NewStrongPassword456!"
  }'
```

## セキュリティ機能

### パスワード強度要件

パスワードは以下の要件を満たす必要があります：

- ✅ 最小8文字
- ✅ 大文字を1文字以上含む
- ✅ 小文字を1文字以上含む
- ✅ 数字を1文字以上含む
- ✅ 特殊文字を1文字以上含む（!@#$%^&*()_+-=[]{}|;:,.<>?）

### レート制限

- **ログイン試行制限**: 15分間に5回まで（IPアドレス単位）
- **アカウントロック**: 5回の失敗でアカウントを30分間ロック

### トークン有効期限

- **アクセストークン**: 30分
- **リフレッシュトークン**: 7日
- **パスワードリセットトークン**: 1時間

### ロール階層

```
ADMIN (レベル 4)
  ↓
MANAGER (レベル 3)
  ↓
USER (レベル 2)
  ↓
VIEWER (レベル 1)
```

上位ロールは下位ロールのすべての権限を持ちます。

## テスト

### 統合テストの実行

```bash
# すべての統合テストを実行
pytest tests/integration/test_auth_api_comprehensive.py -v

# 特定のテストクラスを実行
pytest tests/integration/test_auth_api_comprehensive.py::TestUserRegistration -v

# カバレッジ付きで実行
pytest tests/integration/test_auth_api_comprehensive.py --cov=api_platform/api --cov-report=html
```

### テストカバレッジ

包括的な統合テストスイートには以下が含まれます：

- ✅ ユーザー登録（成功・失敗ケース）
- ✅ ログイン・トークン管理
- ✅ トークン更新
- ✅ パスワード管理（変更・リセット）
- ✅ ユーザープロフィール管理
- ✅ ロールベースアクセス制御（RBAC）
- ✅ レート制限・アカウントロック
- ✅ アクティビティログ
- ✅ セキュリティ機能
- ✅ エッジケース・境界条件
- ✅ パフォーマンステスト

合計70以上のテストケース

## データベース

### SQLite（開発環境）

デフォルトでは SQLite を使用します：

```bash
DATABASE_URL=sqlite:///./sql_app.db
```

### PostgreSQL（本番環境）

本番環境では PostgreSQL を推奨します：

```bash
DATABASE_URL=postgresql://user:password@localhost/dbname
```

### マイグレーション

Alembicを使用してデータベースマイグレーションを管理できます：

```bash
# マイグレーションの初期化
alembic init alembic

# マイグレーションの作成
alembic revision --autogenerate -m "Initial migration"

# マイグレーションの適用
alembic upgrade head
```

## トラブルシューティング

### 問題: "ModuleNotFoundError: No module named 'api'"

**解決策**: `api_platform`ディレクトリから実行してください：

```bash
cd api_platform
uvicorn api.main:app --reload
```

### 問題: "Database is locked"

**解決策**: SQLiteの同時アクセス制限によるものです。PostgreSQLへの切り替えを検討してください。

### 問題: トークン検証エラー

**解決策**: 
1. トークンが期限切れでないか確認
2. `SECRET_KEY`環境変数が一貫しているか確認
3. トークンが正しく`Bearer`プレフィックス付きで送信されているか確認

## 本番環境へのデプロイ

### 環境変数の設定

```bash
export SECRET_KEY="production-secret-key-change-me"
export REFRESH_SECRET_KEY="production-refresh-secret-key"
export DATABASE_URL="postgresql://user:password@localhost/dbname"
```

### Gunicorn + Uvicornワーカーでの実行

```bash
pip install gunicorn
gunicorn api.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker デプロイ

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api_platform/ .
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t multi-ai-auth-api .
docker run -p 8000:8000 -e SECRET_KEY="your-secret" multi-ai-auth-api
```

### CORS設定

本番環境では、`api/main.py`のCORS設定を更新してください：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],  # 本番ドメインを指定
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## ライセンス

このプロジェクトは Multi-AI Orchestrium の一部です。

## 貢献

貢献を歓迎します！詳細は [CONTRIBUTING.md](../docs/CONTRIBUTING.md) を参照してください。

## サポート

問題が発生した場合は、GitHubのIssuesセクションで報告してください。

---

**実装者**: Cursor AI (integration-testing role)  
**最終更新**: 2025-12-01  
**バージョン**: 1.0.0
