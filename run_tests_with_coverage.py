#!/usr/bin/env python3
"""
RESTful API テスト実行スクリプト（カバレッジ測定付き）
Cursor AI: Test Execution & Coverage Measurement
"""

import subprocess
import sys
import json
from pathlib import Path

def run_command(cmd, description):
    """コマンドを実行し、結果を返す"""
    print(f"\n{'='*70}")
    print(f"🔧 {description}")
    print(f"{'='*70}")
    print(f"Command: {' '.join(cmd)}")
    print()
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
            cwd=Path(__file__).parent
        )
        
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        print("⚠️ Command timed out after 120 seconds")
        return -1, "", "Timeout"
    except Exception as e:
        print(f"❌ Error running command: {e}")
        return -1, "", str(e)

def check_dependencies():
    """必要な依存関係を確認"""
    print("\n" + "="*70)
    print("📦 依存関係チェック")
    print("="*70)
    
    required_packages = {
        'pytest': 'pytest',
        'pytest-cov': 'pytest_cov',
        'fastapi': 'fastapi',
        'pydantic': 'pydantic',
    }
    
    missing = []
    for package, import_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"✅ {package} - インストール済み")
        except ImportError:
            print(f"❌ {package} - 未インストール")
            missing.append(package)
    
    return missing

def install_missing_packages(packages):
    """不足しているパッケージをインストール"""
    if not packages:
        return True
    
    print(f"\n📥 不足しているパッケージをインストール: {', '.join(packages)}")
    cmd = [sys.executable, "-m", "pip", "install", "--user"] + packages
    returncode, stdout, stderr = run_command(cmd, "パッケージインストール")
    
    return returncode == 0

def run_tests():
    """テストを実行"""
    test_file = "test_restful_api_endpoints_simple.py"
    
    # テストファイルの存在確認
    if not Path(test_file).exists():
        print(f"❌ テストファイルが見つかりません: {test_file}")
        return False
    
    # pytest実行（カバレッジなし）
    cmd = [
        sys.executable, "-m", "pytest",
        test_file,
        "-v",
        "--tb=short",
        "--color=yes",
        "-ra"
    ]
    
    returncode, stdout, stderr = run_command(cmd, "pytest テスト実行")
    
    # 結果を解析
    parse_test_results(stdout)
    
    return returncode == 0

def run_tests_with_coverage():
    """カバレッジ測定付きでテストを実行"""
    test_file = "test_restful_api_endpoints_simple.py"
    
    # pytest-cov実行
    cmd = [
        sys.executable, "-m", "pytest",
        test_file,
        "--cov=.",
        "--cov-report=term-missing",
        "--cov-report=html:htmlcov",
        "--cov-report=json:coverage.json",
        "-v",
        "--tb=short"
    ]
    
    returncode, stdout, stderr = run_command(cmd, "pytest カバレッジ測定")
    
    # カバレッジ結果を解析
    parse_coverage_results()
    
    return returncode == 0

def parse_test_results(output):
    """テスト結果を解析"""
    print("\n" + "="*70)
    print("📊 テスト結果サマリー")
    print("="*70)
    
    lines = output.split('\n')
    
    # テスト統計を抽出
    for line in lines:
        if 'passed' in line.lower() or 'failed' in line.lower():
            print(line)

def parse_coverage_results():
    """カバレッジ結果を解析"""
    coverage_file = Path("coverage.json")
    
    if not coverage_file.exists():
        print("⚠️ coverage.json が見つかりません")
        return
    
    print("\n" + "="*70)
    print("📈 カバレッジレポート")
    print("="*70)
    
    try:
        with open(coverage_file) as f:
            data = json.load(f)
        
        totals = data.get('totals', {})
        
        print(f"\n総カバレッジ:")
        print(f"  - 総行数: {totals.get('num_statements', 'N/A')}")
        print(f"  - カバー行数: {totals.get('covered_lines', 'N/A')}")
        print(f"  - 行カバレッジ: {totals.get('percent_covered', 0):.2f}%")
        print(f"  - 未カバー行数: {totals.get('missing_lines', 'N/A')}")
        
        # ファイル別カバレッジ
        files = data.get('files', {})
        if files:
            print(f"\nファイル別カバレッジ:")
            for filepath, file_data in files.items():
                summary = file_data.get('summary', {})
                percent = summary.get('percent_covered', 0)
                print(f"  - {filepath}: {percent:.2f}%")
        
    except Exception as e:
        print(f"❌ カバレッジ結果の解析に失敗: {e}")

def run_simple_todo_tests():
    """TodoListアプリのテストも実行"""
    test_file = "test_todo_list_comprehensive.py"
    
    if not Path(test_file).exists():
        print(f"⚠️ {test_file} が見つかりません（スキップ）")
        return True
    
    cmd = [
        sys.executable, "-m", "pytest",
        test_file,
        "-v",
        "--tb=short",
        "--color=yes"
    ]
    
    returncode, stdout, stderr = run_command(cmd, "TodoList テスト実行")
    
    return returncode == 0

def main():
    """メイン処理"""
    print("\n" + "="*70)
    print("🚀 RESTful API テスト実行 & カバレッジ測定")
    print("="*70)
    
    # 依存関係チェック
    missing_packages = check_dependencies()
    
    if missing_packages:
        print(f"\n⚠️ 不足しているパッケージ: {', '.join(missing_packages)}")
        response = input("インストールしますか？ (y/N): ").strip().lower()
        
        if response == 'y':
            if not install_missing_packages(missing_packages):
                print("❌ パッケージのインストールに失敗しました")
                return 1
        else:
            print("⚠️ 依存関係が不足しているため、テストを実行できません")
            return 1
    
    # テスト実行
    print("\n" + "="*70)
    print("🧪 テスト実行フェーズ")
    print("="*70)
    
    # 基本テスト実行
    test_success = run_tests()
    
    # カバレッジ測定（pytest-covがインストールされている場合）
    try:
        __import__('pytest_cov')
        coverage_success = run_tests_with_coverage()
    except ImportError:
        print("\n⚠️ pytest-cov が未インストールのため、カバレッジ測定をスキップします")
        coverage_success = True
    
    # TodoListテストも実行
    todo_success = run_simple_todo_tests()
    
    # 最終結果
    print("\n" + "="*70)
    print("✨ 最終結果")
    print("="*70)
    
    if test_success and coverage_success and todo_success:
        print("✅ すべてのテストが正常に完了しました！")
        return 0
    else:
        print("❌ 一部のテストが失敗しました")
        return 1

if __name__ == "__main__":
    sys.exit(main())
