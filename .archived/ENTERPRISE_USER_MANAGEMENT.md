# Enterprise User Management System - Integration Guide

## 概要

Multi-AI Orchestriumのユーザー管理システムに、エンタープライズグレードの機能を統合しました。

## 🎯 追加機能

### 1. データベース永続化層 (`src/api/database.py`)

**機能:**
- SQLAlchemy ORM統合
- PostgreSQL/SQLite対応
- データベースモデル定義
  - `UserModel`: ユーザー情報
  - `ActivityLogModel`: 監査ログ
  - `RefreshTokenModel`: リフレッシュトークン
  - `TokenBlacklistModel`: トークンブラックリスト
- マイグレーションユーティリティ
- ヘルスチェック機能

**使用方法:**
```python
from src.api.database import init_db, get_db

# データベース初期化
init_db()

# FastAPIでの使用
@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(UserModel).all()
    return users
```

**環境変数:**
```bash
# PostgreSQL使用時
export DATABASE_URL="postgresql://user:password@localhost/orchestrium"

# SQLite使用時（デフォルト）
export DATABASE_URL="sqlite:///./orchestrium.db"
```

---

### 2. エンタープライズミドルウェア (`src/api/middleware.py`)

**機能:**
- **レート制限** (DoS保護)
  - 認証エンドポイント: 5リクエスト/分
  - 一般エンドポイント: 100リクエスト/分
  - 保護エンドポイント: 60リクエスト/分
  - 機密操作: 10リクエスト/分
- **リクエストID追跡** - 全リクエストに一意ID付与
- **リクエストログ** - 構造化ログ出力
- **セキュリティヘッダー**
  - X-Content-Type-Options: nosniff
  - X-Frame-Options: DENY
  - Strict-Transport-Security (HSTS)
  - Content-Security-Policy
- **CORS設定** - クロスオリジン対応

**使用方法:**
```python
from src.api.middleware import configure_middleware

app = FastAPI()
configure_middleware(app)  # 全ミドルウェアを自動設定
```

**レート制限の適用:**
```python
from src.api.middleware import limiter, rate_limit_auth

@app.post("/login")
@limiter.limit("5/minute")  # 5リクエスト/分に制限
async def login(user: UserLogin):
    ...
```

---

### 3. トークン管理システム (`src/api/token_manager.py`)

**機能:**
- **リフレッシュトークン** - 7日間有効
- **トークン無効化** - ログアウト/セキュリティインシデント対応
- **トークンブラックリスト** - アクセストークン無効化
- **自動クリーンアップ** - 期限切れトークン削除

**使用方法:**

**リフレッシュトークン発行:**
```python
from src.api.token_manager import create_refresh_token

@app.post("/login")
async def login(user: UserLogin, db: Session = Depends(get_db)):
    # 認証処理...
    
    # リフレッシュトークン発行
    refresh_token = create_refresh_token(user.username, db)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }
```

**トークンリフレッシュエンドポイント:**
```python
from src.api.token_manager import validate_refresh_token
from src.api.auth import create_access_token

@app.post("/token/refresh")
async def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    username = validate_refresh_token(refresh_token, db)
    
    if not username:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    # 新しいアクセストークン発行
    new_access_token = create_access_token(data={"sub": username})
    
    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }
```

**全トークン無効化（ログアウト）:**
```python
from src.api.token_manager import revoke_all_user_tokens

@app.post("/logout-all")
async def logout_all_devices(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count = revoke_all_user_tokens(current_user.username, db)
    return {"message": f"Logged out from {count} devices"}
```

---

### 4. メトリクスと監視 (`src/api/metrics.py`)

**機能:**
- **ヘルスチェック**
  - `/metrics/health` - 基本ヘルスチェック
  - `/metrics/health/live` - Kubernetesライブネスプローブ
  - `/metrics/health/ready` - Kubernetesレディネスプローブ
  - `/metrics/health/detailed` - 詳細ヘルスチェック
- **Prometheusメトリクス** - `/metrics/prometheus`
  - `orchestrium_users_total` - 総ユーザー数
  - `orchestrium_users_active` - アクティブユーザー数
  - `orchestrium_tokens_active` - アクティブトークン数
  - `orchestrium_activities_24h` - 24時間のアクティビティ数
  - `orchestrium_uptime_seconds` - アップタイム
  - `orchestrium_cpu_percent` - CPU使用率
  - `orchestrium_memory_percent` - メモリ使用率
- **アプリケーションメトリクス** - `/metrics/app`
- **システムメトリクス** - `/metrics/system`
- **データベースメトリクス** - `/metrics/database`
- **アクティビティサマリー** - `/metrics/activity/summary`

**使用方法:**
```python
from src.api.metrics import router as metrics_router

app = FastAPI()
app.include_router(metrics_router)
```

**Prometheus設定例 (`prometheus.yml`):**
```yaml
scrape_configs:
  - job_name: 'orchestrium'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics/prometheus'
    scrape_interval: 15s
```

**Kubernetes Deployment例:**
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: orchestrium
spec:
  containers:
  - name: api
    image: orchestrium:latest
    livenessProbe:
      httpGet:
        path: /metrics/health/live
        port: 8000
      initialDelaySeconds: 30
      periodSeconds: 10
    readinessProbe:
      httpGet:
        path: /metrics/health/ready
        port: 8000
      initialDelaySeconds: 10
      periodSeconds: 5
```

---

## 📦 依存関係のインストール

```bash
pip install -r requirements.txt
```

**新規追加パッケージ:**
- `sqlalchemy>=2.0.0` - ORM
- `psycopg2-binary>=2.9.0` - PostgreSQLドライバ
- `slowapi>=0.1.9` - レート制限
- `alembic>=1.12.0` - データベースマイグレーション

---

## 🔧 セットアップ手順

### 1. データベース初期化

```python
from src.api.database import init_db

# アプリケーション起動時に実行
init_db()
```

### 2. main.pyの統合

既存の`src/api/main.py`に以下を追加:

```python
from src.api.middleware import configure_middleware
from src.api.metrics import router as metrics_router
from src.api.database import init_db

app = FastAPI()

# ミドルウェア設定
configure_middleware(app)

# メトリクスルーター追加
app.include_router(metrics_router)

# 起動時イベント
@app.on_event("startup")
async def startup_event():
    init_db()
    logger.info("Database initialized")

# 既存のルーター...
```

### 3. 環境変数設定

`.env`ファイルを作成:

```bash
# JWT Secret
JWT_SECRET_KEY="your-production-secret-key-change-this"

# Database
DATABASE_URL="postgresql://user:password@localhost/orchestrium"

# または SQLite（開発環境）
DATABASE_URL="sqlite:///./orchestrium.db"

# API Key
ORCHESTRIUM_API_KEY="your-api-key"
```

---

## 🧪 テスト

### データベース永続化のテスト

```python
from src.api.database import SessionLocal, UserModel

db = SessionLocal()

# ユーザー作成
user = UserModel(
    username="testuser",
    email="test@example.com",
    hashed_password="hash",
    role="user"
)
db.add(user)
db.commit()

# ユーザー取得
user = db.query(UserModel).filter(UserModel.username == "testuser").first()
print(user)
```

### レート制限のテスト

```bash
# 6回連続リクエスト（5回まで成功、6回目は429エラー）
for i in {1..6}; do
  curl -X POST http://localhost:8000/login \
    -H "Content-Type: application/json" \
    -d '{"username":"test","password":"test"}'
  echo ""
done
```

### メトリクスのテスト

```bash
# ヘルスチェック
curl http://localhost:8000/metrics/health

# Prometheusメトリクス
curl http://localhost:8000/metrics/prometheus

# アプリケーションメトリクス
curl http://localhost:8000/metrics/app
```

---

## 🔐 セキュリティ考慮事項

### 1. JWT Secret Key
- 本番環境では必ず強力なランダムキーを使用
- 環境変数で管理、コードにハードコードしない

```bash
# 強力なキー生成
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

### 2. データベース接続
- PostgreSQL使用時はSSL接続を推奨
- 最小権限の原則（アプリケーション用DBユーザーは必要最小限の権限のみ）

```bash
DATABASE_URL="postgresql://user:password@localhost/orchestrium?sslmode=require"
```

### 3. レート制限
- 環境に応じて調整
- 認証エンドポイントは特に厳しく設定

### 4. CORS設定
- 本番環境では`allow_origins=["*"]`を避け、特定のドメインのみ許可

```python
configure_cors(app, origins=["https://yourdomain.com"])
```

---

## 📊 監視とアラート

### Prometheusアラートルール例

```yaml
groups:
  - name: orchestrium
    rules:
      - alert: HighMemoryUsage
        expr: orchestrium_memory_percent > 90
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage detected"
      
      - alert: DatabaseDown
        expr: up{job="orchestrium"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Orchestrium database is down"
```

---

## 🔄 データマイグレーション

既存のメモリベースデータをデータベースに移行:

```python
from src.api.database import migrate_from_memory
from src.api.auth import users_db, activity_log_db

# メモリからデータベースへ移行
migrate_from_memory(users_db, activity_log_db)
```

---

## 🚀 本番環境デプロイ

### Docker Compose例

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: orchestrium
      POSTGRES_USER: orchestrium
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  api:
    build: .
    environment:
      DATABASE_URL: postgresql://orchestrium:${DB_PASSWORD}@postgres/orchestrium
      JWT_SECRET_KEY: ${JWT_SECRET}
    ports:
      - "8000:8000"
    depends_on:
      - postgres
  
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"

volumes:
  postgres_data:
```

---

## 📚 追加リソース

- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **SlowAPI**: https://slowapi.readthedocs.io/
- **Prometheus**: https://prometheus.io/docs/
- **FastAPI Middleware**: https://fastapi.tiangolo.com/tutorial/middleware/

---

## 🆘 トラブルシューティング

### データベース接続エラー
```bash
# PostgreSQL接続確認
psql -U orchestrium -h localhost -d orchestrium

# SQLite DB確認
sqlite3 orchestrium.db ".tables"
```

### レート制限が機能しない
- Redis接続を確認
- slowapiが正しくインストールされているか確認

### メトリクスエンドポイントが404
- メトリクスルーターが正しく登録されているか確認
- `app.include_router(metrics_router)`が実行されているか確認

---

**Version**: 1.0.0  
**Last Updated**: 2025-11-29  
**Status**: ✅ Ready for Integration
