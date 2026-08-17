#!/usr/bin/env python3
"""
Direct Test Execution - RESTful API Tests
Cursor AI: Manual Test Execution & Analysis
"""

import sys
import os

# Add project root to path
sys.path.insert(0, '/home/ryu/projects/multi-ai-orchestrium')

# Import test modules
try:
    # Try to run simple REST API tests directly
    print("="*70)
    print("🚀 RESTful API テスト実行開始")
    print("="*70)
    print()
    
    # Check if pytest is available
    try:
        import pytest
        print("✅ pytest がインストールされています")
        pytest_version = pytest.__version__
        print(f"   バージョン: {pytest_version}")
    except ImportError:
        print("❌ pytest が見つかりません")
        print("   インストール: pip install pytest pytest-cov")
        sys.exit(1)
    
    # Check other dependencies
    print()
    print("依存関係チェック:")
    dependencies = [
        ('fastapi', 'FastAPI'),
        ('pydantic', 'Pydantic'),
        ('jwt', 'PyJWT'),
    ]
    
    all_deps_ok = True
    for module_name, display_name in dependencies:
        try:
            __import__(module_name)
            print(f"  ✅ {display_name}")
        except ImportError:
            print(f"  ❌ {display_name} - 未インストール")
            all_deps_ok = False
    
    if not all_deps_ok:
        print()
        print("⚠️ 不足している依存関係があります")
        print("   インストール: pip install fastapi pydantic pyjwt")
    
    print()
    print("="*70)
    print("🧪 テストファイル実行")
    print("="*70)
    print()
    
    # Run pytest programmatically
    test_files = [
        'test_restful_api_endpoints_simple.py',
        'test_todo_list_comprehensive.py',
    ]
    
    results = {}
    
    for test_file in test_files:
        if not os.path.exists(test_file):
            print(f"⚠️ {test_file} が見つかりません（スキップ）")
            continue
        
        print(f"\n📝 テスト実行: {test_file}")
        print("-" * 70)
        
        # Run pytest with detailed output
        exit_code = pytest.main([
            test_file,
            '-v',
            '--tb=short',
            '--color=yes',
            '-ra',
            '--maxfail=5'  # Stop after 5 failures to save time
        ])
        
        results[test_file] = exit_code
        
        if exit_code == 0:
            print(f"✅ {test_file}: すべてのテストが成功")
        else:
            print(f"❌ {test_file}: 一部のテストが失敗 (exit code: {exit_code})")
    
    # Coverage measurement (if pytest-cov is available)
    print()
    print("="*70)
    print("📈 カバレッジ測定")
    print("="*70)
    print()
    
    try:
        import pytest_cov
        print("✅ pytest-cov がインストールされています")
        
        # Run with coverage
        for test_file in test_files:
            if not os.path.exists(test_file):
                continue
            
            print(f"\n📊 カバレッジ測定: {test_file}")
            print("-" * 70)
            
            pytest.main([
                test_file,
                '--cov=.',
                '--cov-report=term-missing:skip-covered',
                '--cov-report=html:htmlcov',
                '-q'
            ])
            
    except ImportError:
        print("⚠️ pytest-cov が見つかりません")
        print("   カバレッジ測定をスキップします")
        print("   インストール: pip install pytest-cov")
    
    # Summary
    print()
    print("="*70)
    print("📋 テスト結果サマリー")
    print("="*70)
    print()
    
    total_tests = len(results)
    successful_tests = sum(1 for code in results.values() if code == 0)
    
    for test_file, exit_code in results.items():
        status = "✅ 成功" if exit_code == 0 else f"❌ 失敗 (code: {exit_code})"
        print(f"  {test_file}: {status}")
    
    print()
    print(f"総テストファイル数: {total_tests}")
    print(f"成功: {successful_tests}")
    print(f"失敗: {total_tests - successful_tests}")
    
    # Exit with appropriate code
    if successful_tests == total_tests:
        print()
        print("✨ すべてのテストが正常に完了しました！")
        sys.exit(0)
    else:
        print()
        print("⚠️ 一部のテストが失敗しました")
        sys.exit(1)

except Exception as e:
    print()
    print("="*70)
    print(f"❌ エラーが発生しました: {e}")
    print("="*70)
    import traceback
    traceback.print_exc()
    sys.exit(1)
