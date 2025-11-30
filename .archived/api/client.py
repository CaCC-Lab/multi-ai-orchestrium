"""
Multi-AI Orchestrium API Client Library
開発者体験を向上させる型安全なPythonクライアント
"""

import requests
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from enum import Enum
import json


class UserRole(str, Enum):
    """ユーザーロール"""
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"
    VIEWER = "viewer"


@dataclass
class User:
    """ユーザー情報"""
    username: str
    email: str
    disabled: bool = False
    role: UserRole = UserRole.USER
    created_at: Optional[str] = None
    last_login: Optional[str] = None


@dataclass
class Token:
    """認証トークン"""
    access_token: str
    token_type: str = "bearer"


@dataclass
class ActivityLog:
    """活動ログ"""
    id: str
    username: str
    action: str
    timestamp: str
    details: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None


class APIError(Exception):
    """API エラー基底クラス"""
    def __init__(self, status_code: int, error_code: str, message: str, details: Optional[Dict] = None):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.details = details
        super().__init__(f"[{error_code}] {message}")


class OrchestiumClient:
    """
    Multi-AI Orchestrium API クライアント
    
    使用例:
        client = OrchestiumClient("http://localhost:8000")
        
        # ユーザー登録
        token = client.register("username", "email@example.com", "password")
        
        # ログイン
        token = client.login("username", "password")
        
        # 認証済みクライアント作成
        auth_client = OrchestiumClient("http://localhost:8000", token=token.access_token)
        
        # 現在のユーザー情報取得
        user = auth_client.get_current_user()
        
        # ユーザー一覧取得
        users = auth_client.list_users(role=UserRole.ADMIN, limit=50)
    """
    
    def __init__(self, base_url: str, token: Optional[str] = None, api_key: Optional[str] = None):
        """
        クライアント初期化
        
        Args:
            base_url: APIのベースURL (例: "http://localhost:8000")
            token: JWT認証トークン（オプション）
            api_key: APIキー認証（オプション）
        """
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.api_key = api_key
        self.session = requests.Session()
        
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        elif api_key:
            self.session.headers["Authorization"] = f"Bearer {api_key}"
    
    def _request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict] = None,
        params: Optional[Dict] = None
    ) -> requests.Response:
        """内部リクエストメソッド"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                json=json_data,
                params=params
            )
            
            # エラーレスポンスのハンドリング
            if response.status_code >= 400:
                try:
                    error_data = response.json()
                    raise APIError(
                        status_code=response.status_code,
                        error_code=error_data.get("error_code", "UNKNOWN"),
                        message=error_data.get("message", response.text),
                        details=error_data.get("details")
                    )
                except json.JSONDecodeError:
                    raise APIError(
                        status_code=response.status_code,
                        error_code="UNKNOWN",
                        message=response.text,
                        details=None
                    )
            
            return response
        except requests.RequestException as e:
            raise APIError(
                status_code=0,
                error_code="CONNECTION_ERROR",
                message=f"接続エラー: {str(e)}",
                details=None
            )
    
    # 認証エンドポイント
    
    def register(
        self,
        username: str,
        email: str,
        password: str,
        role: UserRole = UserRole.USER
    ) -> Token:
        """
        新規ユーザー登録
        
        Args:
            username: ユーザー名
            email: メールアドレス
            password: パスワード
            role: ユーザーロール（デフォルト: USER）
        
        Returns:
            Token: アクセストークン
        
        Raises:
            APIError: 登録エラー
        """
        response = self._request(
            "POST",
            "/register",
            json_data={
                "username": username,
                "email": email,
                "password": password,
                "role": role.value
            }
        )
        data = response.json()
        return Token(**data)
    
    def login(self, username: str, password: str) -> Token:
        """
        ユーザーログイン
        
        Args:
            username: ユーザー名
            password: パスワード
        
        Returns:
            Token: アクセストークン
        
        Raises:
            APIError: ログインエラー
        """
        response = self._request(
            "POST",
            "/login",
            json_data={"username": username, "password": password}
        )
        data = response.json()
        token = Token(**data)
        
        # トークンをセッションにセット
        self.token = token.access_token
        self.session.headers["Authorization"] = f"Bearer {token.access_token}"
        
        return token
    
    # ユーザー管理エンドポイント
    
    def get_current_user(self) -> User:
        """
        現在認証されているユーザー情報を取得
        
        Returns:
            User: ユーザー情報
        
        Raises:
            APIError: 認証エラー
        """
        response = self._request("GET", "/users/me")
        data = response.json()
        data["role"] = UserRole(data["role"])
        return User(**data)
    
    def list_users(
        self,
        role: Optional[UserRole] = None,
        disabled: Optional[bool] = None,
        search: Optional[str] = None,
        sort_by: str = "username",
        order: str = "asc",
        limit: int = 100,
        offset: int = 0
    ) -> List[User]:
        """
        ユーザー一覧を取得（フィルタリング・ソート・ページネーション対応）
        
        Args:
            role: ロールでフィルタ
            disabled: 無効状態でフィルタ
            search: ユーザー名またはメールで検索
            sort_by: ソートフィールド (username, email, created_at, last_login)
            order: ソート順序 (asc, desc)
            limit: 最大取得件数
            offset: スキップ件数
        
        Returns:
            List[User]: ユーザーリスト
        """
        params = {
            "sort_by": sort_by,
            "order": order,
            "limit": limit,
            "offset": offset
        }
        
        if role:
            params["role"] = role.value
        if disabled is not None:
            params["disabled"] = disabled
        if search:
            params["search"] = search
        
        response = self._request("GET", "/users", params=params)
        users_data = response.json()
        
        return [User(**{**u, "role": UserRole(u["role"])}) for u in users_data]
    
    def get_user(self, username: str) -> User:
        """
        特定ユーザーの情報を取得
        
        Args:
            username: ユーザー名
        
        Returns:
            User: ユーザー情報
        """
        response = self._request("GET", f"/users/{username}")
        data = response.json()
        data["role"] = UserRole(data["role"])
        return User(**data)
    
    def update_user(
        self,
        username: str,
        email: Optional[str] = None,
        disabled: Optional[bool] = None,
        role: Optional[UserRole] = None
    ) -> User:
        """
        ユーザー情報を更新
        
        Args:
            username: ユーザー名
            email: 新しいメールアドレス
            disabled: 無効フラグ
            role: 新しいロール（ADMIN権限が必要）
        
        Returns:
            User: 更新後のユーザー情報
        """
        update_data = {}
        if email is not None:
            update_data["email"] = email
        if disabled is not None:
            update_data["disabled"] = disabled
        if role is not None:
            update_data["role"] = role.value
        
        response = self._request("PUT", f"/users/{username}", json_data=update_data)
        data = response.json()
        data["role"] = UserRole(data["role"])
        return User(**data)
    
    def delete_user(self, username: str) -> Dict[str, str]:
        """
        ユーザーを削除（ADMIN権限が必要）
        
        Args:
            username: 削除するユーザー名
        
        Returns:
            Dict: 削除結果メッセージ
        """
        response = self._request("DELETE", f"/users/{username}")
        return response.json()
    
    # 活動ログエンドポイント
    
    def get_activity_logs(
        self,
        username: Optional[str] = None,
        action: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[ActivityLog]:
        """
        活動ログを取得（MANAGER/ADMIN権限が必要）
        
        Args:
            username: ユーザー名でフィルタ
            action: アクション種別でフィルタ
            limit: 最大取得件数
            offset: スキップ件数
        
        Returns:
            List[ActivityLog]: 活動ログリスト
        """
        params = {"limit": limit, "offset": offset}
        if username:
            params["username"] = username
        if action:
            params["action"] = action
        
        response = self._request("GET", "/activity-logs", params=params)
        logs_data = response.json()
        return [ActivityLog(**log) for log in logs_data]
    
    def get_my_activity_logs(
        self,
        action: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[ActivityLog]:
        """
        自分の活動ログを取得
        
        Args:
            action: アクション種別でフィルタ
            limit: 最大取得件数
            offset: スキップ件数
        
        Returns:
            List[ActivityLog]: 活動ログリスト
        """
        params = {"limit": limit, "offset": offset}
        if action:
            params["action"] = action
        
        response = self._request("GET", "/activity-logs/me", params=params)
        logs_data = response.json()
        return [ActivityLog(**log) for log in logs_data]
    
    def get_activity_stats(self) -> Dict[str, Any]:
        """
        活動統計を取得（MANAGER/ADMIN権限が必要）
        
        Returns:
            Dict: 統計情報
        """
        response = self._request("GET", "/activity-logs/stats")
        return response.json()
    
    # ヘルスチェック
    
    def health_check(self) -> Dict[str, str]:
        """
        APIヘルスチェック
        
        Returns:
            Dict: ヘルスステータス
        """
        response = self._request("GET", "/health")
        return response.json()


# 使用例
if __name__ == "__main__":
    # クライアント初期化
    client = OrchestiumClient("http://localhost:8000")
    
    try:
        # ヘルスチェック
        health = client.health_check()
        print(f"API Status: {health}")
        
        # ユーザー登録
        token = client.register(
            username="demo_user",
            email="demo@example.com",
            password="secure_password_123",
            role=UserRole.USER
        )
        print(f"Registered! Token: {token.access_token[:20]}...")
        
        # 現在のユーザー情報取得
        user = client.get_current_user()
        print(f"Current User: {user.username} ({user.role.value})")
        
        # ユーザー一覧取得
        users = client.list_users(limit=10)
        print(f"Total Users: {len(users)}")
        
    except APIError as e:
        print(f"API Error: [{e.error_code}] {e.message}")
        if e.details:
            print(f"Details: {e.details}")
