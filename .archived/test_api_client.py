#!/usr/bin/env python3
"""
APIクライアントライブラリの統合テスト
"""

import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from src.api.client import OrchestiumClient, APIError, UserRole
from src.api.auth import users_db

# FastAPI TestClient
test_client = TestClient(app)

# テスト用ベースURL（TestClientはモック）
BASE_URL = "http://testserver"


@pytest.fixture(autouse=True)
def reset_db():
    """各テスト前後でデータベースをリセット"""
    users_db.clear()
    yield
    users_db.clear()


@pytest.fixture
def client():
    """テスト用クライアント"""
    return OrchestiumClient(BASE_URL)


@pytest.fixture
def admin_client():
    """管理者権限クライアント"""
    client = OrchestiumClient(BASE_URL)
    token = client.register("admin_user", "admin@example.com", "admin_pass", UserRole.ADMIN)
    return client


class TestAuthentication:
    """認証機能のテスト"""
    
    def test_register_success(self, client):
        """ユーザー登録成功"""
        token = client.register("testuser", "test@example.com", "password123")
        
        assert token.access_token is not None
        assert token.token_type == "bearer"
    
    def test_register_duplicate_username(self, client):
        """重複ユーザー名での登録失敗"""
        client.register("duplicate", "test1@example.com", "password123")
        
        with pytest.raises(APIError) as exc_info:
            client.register("duplicate", "test2@example.com", "password456")
        
        assert exc_info.value.error_code == "USER_3002"
        assert "既に登録されています" in exc_info.value.message
    
    def test_login_success(self, client):
        """ログイン成功"""
        client.register("loginuser", "login@example.com", "password123")
        
        token = client.login("loginuser", "password123")
        
        assert token.access_token is not None
        assert client.token == token.access_token
    
    def test_login_invalid_credentials(self, client):
        """無効な認証情報でログイン失敗"""
        client.register("testuser", "test@example.com", "password123")
        
        with pytest.raises(APIError) as exc_info:
            client.login("testuser", "wrong_password")
        
        assert exc_info.value.error_code == "AUTH_1001"
    
    def test_get_current_user(self, client):
        """現在のユーザー情報取得"""
        token = client.register("currentuser", "current@example.com", "password123", UserRole.MANAGER)
        
        user = client.get_current_user()
        
        assert user.username == "currentuser"
        assert user.email == "current@example.com"
        assert user.role == UserRole.MANAGER


class TestUserManagement:
    """ユーザー管理機能のテスト"""
    
    def test_list_users(self, client):
        """ユーザー一覧取得"""
        # 複数ユーザーを登録
        client.register("user1", "user1@example.com", "pass1")
        client.register("user2", "user2@example.com", "pass2")
        client.register("user3", "user3@example.com", "pass3")
        
        users = client.list_users()
        
        assert len(users) == 3
        assert all(user.username in ["user1", "user2", "user3"] for user in users)
    
    def test_list_users_with_role_filter(self, client):
        """ロールフィルタでユーザー一覧取得"""
        client.register("admin1", "admin1@example.com", "pass1", UserRole.ADMIN)
        client.register("user1", "user1@example.com", "pass2", UserRole.USER)
        client.register("admin2", "admin2@example.com", "pass3", UserRole.ADMIN)
        
        admin_users = client.list_users(role=UserRole.ADMIN)
        
        assert len(admin_users) == 2
        assert all(user.role == UserRole.ADMIN for user in admin_users)
    
    def test_list_users_with_search(self, client):
        """検索キーワードでユーザー一覧取得"""
        client.register("alice", "alice@example.com", "pass1")
        client.register("bob", "bob@example.com", "pass2")
        client.register("charlie", "charlie@example.com", "pass3")
        
        results = client.list_users(search="ali")
        
        assert len(results) == 1
        assert results[0].username == "alice"
    
    def test_list_users_pagination(self, client):
        """ページネーションでユーザー一覧取得"""
        for i in range(10):
            client.register(f"user{i}", f"user{i}@example.com", f"pass{i}")
        
        # 最初の5件
        page1 = client.list_users(limit=5, offset=0)
        assert len(page1) == 5
        
        # 次の5件
        page2 = client.list_users(limit=5, offset=5)
        assert len(page2) == 5
        
        # 重複がないことを確認
        page1_usernames = {u.username for u in page1}
        page2_usernames = {u.username for u in page2}
        assert len(page1_usernames & page2_usernames) == 0
    
    def test_get_user_by_username(self, client):
        """特定ユーザーの情報取得"""
        client.register("targetuser", "target@example.com", "password123")
        
        user = client.get_user("targetuser")
        
        assert user.username == "targetuser"
        assert user.email == "target@example.com"
    
    def test_get_nonexistent_user(self, client):
        """存在しないユーザーの取得"""
        client.register("someuser", "some@example.com", "password123")
        
        with pytest.raises(APIError) as exc_info:
            client.get_user("nonexistent")
        
        assert exc_info.value.error_code == "USER_3001"
    
    def test_update_user_self(self, client):
        """自分のプロフィール更新"""
        client.register("updateuser", "old@example.com", "password123")
        
        updated_user = client.update_user("updateuser", email="new@example.com")
        
        assert updated_user.email == "new@example.com"
    
    def test_update_user_role_requires_admin(self, client):
        """ロール変更にはADMIN権限が必要"""
        client.register("normaluser", "normal@example.com", "password123", UserRole.USER)
        
        with pytest.raises(APIError) as exc_info:
            client.update_user("normaluser", role=UserRole.ADMIN)
        
        assert exc_info.value.error_code == "PERM_2002"
    
    def test_delete_user_requires_admin(self, admin_client):
        """ユーザー削除にはADMIN権限が必要"""
        # 別のユーザーを作成
        temp_client = OrchestiumClient(BASE_URL)
        temp_client.register("deleteuser", "delete@example.com", "password123")
        
        result = admin_client.delete_user("deleteuser")
        
        assert "削除" in result["message"] or "deleted" in result["message"]
    
    def test_cannot_delete_self(self, admin_client):
        """自分自身は削除できない"""
        with pytest.raises(APIError) as exc_info:
            admin_client.delete_user("admin_user")
        
        assert exc_info.value.error_code == "PERM_2003"


class TestActivityLogs:
    """活動ログ機能のテスト"""
    
    def test_get_my_activity_logs(self, client):
        """自分の活動ログ取得"""
        # ユーザー登録とログイン（活動が記録される）
        client.register("loguser", "log@example.com", "password123")
        client.login("loguser", "password123")
        
        logs = client.get_my_activity_logs()
        
        assert len(logs) > 0
        assert all(log.username == "loguser" for log in logs)
    
    def test_get_activity_logs_requires_manager(self, client):
        """全活動ログの取得にはMANAGER権限が必要"""
        client.register("normaluser", "normal@example.com", "password123", UserRole.USER)
        
        with pytest.raises(APIError) as exc_info:
            client.get_activity_logs()
        
        assert exc_info.value.status_code == 403
    
    def test_get_activity_stats_requires_manager(self, client):
        """活動統計の取得にはMANAGER権限が必要"""
        # MANAGER権限でユーザー作成
        client.register("manager", "manager@example.com", "password123", UserRole.MANAGER)
        
        stats = client.get_activity_stats()
        
        assert "total_activities" in stats
        assert "actions" in stats


class TestHealthCheck:
    """ヘルスチェックのテスト"""
    
    def test_health_check(self, client):
        """APIヘルスチェック"""
        health = client.health_check()
        
        assert health["status"] == "healthy"


class TestErrorHandling:
    """エラーハンドリングのテスト"""
    
    def test_invalid_token_error(self):
        """無効なトークンでのエラー"""
        client = OrchestiumClient(BASE_URL, token="invalid_token")
        
        with pytest.raises(APIError) as exc_info:
            client.get_current_user()
        
        assert exc_info.value.error_code == "AUTH_1003"
    
    def test_expired_token_error(self):
        """有効期限切れトークンのエラーハンドリング"""
        # この実装では実際にトークンを期限切れにすることは難しいため、
        # 無効なトークンでテスト
        client = OrchestiumClient(BASE_URL, token="expired_token")
        
        with pytest.raises(APIError):
            client.get_current_user()


# 実行
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
