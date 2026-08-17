#!/usr/bin/env python3
"""
統合テスト: 統合された計算機能のテスト
"""

import sys
sys.path.insert(0, '/home/ryu/projects/multi-ai-orchestrium')

from src.utils.calculator import SimpleCalculator, add, subtract, multiply, divide, calculate


def test_class_interface():
    """クラスインターフェースのテスト"""
    print("=" * 60)
    print("テスト1: クラスインターフェース")
    print("=" * 60)
    
    calc = SimpleCalculator()
    
    # 加算テスト
    result = calc.add(10, 5)
    assert result == 15, f"加算失敗: 期待値=15, 実際={result}"
    print(f"✓ 加算テスト成功: 10 + 5 = {result}")
    
    # 減算テスト
    result = calc.subtract(10, 5)
    assert result == 5, f"減算失敗: 期待値=5, 実際={result}"
    print(f"✓ 減算テスト成功: 10 - 5 = {result}")
    
    # 乗算テスト
    result = calc.multiply(4, 3)
    assert result == 12, f"乗算失敗: 期待値=12, 実際={result}"
    print(f"✓ 乗算テスト成功: 4 * 3 = {result}")
    
    # 除算テスト
    result = calc.divide(10, 2)
    assert result == 5.0, f"除算失敗: 期待値=5.0, 実際={result}"
    print(f"✓ 除算テスト成功: 10 / 2 = {result}")
    
    # calculate メソッドテスト
    result = calc.calculate('*', 7, 8)
    assert result == 56, f"calculateメソッド失敗: 期待値=56, 実際={result}"
    print(f"✓ calculateメソッドテスト成功: 7 * 8 = {result}")
    
    print("\n✅ クラスインターフェーステスト: すべて成功\n")


def test_module_functions():
    """モジュールレベル関数のテスト"""
    print("=" * 60)
    print("テスト2: モジュールレベル関数")
    print("=" * 60)
    
    # 加算
    result = add(3.5, 2.7)
    assert abs(result - 6.2) < 0.0001, f"add()失敗: 期待値≈6.2, 実際={result}"
    print(f"✓ add()テスト成功: 3.5 + 2.7 = {result}")
    
    # 減算
    result = subtract(7.8, 4.2)
    assert abs(result - 3.6) < 0.0001, f"subtract()失敗: 期待値≈3.6, 実際={result}"
    print(f"✓ subtract()テスト成功: 7.8 - 4.2 = {result}")
    
    # 乗算
    result = multiply(5, 6)
    assert result == 30, f"multiply()失敗: 期待値=30, 実際={result}"
    print(f"✓ multiply()テスト成功: 5 * 6 = {result}")
    
    # 除算
    result = divide(9, 3)
    assert result == 3.0, f"divide()失敗: 期待値=3.0, 実際={result}"
    print(f"✓ divide()テスト成功: 9 / 3 = {result}")
    
    # calculate関数
    result = calculate('+', 15, 5)
    assert result == 20, f"calculate()失敗: 期待値=20, 実際={result}"
    print(f"✓ calculate()テスト成功: 15 + 5 = {result}")
    
    print("\n✅ モジュールレベル関数テスト: すべて成功\n")


def test_error_handling():
    """エラーハンドリングのテスト"""
    print("=" * 60)
    print("テスト3: エラーハンドリング")
    print("=" * 60)
    
    calc = SimpleCalculator()
    
    # ゼロ除算テスト
    try:
        calc.divide(10, 0)
        assert False, "ゼロ除算エラーが発生しなかった"
    except ValueError as e:
        assert str(e) == "Cannot divide by zero"
        print(f"✓ ゼロ除算エラーテスト成功: {e}")
    
    # 未サポート演算子テスト
    try:
        calc.calculate('%', 10, 5)
        assert False, "未サポート演算子エラーが発生しなかった"
    except ValueError as e:
        assert "Unsupported operation" in str(e)
        print(f"✓ 未サポート演算子エラーテスト成功: {e}")
    
    # 型エラーテスト
    try:
        calc.add("10", 5)
        assert False, "型エラーが発生しなかった"
    except TypeError as e:
        print(f"✓ 型エラーテスト成功: {e}")
    
    print("\n✅ エラーハンドリングテスト: すべて成功\n")


def test_edge_cases():
    """エッジケースのテスト"""
    print("=" * 60)
    print("テスト4: エッジケース")
    print("=" * 60)
    
    calc = SimpleCalculator()
    
    # 負の数
    result = calc.add(-5, 10)
    assert result == 5, f"負の数テスト失敗: 期待値=5, 実際={result}"
    print(f"✓ 負の数テスト成功: -5 + 10 = {result}")
    
    # ゼロ
    result = calc.subtract(0, 7)
    assert result == -7, f"ゼロテスト失敗: 期待値=-7, 実際={result}"
    print(f"✓ ゼロテスト成功: 0 - 7 = {result}")
    
    # 浮動小数点
    result = calc.multiply(2.5, 4)
    assert result == 10.0, f"浮動小数点テスト失敗: 期待値=10.0, 実際={result}"
    print(f"✓ 浮動小数点テスト成功: 2.5 * 4 = {result}")
    
    # 大きな数
    result = calc.add(1e10, 1e10)
    assert result == 2e10, f"大きな数テスト失敗: 期待値=2e10, 実際={result}"
    print(f"✓ 大きな数テスト成功: 1e10 + 1e10 = {result}")
    
    print("\n✅ エッジケーステスト: すべて成功\n")


def main():
    """メインテスト実行"""
    print("\n" + "=" * 60)
    print("統合計算機能 - 包括的テストスイート")
    print("=" * 60 + "\n")
    
    try:
        test_class_interface()
        test_module_functions()
        test_error_handling()
        test_edge_cases()
        
        print("=" * 60)
        print("🎉 すべてのテストが成功しました！")
        print("=" * 60)
        print("\n統合計算機能は正常に動作しています。")
        print("- 四則演算（加算、減算、乗算、除算）")
        print("- エラーハンドリング（ゼロ除算、型エラー）")
        print("- エッジケース対応（負の数、大きな数、浮動小数点）")
        print("- クラスとモジュールレベルの両インターフェース")
        
        return 0
        
    except AssertionError as e:
        print(f"\n❌ テスト失敗: {e}")
        return 1
    except Exception as e:
        print(f"\n❌ 予期しないエラー: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
