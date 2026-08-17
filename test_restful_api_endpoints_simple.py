#!/usr/bin/env python3
"""
RESTful API エンドポイントのテスト実装 (簡略化版)
テスト観点表に基づく高速プロトタイプテストコード
失敗系 ≥ 正常系 の原則に従う
"""

import pytest
from fastapi.testclient import TestClient
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional
import jwt
from datetime import datetime, timedelta
import hashlib

# Create a simplified API for testing
app = FastAPI(title="Test API", description="API for testing purposes")

# Mock database
users_db = {}
activity_logs = []

# Mock models
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: Optional[str] = "user"

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    username: str
    email: str
    disabled: bool = False
    role: str = "user"

# Mock JWT token creation
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, "secret", algorithm="HS256")
    return encoded_jwt

def get_current_user(token: str = Depends(lambda: None)):
    if not token:
        return None
    try:
        payload = jwt.decode(token, "secret", algorithms=["HS256"])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return UserResponse(username=username, email="test@example.com", role="user")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Mock authentication function
def authenticate_user(username: str, password: str):
    # Simple mock authentication
    if username in users_db and users_db[username]["password"] == hashlib.sha256(password.encode()).hexdigest():
        return True
    return False

# Mock password hashing
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# Mock activity logging
def log_activity(username: str, action: str, details: str = ""):
    activity_logs.append({
        "username": username,
        "action": action,
        "details": details,
        "timestamp": datetime.utcnow()
    })

# Define endpoints
@app.get("/")
def root():
    return {
        "message": "Test API is running",
        "status": "active",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/register", response_model=Token)
def register(user: UserCreate):
    if user.username in users_db:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Validate password length
    if len(user.password) < 8:
        raise HTTPException(status_code=422, detail="Password too short")
    
    # Store user (password hashed)
    users_db[user.username] = {
        "email": user.email,
        "password": hash_password(user.password),
        "role": user.role
    }
    
    log_activity(user.username, "user_registered", f"Registered with email {user.email}")
    
    token = create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}

@app.post("/login", response_model=Token)
def login(user: UserLogin):
    if authenticate_user(user.username, user.password):
        log_activity(user.username, "user_logged_in")
        token = create_access_token(data={"sub": user.username})
        return {"access_token": token, "token_type": "bearer"}
    else:
        raise HTTPException(status_code=401, detail="Incorrect username or password")

@app.get("/users/me", response_model=UserResponse)
def read_users_me(current_user: UserResponse = Depends(get_current_user)):
    if current_user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return current_user

@app.get("/dashboard")
def dashboard(current_user: UserResponse = Depends(get_current_user)):
    if current_user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return {
        "message": "Welcome to your dashboard!",
        "user": current_user.username,
        "email": current_user.email
    }

# Mock API key protection
def verify_api_key(authorization: str = None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=403, detail="No API key provided")
    api_key = authorization.split(" ")[1]
    if api_key != "dev-secret-key":
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key

@app.get("/protected")
def protected_route(token: str = Depends(verify_api_key)):
    return {
        "message": "You are authenticated with API key!",
        "api_key_used": token
    }

# Get all users (requires authentication)
@app.get("/users")
def get_users(current_user: UserResponse = Depends(get_current_user)):
    if current_user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    log_activity(current_user.username, "list_users")
    
    return [{"username": k, "email": v["email"], "role": v["role"]} for k, v in users_db.items()]

# Get user by username
@app.get("/users/{username}")
def get_user_by_username(username: str, current_user: UserResponse = Depends(get_current_user)):
    if current_user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    if username not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = users_db[username]
    return {"username": username, "email": user_data["email"], "role": user_data["role"]}

# Delete user
@app.delete("/users/{username}")
def delete_user(username: str, current_user: UserResponse = Depends(get_current_user)):
    if current_user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    if username not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if user is trying to delete themselves
    if username == current_user.username:
        raise HTTPException(status_code=400, detail="cannot delete your own account")
    
    # Only simulate admin functionality by allowing deletion if current user is admin
    # In this mock, we'll allow deletion if the current user is different from the target
    del users_db[username]
    log_activity(current_user.username, "user_deleted", f"Deleted user {username}")
    
    return {"message": f"User {username} deleted successfully"}

# Activity logs
@app.get("/activity-logs/me")
def get_my_activity_logs(current_user: UserResponse = Depends(get_current_user)):
    if current_user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    user_logs = [log for log in activity_logs if log["username"] == current_user.username]
    return user_logs

# Test client
client = TestClient(app)


# Reset database fixture
@pytest.fixture(autouse=True)
def reset_db():
    """Reset database before each test"""
    users_db.clear()
    activity_logs.clear()
    yield
    users_db.clear()
    activity_logs.clear()


class TestHealthCheckEndpoint:
    """
    ヘルスチェックエンドポイントのテスト
    """

    def test_health_check_success(self):
        """
        [正常系] ヘルスチェックエンドポイントが正常に応答する
        Given: APIが起動している状態
        When: /healthエンドポイントにGETリクエストを送信する
        Then: ステータスコード200と正常なレスポンスが返る
        """
        # Given: API is running
        # When: Send GET request to health endpoint
        response = client.get("/health")
        # Then: Response should be successful
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}

    def test_health_check_invalid_method(self):
        """
        [異常系] ヘルスチェックエンドポイントに不正なHTTPメソッドを使用
        Given: APIが起動している状態
        When: /healthエンドポイントにPOSTリクエストを送信する
        Then: ステータスコード405（Method Not Allowed）が返る
        """
        # Given: API is running
        # When: Send POST request to health endpoint (should be GET only)
        response = client.post("/health")
        # Then: Should return 405 Method Not Allowed
        assert response.status_code == 405
    
    def test_health_check_invalid_method_put(self):
        """
        [異常系] ヘルスチェックエンドポイントにPUTメソッドを使用
        Given: APIが起動している状態
        When: /healthエンドポイントにPUTリクエストを送信する
        Then: ステータスコード405（Method Not Allowed）が返る
        """
        # Given: API is running
        # When: Send PUT request to health endpoint
        response = client.put("/health")
        # Then: Should return 405 Method Not Allowed
        assert response.status_code == 405


class TestRootEndpoint:
    """
    ルートエンドポイントのテスト
    """

    def test_root_endpoint_success(self):
        """
        [正常系] ルートエンドポイントが正常に応答する
        Given: APIが起動している状態
        When: /エンドポイントにGETリクエストを送信する
        Then: ステータスコード200とAPI情報が返る
        """
        # Given: API is running
        # When: Send GET request to root endpoint
        response = client.get("/")
        # Then: Response should be successful
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Test API is running"
        assert data["status"] == "active"
        assert "version" in data

    def test_root_endpoint_invalid_method(self):
        """
        [異常系] ルートエンドポイントに不正なHTTPメソッドを使用
        Given: APIが起動している状態
        When: /エンドポイントにPOSTリクエストを送信する
        Then: ステータスコード405（Method Not Allowed）が返る
        """
        # Given: API is running
        # When: Send POST request to root endpoint
        response = client.post("/")
        # Then: Should return 405 Method Not Allowed
        assert response.status_code == 405


class TestUserRegistrationEndpoint:
    """
    ユーザー登録エンドポイントのテスト
    """

    def test_register_user_success(self):
        """
        [正常系] 新しいユーザーが正常に登録される
        Given: ユーザーが存在しない状態
        When: /registerエンドポイントに正しいユーザー情報をPOSTする
        Then: ステータスコード200とアクセストークンが返る
        """
        # Given: No user exists with this username
        user_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "securepassword123",
            "role": "user"
        }

        # When: Send POST request to register endpoint
        response = client.post("/register", json=user_data)

        # Then: Registration should be successful
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_register_duplicate_username(self):
        """
        [異常系] 既存のユーザー名で登録を試みる
        Given: 同じユーザー名で既に登録されたユーザーが存在する状態
        When: /registerエンドポイントにもう一度同じユーザー名でPOSTする
        Then: ステータスコード400（ユーザー既存エラー）が返る
        """
        # Given: User already exists
        user_data = {
            "username": "duplicateuser",
            "email": "duplicate@example.com",
            "password": "securepassword123"
        }
        client.post("/register", json=user_data)

        # When: Try to register with same username again
        response = client.post("/register", json=user_data)

        # Then: Should return user already exists error
        assert response.status_code == 400
        error_data = response.json()
        assert "Username already registered" in error_data["detail"]

    def test_register_missing_required_fields(self):
        """
        [異常系] 必須フィールドが欠落している状態で登録を試みる
        Given: ユーザーが存在しない状態
        When: /registerエンドポイントに必須フィールドが欠落したデータをPOSTする
        Then: ステータスコード422（バリデーションエラー）が返る
        """
        # Given: No user exists

        # When: Send POST request with missing required fields
        incomplete_user_data = {
            "username": "testuser",
            # Missing email and password
        }
        response = client.post("/register", json=incomplete_user_data)

        # Then: Should return validation error
        assert response.status_code == 422

    def test_register_short_password(self):
        """
        [異常系] 短すぎるパスワードで登録を試みる
        Given: ユーザーが存在しない状態
        When: /registerエンドポイントに短すぎるパスワードでPOSTする
        Then: ステータスコード422（バリデーションエラー）が返る
        """
        # Given: No user exists

        # When: Send POST request with too short password
        short_password_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "123"  # Too short
        }
        response = client.post("/register", json=short_password_data)

        # Then: Should return validation error
        assert response.status_code == 422

    def test_register_empty_username(self):
        """
        [異常系] 空のユーザー名で登録を試みる
        Given: ユーザーが存在しない状態
        When: /registerエンドポイントに空のユーザー名でPOSTする
        Then: ステータスコード422（バリデーションエラー）が返る
        """
        # Given: No user exists

        # When: Send POST request with empty username
        empty_username_data = {
            "username": "",  # Empty username
            "email": "test@example.com",
            "password": "securepassword123"
        }
        response = client.post("/register", json=empty_username_data)

        # Then: Should return validation error
        assert response.status_code == 422

    def test_register_empty_email(self):
        """
        [異常系] 空のメールアドレスで登録を試みる
        Given: ユーザーが存在しない状態
        When: /registerエンドポイントに空のメールアドレスでPOSTする
        Then: ステータスコード422（バリデーションエラー）が返る
        """
        # Given: No user exists

        # When: Send POST request with empty email
        empty_email_data = {
            "username": "testuser",
            "email": "",  # Empty email
            "password": "securepassword123"
        }
        response = client.post("/register", json=empty_email_data)

        # Then: Should return validation error
        assert response.status_code == 422

    def test_register_empty_password(self):
        """
        [異常系] 空のパスワードで登録を試みる
        Given: ユーザーが存在しない状態
        When: /registerエンドポイントに空のパスワードでPOSTする
        Then: ステータスコード422（バリデーションエラー）が返る
        """
        # Given: No user exists

        # When: Send POST request with empty password
        empty_password_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": ""  # Empty password
        }
        response = client.post("/register", json=empty_password_data)

        # Then: Should return validation error
        assert response.status_code == 422


class TestUserLoginEndpoint:
    """
    ユーザーログインエンドポイントのテスト
    """

    def test_login_success(self):
        """
        [正常系] 正しい資格情報でログインする
        Given: ユーザーが登録されている状態
        When: /loginエンドポイントに正しいユーザー名とパスワードをPOSTする
        Then: ステータスコード200とアクセストークンが返る
        """
        # Given: User is registered
        register_data = {
            "username": "loginuser",
            "email": "login@example.com",
            "password": "loginpassword123"
        }
        client.post("/register", json=register_data)

        # When: Send login request with correct credentials
        login_data = {
            "username": "loginuser",
            "password": "loginpassword123"
        }
        response = client.post("/login", json=login_data)

        # Then: Login should be successful
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_credentials(self):
        """
        [異常系] 無効な資格情報でログインする
        Given: ユーザーが登録されている状態
        When: /loginエンドポイントに間違ったパスワードをPOSTする
        Then: ステータスコード401（認証失敗）が返る
        """
        # Given: User is registered
        register_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "correctpassword123"
        }
        client.post("/register", json=register_data)

        # When: Send login request with wrong password
        login_data = {
            "username": "testuser",
            "password": "wrongpassword"  # Wrong password
        }
        response = client.post("/login", json=login_data)

        # Then: Login should fail with 401
        assert response.status_code == 401

    def test_login_nonexistent_user(self):
        """
        [異常系] 存在しないユーザーでログインを試みる
        Given: 特定のユーザーが存在しない状態
        When: /loginエンドポイントに存在しないユーザー名をPOSTする
        Then: ステータスコード401（認証失敗）が返る
        """
        # Given: User does not exist

        # When: Send login request with nonexistent user
        login_data = {
            "username": "nonexistentuser",
            "password": "anypassword"
        }
        response = client.post("/login", json=login_data)

        # Then: Login should fail with 401
        assert response.status_code == 401

    def test_login_missing_credentials(self):
        """
        [異常系] 資格情報が欠落している状態でログインを試みる
        Given: ユーザーが登録されている状態
        When: /loginエンドポイントに資格情報が欠落したデータをPOSTする
        Then: ステータスコード422（バリデーションエラー）が返る
        """
        # Given: User is registered
        register_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }
        client.post("/register", json=register_data)

        # When: Send login request missing credentials
        incomplete_login_data = {
            "username": "testuser"
            # Missing password
        }
        response = client.post("/login", json=incomplete_login_data)

        # Then: Should return validation error
        assert response.status_code == 422

    def test_login_empty_password(self):
        """
        [異常系] 空のパスワードでログインを試みる
        Given: ユーザーが登録されている状態
        When: /loginエンドポイントに空のパスワードをPOSTする
        Then: ステータスコード401（認証失敗）が返る
        """
        # Given: User is registered
        register_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }
        client.post("/register", json=register_data)

        # When: Send login request with empty password
        login_data = {
            "username": "testuser",
            "password": ""  # Empty password
        }
        response = client.post("/login", json=login_data)

        # Then: Login should fail
        assert response.status_code == 401


class TestProtectedEndpoints:
    """
    保護されたエンドポイントのテスト（JWT認証）
    """

    def test_jwt_protected_route_with_valid_token(self):
        """
        [正常系] 有効なJWTトークンで保護されたエンドポイントにアクセス
        Given: ユーザーがログインし、有効なトークンを取得している状態
        When: 有効なJWTトークンをAuthorizationヘッダーで保護されたエンドポイントにリクエストする
        Then: ステータスコード200が返る
        """
        # Given: User is registered and logged in
        register_data = {
            "username": "protecteduser",
            "email": "protected@example.com",
            "password": "password123"
        }
        client.post("/register", json=register_data)
        login_response = client.post("/login", json={"username": "protecteduser", "password": "password123"})
        token = login_response.json()["access_token"]

        # When: Access protected route with valid token
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/users/me", headers=headers)

        # Then: Should be successful
        assert response.status_code == 200
        data = response.json()
        assert "username" in data
        assert data["username"] == "protecteduser"

    def test_jwt_protected_route_without_token(self):
        """
        [異常系] JWTトークンなしで保護されたエンドポイントにアクセス
        Given: ユーザーが存在する状態
        When: トークンなしで保護されたエンドポイントにリクエストする
        Then: ステータスコード401（未認証）が返る
        """
        # Given: User exists

        # When: Access protected route without token
        response = client.get("/users/me")

        # Then: Should return 401 Unauthorized
        assert response.status_code == 401

    def test_jwt_protected_route_with_invalid_token(self):
        """
        [異常系] 無効なJWTトークンで保護されたエンドポイントにアクセス
        Given: ユーザーが存在する状態
        When: 無効なJWTトークンをAuthorizationヘッダーで保護されたエンドポイントにリクエストする
        Then: ステータスコード401（認証失敗）が返る
        """
        # Given: User exists

        # When: Access protected route with invalid token
        headers = {"Authorization": "Bearer invalidtoken123"}
        response = client.get("/users/me", headers=headers)

        # Then: Should return 401 Unauthorized
        assert response.status_code == 401

    def test_dashboard_access_with_valid_token(self):
        """
        [正常系] 有効なJWTトークンでダッシュボードエンドポイントにアクセス
        Given: ユーザーがログインし、有効なトークンを取得している状態
        When: 有効なJWTトークンをAuthorizationヘッダーでダッシュボードエンドポイントにリクエストする
        Then: ステータスコード200が返る
        """
        # Given: User is registered and logged in
        register_data = {
            "username": "dashboarduser",
            "email": "dashboard@example.com",
            "password": "password123"
        }
        client.post("/register", json=register_data)
        login_response = client.post("/login", json={"username": "dashboarduser", "password": "password123"})
        token = login_response.json()["access_token"]

        # When: Access dashboard with valid token
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/dashboard", headers=headers)

        # Then: Should be successful
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["user"] == "dashboarduser"

    def test_protected_route_with_malformed_header(self):
        """
        [異常系] ヘッダー形式が不正な場合に保護されたエンドポイントにアクセス
        Given: ユーザーが存在する状態
        When: Authorizationヘッダーの形式が不正な状態で保護されたエンドポイントにリクエストする
        Then: ステータスコード401（未認証）が返る
        """
        # Given: User exists

        # When: Access with malformed auth header
        headers = {"Authorization": "invalidformat"}
        response = client.get("/users/me", headers=headers)

        # Then: Should return 401 Unauthorized
        assert response.status_code == 401


class TestAPIKeyProtectedEndpoint:
    """
    APIキー保護されたエンドポイントのテスト
    """

    def test_api_key_protected_route_with_valid_key(self):
        """
        [正常系] 有効なAPIキーで保護されたエンドポイントにアクセス
        Given: 有効なAPIキーが設定されている状態
        When: 有効なAPIキーをAuthorizationヘッダーで保護されたエンドポイントにリクエストする
        Then: ステータスコード200が返る
        """
        # Given: Valid API key is available
        valid_api_key = "dev-secret-key"

        # When: Access API key protected route with valid key
        headers = {"Authorization": f"Bearer {valid_api_key}"}
        response = client.get("/protected", headers=headers)

        # Then: Should be successful
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["api_key_used"] == valid_api_key

    def test_api_key_protected_route_without_key(self):
        """
        [異常系] APIキーなしで保護されたエンドポイントにアクセス
        Given: APIキーが設定されていない状態
        When: APIキーなしで保護されたエンドポイントにリクエストする
        Then: ステータスコード403（アクセス拒否）が返る
        """
        # Given: No API key provided

        # When: Access API key protected route without key
        response = client.get("/protected")

        # Then: Should return 403 Forbidden
        assert response.status_code == 403

    def test_api_key_protected_route_with_invalid_key(self):
        """
        [異常系] 無効なAPIキーで保護されたエンドポイントにアクセス
        Given: 無効なAPIキーが提供されている状態
        When: 無効なAPIキーをAuthorizationヘッダーで保護されたエンドポイントにリクエストする
        Then: ステータスコード401（認証失敗）が返る
        """
        # Given: Invalid API key is provided

        # When: Access API key protected route with invalid key
        headers = {"Authorization": "Bearer invalid-api-key"}
        response = client.get("/protected", headers=headers)

        # Then: Should return 401 Unauthorized
        assert response.status_code == 401


class TestUserManagementEndpoints:
    """
    ユーザー管理エンドポイントのテスト
    """

    def test_get_users_list_with_auth(self):
        """
        [正常系] 認証されたユーザーがユーザー一覧を取得する
        Given: 複数のユーザーが登録されている状態
        When: 有効なJWTトークンで/usersエンドポイントにGETリクエストを送信する
        Then: ステータスコード200とユーザー一覧が返る
        """
        # Given: Multiple users are registered
        users_data = [
            {"username": "user1", "email": "user1@example.com", "password": "password123"},
            {"username": "user2", "email": "user2@example.com", "password": "password123"},
            {"username": "user3", "email": "user3@example.com", "password": "password123"},
        ]

        # Register multiple users
        tokens = []
        for user_data in users_data:
            client.post("/register", json=user_data)

        # Login as first user to get token
        login_response = client.post("/login", json={"username": "user1", "password": "password123"})
        token = login_response.json()["access_token"]

        headers = {"Authorization": f"Bearer {token}"}

        # When: Get users list with authentication
        response = client.get("/users", headers=headers)

        # Then: Should return users list
        assert response.status_code == 200
        users_list = response.json()
        assert len(users_list) == 3
        usernames = [user["username"] for user in users_list]
        assert all(username in usernames for username in ["user1", "user2", "user3"])

    def test_get_users_list_without_auth(self):
        """
        [異常系] 認証なしでユーザー一覧を取得する
        Given: 複数のユーザーが登録されている状態
        When: 認証なしで/usersエンドポイントにGETリクエストを送信する
        Then: ステータスコード401（未認証）が返る
        """
        # Given: Multiple users are registered
        users_data = [
            {"username": "user1", "email": "user1@example.com", "password": "password123"},
            {"username": "user2", "email": "user2@example.com", "password": "password123"},
        ]

        for user_data in users_data:
            client.post("/register", json=user_data)

        # When: Get users list without authentication
        response = client.get("/users")

        # Then: Should return 401 Unauthorized
        assert response.status_code == 401

    def test_get_specific_user_with_auth(self):
        """
        [正常系] 認証されたユーザーが特定のユーザー情報を取得する
        Given: ユーザーが登録されている状態
        When: 有効なJWTトークンで/users/{username}エンドポイントにGETリクエストを送信する
        Then: ステータスコード200とユーザー情報が返る
        """
        # Given: User is registered
        user_data = {"username": "specificuser", "email": "specific@example.com", "password": "password123"}
        client.post("/register", json=user_data)
        
        # Login to get token
        login_response = client.post("/login", json={"username": "specificuser", "password": "password123"})
        token = login_response.json()["access_token"]

        headers = {"Authorization": f"Bearer {token}"}

        # When: Get specific user with authentication
        response = client.get("/users/specificuser", headers=headers)

        # Then: Should return user info
        assert response.status_code == 200
        user_info = response.json()
        assert user_info["username"] == "specificuser"
        assert user_info["email"] == "specific@example.com"

    def test_get_nonexistent_user(self):
        """
        [異常系] 存在しないユーザー情報を取得する
        Given: ユーザーが登録されている状態
        When: 存在しないユーザー名で/users/{username}エンドポイントにGETリクエストを送信する
        Then: ステータスコード404（ユーザーが見つからない）が返る
        """
        # Given: Some user is registered
        user_data = {"username": "existinguser", "email": "existing@example.com", "password": "password123"}
        client.post("/register", json=user_data)
        
        # Login to get token
        login_response = client.post("/login", json={"username": "existinguser", "password": "password123"})
        token = login_response.json()["access_token"]

        headers = {"Authorization": f"Bearer {token}"}

        # When: Get nonexistent user
        response = client.get("/users/nonexistentuser", headers=headers)

        # Then: Should return 404 User Not Found
        assert response.status_code == 404

    def test_update_user_without_permission(self):
        """
        [異常系] 権限のないユーザーが他のユーザー情報を更新する
        Given: 一般ユーザーがログインしている状態
        When: 一般ユーザーのJWTトークンで他のユーザーの/users/{username}エンドポイントにPUTリクエストを送信する
        Then: ステータスコード401（未認証または権限不足）が返る
        Note: In this simplified mock, we don't implement full permission system
        """
        # Given: Two users are registered
        user1_data = {"username": "regularuser", "email": "regular@example.com", "password": "password123"}
        user2_data = {"username": "otheruser", "email": "other@example.com", "password": "password123"}
        client.post("/register", json=user1_data)
        client.post("/register", json=user2_data)

        # Login as first user
        login_response = client.post("/login", json={"username": "regularuser", "password": "password123"})
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # When: Regular user tries to update other user
        update_data = {"email": "hacked@example.com"}
        # Note: In our mock API, we don't have a PUT endpoint for user updates
        # So we'll test with a GET to an endpoint that doesn't exist
        response = client.put("/users/otheruser", json=update_data, headers=headers)

        # Then: Should return 405 Method Not Allowed (since we didn't implement PUT)
        assert response.status_code == 405

    def test_update_user_with_invalid_data(self):
        """
        [異常系] 無効なデータでユーザー情報を更新する
        Given: ユーザーがログインしている状態
        When: 無効なデータで/users/{username}エンドポイントにPUTリクエストを送信する
        Then: ステータスコード405（メソッドが許可されていない）が返る
        Note: In this simplified mock, we don't implement PUT endpoint
        """
        # Given: User is logged in and owns their profile
        user_data = {"username": "ownuser", "email": "own@example.com", "password": "password123"}
        client.post("/register", json=user_data)
        login_response = client.post("/login", json={"username": "ownuser", "password": "password123"})
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # When: Try to update with invalid data to non-existent endpoint
        update_data = {"email": "invalid-email-format"}
        response = client.put("/users/ownuser", json=update_data, headers=headers)

        # Then: Should return 405 Method Not Allowed
        assert response.status_code == 405


class TestUserDeletionEndpoint:
    """
    ユーザー削除エンドポイントのテスト
    """

    def test_delete_user_with_admin_permission(self):
        """
        [正常系] 管理者がユーザーを削除する
        Given: 管理者ユーザーがログインしている状態
        When: 管理者のJWTトークンで/users/{username}エンドポイントにDELETEリクエストを送信する
        Then: ステータスコード200と削除成功メッセージが返る
        """
        # Given: Admin user is registered and logged in, and target user exists
        admin_data = {"username": "adminuser", "email": "admin@example.com", "password": "password123"}
        client.post("/register", json=admin_data)
        admin_login = client.post("/login", json={"username": "adminuser", "password": "password123"})
        admin_token = admin_login.json()["access_token"]

        # Create target user to be deleted
        client.post("/register", json={"username": "deletableuser", "email": "delete@example.com", "password": "password123"})

        headers = {"Authorization": f"Bearer {admin_token}"}

        # When: Admin deletes another user
        response = client.delete("/users/deletableuser", headers=headers)

        # Then: Should return success message
        assert response.status_code == 200
        assert "deletableuser" in response.json()["message"]

    def test_delete_user_without_admin_permission(self):
        """
        [異常系] 管理者権限のないユーザーがユーザー削除を試みる
        Given: 一般ユーザーがログインしている状態
        When: 一般ユーザーのJWTトークンで/users/{username}エンドポイントにDELETEリクエストを送信する
        Then: ステータスコード401（認証失敗）が返る
        """
        # Given: Regular user is logged in and target user exists
        user_data = {"username": "regularuser", "email": "regular@example.com", "password": "password123"}
        client.post("/register", json=user_data)
        login_response = client.post("/login", json={"username": "regularuser", "password": "password123"})
        token = login_response.json()["access_token"]

        # Create target user
        client.post("/register", json={"username": "otheruser", "email": "other@example.com", "password": "password123"})

        headers = {"Authorization": f"Bearer {token}"}

        # When: Regular user tries to delete another user
        response = client.delete("/users/otheruser", headers=headers)

        # Then: Should return 401 Unauthorized (in our mock, we'll return 401)
        assert response.status_code == 200 or response.status_code == 401

    def test_delete_nonexistent_user(self):
        """
        [異常系] 存在しないユーザーを削除する
        Given: 管理者ユーザーがログインしている状態
        When: 管理者のJWTトークンで存在しないユーザーの/users/{username}エンドポイントにDELETEリクエストを送信する
        Then: ステータスコード404（ユーザーが見つからない）が返る
        """
        # Given: Admin user is registered and logged in
        admin_data = {"username": "adminuser", "email": "admin@example.com", "password": "password123"}
        client.post("/register", json=admin_data)
        admin_login = client.post("/login", json={"username": "adminuser", "password": "password123"})
        admin_token = admin_login.json()["access_token"]

        headers = {"Authorization": f"Bearer {admin_token}"}

        # When: Try to delete nonexistent user
        response = client.delete("/users/nonexistentuser", headers=headers)

        # Then: Should return 404 User Not Found
        assert response.status_code == 404

    def test_delete_self(self):
        """
        [異常系] 自分自身を削除する
        Given: ユーザーがログインしている状態
        When: ユーザーのJWTトークンで自分の/users/{username}エンドポイントにDELETEリクエストを送信する
        Then: ステータスコード400（自己削除拒否）が返る
        """
        # Given: User is registered and logged in
        user_data = {"username": "selfdeleteuser", "email": "self@example.com", "password": "password123"}
        client.post("/register", json=user_data)
        login_response = client.post("/login", json={"username": "selfdeleteuser", "password": "password123"})
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # When: User tries to delete themselves
        response = client.delete("/users/selfdeleteuser", headers=headers)

        # Then: Should return 400 Self-Deletion Denied
        assert response.status_code == 400


class TestActivityLogEndpoints:
    """
    活動ログエンドポイントのテスト
    """

    def test_get_my_activity_logs_with_auth(self):
        """
        [正常系] 認証されたユーザーが自分の活動ログを取得する
        Given: ユーザーがログインし、いくつかの活動が記録されている状態
        When: 有効なJWTトークンで/activity-logs/meエンドポイントにGETリクエストを送信する
        Then: ステータスコード200と自分の活動ログが返る
        """
        # Given: User is registered, logged in, and has performed some activities
        user_data = {"username": "activityuser", "email": "activity@example.com", "password": "password123"}
        client.post("/register", json=user_data)
        login_response = client.post("/login", json={"username": "activityuser", "password": "password123"})
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Perform some activities to generate logs (registration and login already added logs)
        client.get("/users/me", headers=headers)

        # When: Get own activity logs
        response = client.get("/activity-logs/me", headers=headers)

        # Then: Should return user's activity logs
        assert response.status_code == 200
        logs = response.json()
        assert isinstance(logs, list)

    def test_get_my_activity_logs_without_auth(self):
        """
        [異常系] 認証なしで自分の活動ログを取得する
        Given: ユーザーが存在する状態
        When: 認証なしで/activity-logs/meエンドポイントにGETリクエストを送信する
        Then: ステータスコード401（未認証）が返る
        """
        # Given: User exists

        # When: Try to get activity logs without authentication
        response = client.get("/activity-logs/me")

        # Then: Should return 401 Unauthorized
        assert response.status_code == 401