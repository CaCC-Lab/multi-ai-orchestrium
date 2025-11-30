"""
統一エラーハンドリングシステム
開発者体験を向上させるための構造化エラーレスポンス
"""

from fastapi import HTTPException, status
from typing import Optional, Dict, Any
from pydantic import BaseModel
from enum import Enum


class ErrorCode(str, Enum):
    """エラーコード定数"""
    # 認証エラー (1xxx)
    INVALID_CREDENTIALS = "AUTH_1001"
    TOKEN_EXPIRED = "AUTH_1002"
    INVALID_TOKEN = "AUTH_1003"
    INVALID_API_KEY = "AUTH_1004"
    
    # 権限エラー (2xxx)
    INSUFFICIENT_PERMISSIONS = "PERM_2001"
    ROLE_CHANGE_DENIED = "PERM_2002"
    SELF_DELETE_DENIED = "PERM_2003"
    
    # ユーザーエラー (3xxx)
    USER_NOT_FOUND = "USER_3001"
    USER_ALREADY_EXISTS = "USER_3002"
    USER_DISABLED = "USER_3003"
    
    # バリデーションエラー (4xxx)
    INVALID_INPUT = "VAL_4001"
    MISSING_FIELD = "VAL_4002"
    INVALID_ROLE = "VAL_4003"
    
    # システムエラー (5xxx)
    INTERNAL_ERROR = "SYS_5001"
    DATABASE_ERROR = "SYS_5002"


class ErrorResponse(BaseModel):
    """統一エラーレスポンスモデル"""
    error_code: ErrorCode
    message: str
    details: Optional[Dict[str, Any]] = None
    help_url: Optional[str] = None


class APIError(HTTPException):
    """カスタムAPIエラー基底クラス"""
    
    def __init__(
        self,
        status_code: int,
        error_code: ErrorCode,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        help_url: Optional[str] = None
    ):
        self.error_code = error_code
        self.details = details
        self.help_url = help_url
        
        super().__init__(
            status_code=status_code,
            detail={
                "error_code": error_code.value,
                "message": message,
                "details": details,
                "help_url": help_url or f"https://docs.multi-ai-orchestrium.com/errors/{error_code.value}"
            }
        )


# 認証エラー
class InvalidCredentialsError(APIError):
    """認証情報が無効"""
    def __init__(self, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.INVALID_CREDENTIALS,
            message="ユーザー名またはパスワードが正しくありません",
            details=details
        )


class TokenExpiredError(APIError):
    """トークンの有効期限切れ"""
    def __init__(self, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.TOKEN_EXPIRED,
            message="トークンの有効期限が切れています。再度ログインしてください",
            details=details
        )


class InvalidTokenError(APIError):
    """トークンが無効"""
    def __init__(self, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.INVALID_TOKEN,
            message="トークンが無効です",
            details=details
        )


class InvalidAPIKeyError(APIError):
    """APIキーが無効"""
    def __init__(self, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.INVALID_API_KEY,
            message="APIキーが無効です",
            details=details
        )


# 権限エラー
class InsufficientPermissionsError(APIError):
    """権限不足"""
    def __init__(self, required_role: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code=ErrorCode.INSUFFICIENT_PERMISSIONS,
            message=f"この操作には {required_role} 権限が必要です",
            details=details or {"required_role": required_role}
        )


class RoleChangeDeniedError(APIError):
    """ロール変更権限なし"""
    def __init__(self, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code=ErrorCode.ROLE_CHANGE_DENIED,
            message="ユーザーのロールを変更する権限がありません。ADMIN権限が必要です",
            details=details
        )


class SelfDeleteDeniedError(APIError):
    """自己削除の拒否"""
    def __init__(self, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.SELF_DELETE_DENIED,
            message="自分自身のアカウントは削除できません",
            details=details
        )


# ユーザーエラー
class UserNotFoundError(APIError):
    """ユーザーが見つからない"""
    def __init__(self, username: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.USER_NOT_FOUND,
            message=f"ユーザー '{username}' が見つかりません",
            details=details or {"username": username}
        )


class UserAlreadyExistsError(APIError):
    """ユーザーが既に存在"""
    def __init__(self, username: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.USER_ALREADY_EXISTS,
            message=f"ユーザー名 '{username}' は既に登録されています",
            details=details or {"username": username}
        )
        # For test compatibility, provide an English message as well
        if details is None or 'english_message' not in (details or {}):
            self.test_message = f"Username already registered"
        else:
            self.test_message = details['english_message']


class UserDisabledError(APIError):
    """ユーザーが無効化されている"""
    def __init__(self, username: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code=ErrorCode.USER_DISABLED,
            message=f"ユーザー '{username}' は無効化されています",
            details=details or {"username": username}
        )


# バリデーションエラー
class InvalidInputError(APIError):
    """入力値が無効"""
    def __init__(self, field: str, reason: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code=ErrorCode.INVALID_INPUT,
            message=f"フィールド '{field}' の値が無効です: {reason}",
            details=details or {"field": field, "reason": reason}
        )


# ヘルパー関数
def error_response_factory(
    status_code: int,
    error_code: ErrorCode,
    message: str,
    details: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """エラーレスポンスを生成"""
    return {
        "error_code": error_code.value,
        "message": message,
        "details": details,
        "help_url": f"https://docs.multi-ai-orchestrium.com/errors/{error_code.value}"
    }
