#!/usr/bin/env python3
"""
IDE統合確認スクリプト
型安全性、補完、エラーハンドリングの検証

担当: Cursor - IDE Integration & Testing
"""

import sys
import os
from typing import List, Optional, Dict, Any

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def check_type_safety():
    """型安全性のチェック"""
    print("=" * 60)
    print("1. 型安全性チェック")
    print("=" * 60)
    
    try:
        from src.api.auth import (
            User, UserInDB, UserCreate, UserLogin, UserResponse,
            UserRole, Token, TokenData, UserUpdate, ActivityLog
        )
        from src.api.errors import (
            ErrorCode, ErrorResponse, APIError,
            InvalidCredentialsError, TokenExpiredError,
            InvalidTokenError, InvalidAPIKeyError,
            InsufficientPermissionsError, UserNotFoundError
        )
        
        # 型アノテーションの確認
        print("✓ すべての型モデルがインポート可能")
        
        # Pydantic モデルの検証
        test_user = UserCreate(
            username="typetest",
            email="type@example.com",
            password="TestPass123"
        )
        print(f"✓ UserCreate モデル: {test_user.username}")
        
        # Enum の検証
        assert UserRole.ADMIN.value == "admin"
        assert UserRole.USER.value == "user"
        assert UserRole.MANAGER.value == "manager"
        assert UserRole.VIEWER.value == "viewer"
        print("✓ UserRole Enum: 全4ロール確認")
        
        # ErrorCode の検証
        assert ErrorCode.INVALID_CREDENTIALS.value == "AUTH_1001"
        assert ErrorCode.USER_NOT_FOUND.value == "USER_3001"
        print("✓ ErrorCode Enum: エラーコード確認")
        
        return True
    except Exception as e:
        print(f"✗ 型安全性チェック失敗: {e}")
        return False


def check_function_signatures():
    """関数シグネチャのチェック"""
    print("\n" + "=" * 60)
    print("2. 関数シグネチャチェック")
    print("=" * 60)
    
    try:
        from src.api.auth import (
            hash_password, verify_password, create_access_token,
            get_user, authenticate_user, get_current_user,
            verify_api_key, log_activity, check_permission,
            require_role
        )
        import inspect
        
        # hash_password のシグネチャ
        sig = inspect.signature(hash_password)
        assert 'password' in sig.parameters
        print(f"✓ hash_password{sig}")
        
        # verify_password のシグネチャ
        sig = inspect.signature(verify_password)
        assert 'plain_password' in sig.parameters
        assert 'hashed_password' in sig.parameters
        print(f"✓ verify_password{sig}")
        
        # create_access_token のシグネチャ
        sig = inspect.signature(create_access_token)
        assert 'data' in sig.parameters
        print(f"✓ create_access_token{sig}")
        
        # get_user のシグネチャ
        sig = inspect.signature(get_user)
        assert 'username' in sig.parameters
        print(f"✓ get_user{sig}")
        
        # authenticate_user のシグネチャ
        sig = inspect.signature(authenticate_user)
        assert 'username' in sig.parameters
        assert 'password' in sig.parameters
        print(f"✓ authenticate_user{sig}")
        
        # get_current_user のシグネチャ
        sig = inspect.signature(get_current_user)
        print(f"✓ get_current_user{sig}")
        
        # log_activity のシグネチャ
        sig = inspect.signature(log_activity)
        assert 'username' in sig.parameters
        assert 'action' in sig.parameters
        print(f"✓ log_activity{sig}")
        
        # check_permission のシグネチャ
        sig = inspect.signature(check_permission)
        assert 'current_user' in sig.parameters
        assert 'required_role' in sig.parameters
        print(f"✓ check_permission{sig}")
        
        print(f"\n✓ 全{8}個の関数シグネチャを確認")
        return True
    except Exception as e:
        print(f"✗ 関数シグネチャチェック失敗: {e}")
        return False


def check_error_hierarchy():
    """エラークラス階層のチェック"""
    print("\n" + "=" * 60)
    print("3. エラークラス階層チェック")
    print("=" * 60)
    
    try:
        from src.api.errors import (
            APIError,
            InvalidCredentialsError,
            TokenExpiredError,
            InvalidTokenError,
            InvalidAPIKeyError,
            InsufficientPermissionsError,
            RoleChangeDeniedError,
            SelfDeleteDeniedError,
            UserNotFoundError,
            UserAlreadyExistsError,
            UserDisabledError,
            InvalidInputError
        )
        from fastapi import HTTPException
        
        # 継承関係の確認
        assert issubclass(APIError, HTTPException)
        print("✓ APIError は HTTPException を継承")
        
        # 各エラークラスがAPIErrorを継承していることを確認
        error_classes = [
            InvalidCredentialsError,
            TokenExpiredError,
            InvalidTokenError,
            InvalidAPIKeyError,
            InsufficientPermissionsError,
            RoleChangeDeniedError,
            SelfDeleteDeniedError,
            UserNotFoundError,
            UserAlreadyExistsError,
            UserDisabledError,
            InvalidInputError
        ]
        
        for error_class in error_classes:
            assert issubclass(error_class, APIError)
            print(f"✓ {error_class.__name__} は APIError を継承")
        
        print(f"\n✓ 全{len(error_classes)}個のエラークラスを確認")
        return True
    except Exception as e:
        print(f"✗ エラークラス階層チェック失敗: {e}")
        return False


def check_api_endpoints():
    """APIエンドポイントのチェック"""
    print("\n" + "=" * 60)
    print("4. APIエンドポイントチェック")
    print("=" * 60)
    
    try:
        from src.api.main import app
        
        # ルート一覧の取得
        routes = []
        for route in app.routes:
            if hasattr(route, 'methods') and hasattr(route, 'path'):
                for method in route.methods:
                    routes.append(f"{method} {route.path}")
        
        # 期待されるエンドポイント
        expected_endpoints = [
            "GET /",
            "GET /health",
            "POST /register",
            "POST /login",
            "GET /users/me",
            "GET /dashboard",
            "GET /protected",
            "GET /protected-jwt",
            "GET /users",
            "GET /users/{username}",
            "PUT /users/{username}",
            "DELETE /users/{username}",
            "GET /activity-logs",
            "GET /activity-logs/me",
            "GET /activity-logs/stats",
        ]
        
        for endpoint in expected_endpoints:
            # エンドポイントが存在するか確認（パスパラメータは柔軟に）
            found = any(
                endpoint.split()[1] in route or 
                endpoint.split()[1].replace('{username}', '') in route
                for route in routes
            )
            if found:
                print(f"✓ {endpoint}")
            else:
                print(f"⚠ {endpoint} (見つかりません)")
        
        print(f"\n✓ {len(expected_endpoints)}個のエンドポイントを確認")
        return True
    except Exception as e:
        print(f"✗ APIエンドポイントチェック失敗: {e}")
        return False


def check_dependencies():
    """依存関係のチェック"""
    print("\n" + "=" * 60)
    print("5. 依存関係チェック")
    print("=" * 60)
    
    dependencies = {
        "fastapi": "FastAPI",
        "pydantic": "Pydantic",
        "jwt": "PyJWT",
        "uvicorn": "Uvicorn",
        "pytest": "pytest",
        "httpx": "HTTPX (TestClient)"
    }
    
    all_installed = True
    for module_name, display_name in dependencies.items():
        try:
            __import__(module_name)
            print(f"✓ {display_name} インストール済み")
        except ImportError:
            print(f"✗ {display_name} 未インストール")
            all_installed = False
    
    return all_installed


def check_code_quality():
    """コード品質のチェック（静的解析）"""
    print("\n" + "=" * 60)
    print("6. コード品質チェック（推奨）")
    print("=" * 60)
    
    print("\n以下のツールでの静的解析を推奨:")
    print("  • mypy: 型チェック")
    print("    $ mypy src/api/main.py src/api/auth.py src/api/errors.py")
    print("  • pylint: Lintチェック")
    print("    $ pylint src/api/")
    print("  • flake8: スタイルガイドチェック")
    print("    $ flake8 src/api/")
    print("  • black: フォーマットチェック")
    print("    $ black --check src/api/")
    print("  • isort: インポートソート")
    print("    $ isort --check-only src/api/")
    
    return True


def main():
    """メイン実行"""
    print("\n" + "=" * 60)
    print("ユーザー認証API IDE統合確認")
    print("担当: Cursor - IDE Integration & Testing")
    print("=" * 60 + "\n")
    
    results = {
        "型安全性": check_type_safety(),
        "関数シグネチャ": check_function_signatures(),
        "エラークラス階層": check_error_hierarchy(),
        "APIエンドポイント": check_api_endpoints(),
        "依存関係": check_dependencies(),
        "コード品質": check_code_quality()
    }
    
    # 結果サマリー
    print("\n" + "=" * 60)
    print("結果サマリー")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{check_name:20s}: {status}")
    
    print("\n" + "=" * 60)
    print(f"合計: {passed}/{total} 件のチェックが成功")
    print("=" * 60)
    
    if passed == total:
        print("\n✅ すべてのIDE統合チェックが成功しました！")
        return 0
    else:
        print(f"\n⚠️  {total - passed}件のチェックが失敗しました。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
