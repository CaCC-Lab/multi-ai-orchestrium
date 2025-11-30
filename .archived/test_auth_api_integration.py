#!/usr/bin/env python3
"""
統合テスト: ユーザー認証API
Cursor - IDE Integration & Testing担当

このテストスイートは以下をカバーします:
1. エンドツーエンドの認証フロー
2. ロールベースアクセス制御（RBAC）
3. アクティビティログ機能
4. エラーハンドリング
5. エッジケース
"""

import pytest
import sys
import os
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
import jwt

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.api.main import app
from src.api.auth import (
    users_db,
    activity_log_db,
    UserRole,
    create_access_token,
    SECRET_KEY,
    ALGORITHM
)

# Initialize test client
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_databases():
    """各テスト前にデータベースをリセット"""
    users_db.clear()
    activity_log_db.clear()
    yield
    users_db.clear()
    activity_log_db.clear()


class TestAuthenticationFlow:
    """認証フローの統合テスト"""

    def test_complete_authentication_flow(self):
        """完全な認証フロー: 登録 → ログイン → 認証済みエンドポイントアクセス"""
        # Step 1: ユーザー登録
        register_data = {
            "username": "flowuser",
            "email": "flow@example.com",
            "password": "SecurePass123!",
            "role": "user"
        }
        register_response = client.post("/register", json=register_data)
        assert register_response.status_code == 200
        register_token = register_response.json()["access_token"]
        assert register_token is not None

        # Step 2: ログイン
        login_data = {
            "username": "flowuser",
            "password": "SecurePass123!"
        }
        login_response = client.post("/login", json=login_data)
        assert login_response.status_code == 200
        login_token = login_response.json()["access_token"]
        assert login_token is not None

        # Step 3: 認証済みエンドポイントアクセス (/users/me)
        headers = {"Authorization": f"Bearer {login_token}"}
        me_response = client.get("/users/me", headers=headers)
        assert me_response.status_code == 200
        user_data = me_response.json()
        assert user_data["username"] == "flowuser"
        assert user_data["email"] == "flow@example.com"
        assert user_data["role"] == "user"

        # Step 4: ダッシュボードアクセス
        dashboard_response = client.get("/dashboard", headers=headers)
        assert dashboard_response.status_code == 200
        assert "Welcome to your dashboard!" in dashboard_response.json()["message"]

    def test_authentication_flow_with_invalid_credentials(self):
        """無効な認証情報でのフロー"""
        # ユーザー登録
        register_data = {
            "username": "invaliduser",
            "email": "invalid@example.com",
            "password": "CorrectPass123"
        }
        client.post("/register", json=register_data)

        # 間違ったパスワードでログイン
        login_data = {
            "username": "invaliduser",
            "password": "WrongPassword"
        }
        login_response = client.post("/login", json=login_data)
        assert login_response.status_code == 401
        assert "Incorrect username or password" in login_response.json()["detail"]

    def test_authentication_with_expired_token(self):
        """期限切れトークンでの認証"""
        # 期限切れトークンを作成（-1分）
        expired_token = create_access_token(
            data={"sub": "testuser"},
            expires_delta=timedelta(minutes=-1)
        )

        headers = {"Authorization": f"Bearer {expired_token}"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 401
        error_data = response.json()
        assert error_data["error_code"] == "AUTH_1002"  # TOKEN_EXPIRED

    def test_authentication_with_malformed_token(self):
        """不正な形式のトークンでの認証"""
        headers = {"Authorization": "Bearer this-is-not-a-jwt-token"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 401


class TestRoleBasedAccessControl:
    """ロールベースアクセス制御（RBAC）のテスト"""

    def test_admin_can_delete_users(self):
        """ADMIN: ユーザー削除可能"""
        # ADMIN登録
        admin_data = {
            "username": "admin",
            "email": "admin@example.com",
            "password": "AdminPass123",
            "role": "admin"
        }
        admin_response = client.post("/register", json=admin_data)
        admin_token = admin_response.json()["access_token"]

        # 一般ユーザー登録
        user_data = {
            "username": "normaluser",
            "email": "normal@example.com",
            "password": "UserPass123"
        }
        client.post("/register", json=user_data)

        # ADMINがユーザー削除
        headers = {"Authorization": f"Bearer {admin_token}"}
        delete_response = client.delete("/users/normaluser", headers=headers)
        assert delete_response.status_code == 200
        assert "deleted successfully" in delete_response.json()["message"]

    def test_user_cannot_delete_users(self):
        """USER: ユーザー削除不可"""
        # 一般ユーザー2人登録
        user1_data = {
            "username": "user1",
            "email": "user1@example.com",
            "password": "Pass123"
        }
        user1_response = client.post("/register", json=user1_data)
        user1_token = user1_response.json()["access_token"]

        user2_data = {
            "username": "user2",
            "email": "user2@example.com",
            "password": "Pass123"
        }
        client.post("/register", json=user2_data)

        # USER権限で削除試行
        headers = {"Authorization": f"Bearer {user1_token}"}
        delete_response = client.delete("/users/user2", headers=headers)
        assert delete_response.status_code == 403  # Forbidden

    def test_manager_can_update_users(self):
        """MANAGER: 他のユーザー更新可能"""
        # MANAGER登録
        manager_data = {
            "username": "manager",
            "email": "manager@example.com",
            "password": "ManagerPass123",
            "role": "manager"
        }
        manager_response = client.post("/register", json=manager_data)
        manager_token = manager_response.json()["access_token"]

        # 一般ユーザー登録
        user_data = {
            "username": "targetuser",
            "email": "target@example.com",
            "password": "UserPass123"
        }
        client.post("/register", json=user_data)

        # MANAGERが他のユーザーを更新
        headers = {"Authorization": f"Bearer {manager_token}"}
        update_data = {"email": "newemail@example.com"}
        update_response = client.put("/users/targetuser", json=update_data, headers=headers)
        assert update_response.status_code == 200
        assert update_response.json()["email"] == "newemail@example.com"

    def test_user_cannot_update_other_users(self):
        """USER: 他のユーザー更新不可"""
        # 一般ユーザー2人登録
        user1_data = {
            "username": "user1",
            "email": "user1@example.com",
            "password": "Pass123"
        }
        user1_response = client.post("/register", json=user1_data)
        user1_token = user1_response.json()["access_token"]

        user2_data = {
            "username": "user2",
            "email": "user2@example.com",
            "password": "Pass123"
        }
        client.post("/register", json=user2_data)

        # USER権限で他のユーザー更新試行
        headers = {"Authorization": f"Bearer {user1_token}"}
        update_data = {"email": "hacked@example.com"}
        update_response = client.put("/users/user2", json=update_data, headers=headers)
        assert update_response.status_code == 403
        assert "don't have permission" in update_response.json()["detail"]

    def test_user_can_update_self(self):
        """USER: 自分自身の更新は可能"""
        user_data = {
            "username": "selfuser",
            "email": "self@example.com",
            "password": "Pass123"
        }
        user_response = client.post("/register", json=user_data)
        user_token = user_response.json()["access_token"]

        # 自分のメールアドレスを更新
        headers = {"Authorization": f"Bearer {user_token}"}
        update_data = {"email": "newemail@example.com"}
        update_response = client.put("/users/selfuser", json=update_data, headers=headers)
        assert update_response.status_code == 200
        assert update_response.json()["email"] == "newemail@example.com"

    def test_only_admin_can_change_roles(self):
        """ロール変更はADMINのみ可能"""
        # MANAGER登録
        manager_data = {
            "username": "manager",
            "email": "manager@example.com",
            "password": "ManagerPass123",
            "role": "manager"
        }
        manager_response = client.post("/register", json=manager_data)
        manager_token = manager_response.json()["access_token"]

        # 一般ユーザー登録
        user_data = {
            "username": "targetuser",
            "email": "target@example.com",
            "password": "Pass123"
        }
        client.post("/register", json=user_data)

        # MANAGERがロール変更試行（失敗すべき）
        headers = {"Authorization": f"Bearer {manager_token}"}
        update_data = {"role": "admin"}
        update_response = client.put("/users/targetuser", json=update_data, headers=headers)
        assert update_response.status_code == 403
        assert "Only admins can change user roles" in update_response.json()["detail"]

    def test_admin_cannot_delete_self(self):
        """ADMIN: 自分自身は削除不可"""
        admin_data = {
            "username": "admin",
            "email": "admin@example.com",
            "password": "AdminPass123",
            "role": "admin"
        }
        admin_response = client.post("/register", json=admin_data)
        admin_token = admin_response.json()["access_token"]

        # 自分自身の削除試行
        headers = {"Authorization": f"Bearer {admin_token}"}
        delete_response = client.delete("/users/admin", headers=headers)
        assert delete_response.status_code == 400
        assert "cannot delete your own account" in delete_response.json()["detail"]


class TestActivityLogging:
    """アクティビティログ機能のテスト"""

    def test_user_registration_logged(self):
        """ユーザー登録がログに記録される"""
        user_data = {
            "username": "loguser",
            "email": "log@example.com",
            "password": "Pass123"
        }
        client.post("/register", json=user_data)

        # アクティビティログを確認
        assert len(activity_log_db) > 0
        log_entry = activity_log_db[0]
        assert log_entry["username"] == "loguser"
        assert log_entry["action"] == "user_registered"

    def test_user_login_logged(self):
        """ユーザーログインがログに記録される"""
        # ユーザー登録
        user_data = {
            "username": "loginloguser",
            "email": "loginlog@example.com",
            "password": "Pass123"
        }
        client.post("/register", json=user_data)
        
        # ログインログをクリア（登録ログを除外）
        activity_log_db.clear()

        # ログイン
        login_data = {
            "username": "loginloguser",
            "password": "Pass123"
        }
        client.post("/login", json=login_data)

        # ログイン成功のログを確認
        login_logs = [log for log in activity_log_db if log["action"] == "user_logged_in"]
        assert len(login_logs) == 1
        assert login_logs[0]["username"] == "loginloguser"

    def test_failed_login_logged(self):
        """ログイン失敗がログに記録される"""
        # ユーザー登録
        user_data = {
            "username": "failuser",
            "email": "fail@example.com",
            "password": "CorrectPass123"
        }
        client.post("/register", json=user_data)
        
        # ログインログをクリア
        activity_log_db.clear()

        # 間違ったパスワードでログイン
        login_data = {
            "username": "failuser",
            "password": "WrongPass"
        }
        client.post("/login", json=login_data)

        # 失敗ログを確認
        failed_logs = [log for log in activity_log_db if log["action"] == "login_failed"]
        assert len(failed_logs) == 1
        assert failed_logs[0]["username"] == "failuser"

    def test_manager_can_view_activity_logs(self):
        """MANAGER: アクティビティログ閲覧可能"""
        # MANAGER登録
        manager_data = {
            "username": "manager",
            "email": "manager@example.com",
            "password": "ManagerPass123",
            "role": "manager"
        }
        manager_response = client.post("/register", json=manager_data)
        manager_token = manager_response.json()["access_token"]

        # アクティビティログ取得
        headers = {"Authorization": f"Bearer {manager_token}"}
        logs_response = client.get("/activity-logs", headers=headers)
        assert logs_response.status_code == 200
        logs = logs_response.json()
        assert isinstance(logs, list)
        assert len(logs) > 0

    def test_user_cannot_view_all_activity_logs(self):
        """USER: 全アクティビティログ閲覧不可"""
        user_data = {
            "username": "normaluser",
            "email": "normal@example.com",
            "password": "Pass123"
        }
        user_response = client.post("/register", json=user_data)
        user_token = user_response.json()["access_token"]

        # アクティビティログ取得試行
        headers = {"Authorization": f"Bearer {user_token}"}
        logs_response = client.get("/activity-logs", headers=headers)
        assert logs_response.status_code == 403

    def test_user_can_view_own_activity_logs(self):
        """USER: 自分のアクティビティログ閲覧可能"""
        user_data = {
            "username": "ownloguser",
            "email": "ownlog@example.com",
            "password": "Pass123"
        }
        user_response = client.post("/register", json=user_data)
        user_token = user_response.json()["access_token"]

        # 自分のアクティビティログ取得
        headers = {"Authorization": f"Bearer {user_token}"}
        logs_response = client.get("/activity-logs/me", headers=headers)
        assert logs_response.status_code == 200
        logs = logs_response.json()
        assert isinstance(logs, list)
        # すべてのログが自分のものであることを確認
        for log in logs:
            assert log["username"] == "ownloguser"


class TestUserManagement:
    """ユーザー管理機能のテスト"""

    def test_get_all_users(self):
        """全ユーザー取得"""
        # 複数ユーザー登録
        for i in range(3):
            user_data = {
                "username": f"user{i}",
                "email": f"user{i}@example.com",
                "password": "Pass123"
            }
            client.post("/register", json=user_data)

        # 最初のユーザーでログイン
        login_data = {"username": "user0", "password": "Pass123"}
        login_response = client.post("/login", json=login_data)
        token = login_response.json()["access_token"]

        # 全ユーザー取得
        headers = {"Authorization": f"Bearer {token}"}
        users_response = client.get("/users", headers=headers)
        assert users_response.status_code == 200
        users = users_response.json()
        assert len(users) == 3

    def test_get_users_with_role_filter(self):
        """ロールフィルタでユーザー取得"""
        # 異なるロールのユーザーを登録
        admin_data = {
            "username": "admin",
            "email": "admin@example.com",
            "password": "Pass123",
            "role": "admin"
        }
        client.post("/register", json=admin_data)

        user_data = {
            "username": "user",
            "email": "user@example.com",
            "password": "Pass123",
            "role": "user"
        }
        client.post("/register", json=user_data)

        # ADMINでログイン
        login_response = client.post("/login", json={"username": "admin", "password": "Pass123"})
        token = login_response.json()["access_token"]

        # USERロールでフィルタ
        headers = {"Authorization": f"Bearer {token}"}
        users_response = client.get("/users?role=user", headers=headers)
        assert users_response.status_code == 200
        users = users_response.json()
        assert len(users) == 1
        assert users[0]["role"] == "user"

    def test_get_users_with_search(self):
        """検索フィルタでユーザー取得"""
        # ユーザー登録
        user_data = {
            "username": "searchable",
            "email": "searchable@example.com",
            "password": "Pass123"
        }
        search_response = client.post("/register", json=user_data)
        token = search_response.json()["access_token"]

        other_data = {
            "username": "other",
            "email": "other@example.com",
            "password": "Pass123"
        }
        client.post("/register", json=other_data)

        # 検索
        headers = {"Authorization": f"Bearer {token}"}
        users_response = client.get("/users?search=searchable", headers=headers)
        assert users_response.status_code == 200
        users = users_response.json()
        assert len(users) == 1
        assert users[0]["username"] == "searchable"

    def test_get_user_by_username(self):
        """ユーザー名で特定ユーザー取得"""
        user_data = {
            "username": "targetuser",
            "email": "target@example.com",
            "password": "Pass123"
        }
        user_response = client.post("/register", json=user_data)
        token = user_response.json()["access_token"]

        # ユーザー取得
        headers = {"Authorization": f"Bearer {token}"}
        get_response = client.get("/users/targetuser", headers=headers)
        assert get_response.status_code == 200
        user = get_response.json()
        assert user["username"] == "targetuser"
        assert user["email"] == "target@example.com"

    def test_get_nonexistent_user(self):
        """存在しないユーザーの取得"""
        user_data = {
            "username": "requester",
            "email": "requester@example.com",
            "password": "Pass123"
        }
        user_response = client.post("/register", json=user_data)
        token = user_response.json()["access_token"]

        headers = {"Authorization": f"Bearer {token}"}
        get_response = client.get("/users/nonexistent", headers=headers)
        assert get_response.status_code == 404


class TestEdgeCases:
    """エッジケースのテスト"""

    def test_register_with_duplicate_username(self):
        """重複ユーザー名で登録"""
        user_data = {
            "username": "duplicate",
            "email": "first@example.com",
            "password": "Pass123"
        }
        first_response = client.post("/register", json=user_data)
        assert first_response.status_code == 200

        # 同じユーザー名で再登録
        duplicate_data = {
            "username": "duplicate",
            "email": "second@example.com",
            "password": "Pass456"
        }
        second_response = client.post("/register", json=duplicate_data)
        assert second_response.status_code == 400
        assert "Username already registered" in second_response.json()["detail"]

    def test_login_with_nonexistent_user(self):
        """存在しないユーザーでログイン"""
        login_data = {
            "username": "nonexistent",
            "password": "AnyPassword"
        }
        login_response = client.post("/login", json=login_data)
        assert login_response.status_code == 401

    def test_access_protected_route_without_token(self):
        """トークンなしで保護されたルートにアクセス"""
        response = client.get("/users/me")
        assert response.status_code == 403  # Forbidden (no credentials)

    def test_access_protected_route_with_invalid_token_format(self):
        """無効な形式のトークンで保護されたルートにアクセス"""
        headers = {"Authorization": "InvalidFormat"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 403

    def test_pagination_with_offset_and_limit(self):
        """ページネーションのテスト"""
        # 10人のユーザーを登録
        for i in range(10):
            user_data = {
                "username": f"pageuser{i}",
                "email": f"page{i}@example.com",
                "password": "Pass123"
            }
            client.post("/register", json=user_data)

        # 最初のユーザーでログイン
        login_response = client.post("/login", json={"username": "pageuser0", "password": "Pass123"})
        token = login_response.json()["access_token"]

        # ページネーション: limit=5, offset=0
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/users?limit=5&offset=0", headers=headers)
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 5

        # ページネーション: limit=5, offset=5
        response = client.get("/users?limit=5&offset=5", headers=headers)
        assert response.status_code == 200
        users = response.json()
        assert len(users) == 5


class TestAPIKeyAuthentication:
    """APIキー認証のテスト"""

    def test_api_key_protected_route_with_valid_key(self):
        """有効なAPIキーで保護されたルートにアクセス"""
        headers = {"Authorization": "Bearer dev-secret-key"}
        response = client.get("/protected", headers=headers)
        assert response.status_code == 200
        assert "You are authenticated with API key!" in response.json()["message"]

    def test_api_key_protected_route_with_invalid_key(self):
        """無効なAPIキーで保護されたルートにアクセス"""
        headers = {"Authorization": "Bearer wrong-api-key"}
        response = client.get("/protected", headers=headers)
        assert response.status_code == 401


class TestErrorHandling:
    """エラーハンドリングのテスト"""

    def test_invalid_credentials_error_structure(self):
        """無効な認証情報エラーの構造"""
        # ユーザー登録
        client.post("/register", json={
            "username": "erroruser",
            "email": "error@example.com",
            "password": "CorrectPass"
        })

        # 間違ったパスワードでログイン
        response = client.post("/login", json={
            "username": "erroruser",
            "password": "WrongPass"
        })

        assert response.status_code == 401
        error = response.json()
        # エラーレスポンスの構造確認
        assert "error_code" in error
        assert error["error_code"] == "AUTH_1001"
        assert "message" in error or "detail" in error

    def test_user_not_found_error_structure(self):
        """ユーザーが見つからないエラーの構造"""
        # ユーザー登録
        user_response = client.post("/register", json={
            "username": "finder",
            "email": "finder@example.com",
            "password": "Pass123"
        })
        token = user_response.json()["access_token"]

        # 存在しないユーザーを取得
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/users/nonexistent", headers=headers)

        assert response.status_code == 404
        error = response.json()
        assert "error_code" in error
        assert error["error_code"] == "USER_3001"


class TestSecurityFeatures:
    """セキュリティ機能のテスト"""

    def test_password_not_returned_in_user_response(self):
        """ユーザーレスポンスにパスワードが含まれないことを確認"""
        user_data = {
            "username": "secureuser",
            "email": "secure@example.com",
            "password": "SecurePass123"
        }
        response = client.post("/register", json=user_data)
        user_response = response.json()

        # トークンのみが返され、パスワードは含まれない
        assert "password" not in user_response
        assert "hashed_password" not in user_response
        assert "access_token" in user_response

    def test_token_contains_username(self):
        """トークンにユーザー名が含まれることを確認"""
        user_data = {
            "username": "tokenuser",
            "email": "token@example.com",
            "password": "Pass123"
        }
        response = client.post("/register", json=user_data)
        token = response.json()["access_token"]

        # トークンをデコード
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        assert decoded["sub"] == "tokenuser"
        assert "exp" in decoded  # 有効期限が含まれる

    def test_password_hashing_produces_different_hashes(self):
        """同じパスワードでも異なるハッシュが生成されることを確認"""
        from src.api.auth import hash_password

        password = "SamePassword123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)

        assert hash1 != hash2  # ソルトがランダムなため異なる


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
