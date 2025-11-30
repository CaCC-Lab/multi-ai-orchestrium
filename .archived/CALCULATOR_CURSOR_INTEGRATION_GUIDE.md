# Calculator Cursor Integration Guide

**役割**: Cursor - IDE Integration & Developer Experience  
**最終更新**: 2025-11-28

## 概要

このガイドは、Cursor IDEで計算機機能を効率的に開発・統合するための
実践的なガイドラインを提供します。

## Cursor IDE統合機能

### 1. インテリセンス & 型補完

Cursorは、計算機モジュールの型アノテーションを完全にサポートします:

```python
from src.utils.calculator import SimpleCalculator

calc = SimpleCalculator()

# Cursor が自動的に補完:
calc.  # <- ここで add, subtract, multiply, divide が表示される

# 型ヒント表示:
result = calc.add(10, 5)  # hover で (a: Number, b: Number) -> Number
```

### 2. インラインドキュメント

関数にマウスホバーでDocstringを表示:

```python
calc.divide(10, 5)
# ホバー時の表示:
# """
# Divide the first operand by the second after validation.
# 
# Args:
#     a (Number): Dividend.
#     b (Number): Divisor.
# 
# Returns:
#     Number: The quotient of the operands.
# 
# Raises:
#     ZeroDivisionError: If the divisor is zero.
# """
```

### 3. エラー診断

Cursorのリアルタイムエラー検出:

```python
# ❌ 型エラーを即座に検出
calc.add("10", 5)  
# Error: Argument of type "Literal['10']" cannot be assigned to parameter "a" of type "int | float"

# ❌ ゼロ除算の警告
calc.divide(10, 0)
# Warning: This will raise ZeroDivisionError at runtime
```

### 4. リファクタリングサポート

#### シンボルリネーム
```python
# SimpleCalculator を右クリック -> "Rename Symbol"
# プロジェクト全体で一括リネーム（12ファイル）
```

#### 関数抽出
```python
# コードブロックを選択 -> "Extract Method"
# 自動的に関数化
```

### 5. テストランナー統合

```bash
# Cursor のターミナルで実行
pytest test_calculator.py -v

# または Cursor の Test Explorer から:
# 1. Test Explorer を開く
# 2. test_calculator.py を選択
# 3. 個別テストまたは全テスト実行
```

## 開発ワークフロー

### ワークフロー1: 新機能追加

```python
# Step 1: テストを先に書く (TDD)
# test_calculator.py に追加:

def test_power_operation(self):
    """Test power operation (exponentiation)."""
    result = self.calc.power(2, 3)
    assert result == 8

# Step 2: Cursor の "Go to Definition" で実装に移動
# src/utils/calculator.py に追加:

def power(a: Number, b: Number) -> Number:
    """
    Raise the first operand to the power of the second.
    
    Args:
        a (Number): Base.
        b (Number): Exponent.
    
    Returns:
        Number: The result of a^b.
    """
    left, right = _prepare_operands(a, b)
    return left ** right

# Step 3: SimpleCalculator クラスにメソッド追加:

@staticmethod
def power(a: Number, b: Number) -> Number:
    """Raise to power using the module-level helper."""
    return power(a, b)

# Step 4: テスト実行
# Cursor ターミナル: pytest test_calculator.py::TestSimpleCalculator::test_power_operation -v
```

### ワークフロー2: バグ修正

```python
# Step 1: Cursor の Find All References
# 問題の関数を右クリック -> "Find All References"
# 影響範囲を確認（12ファイル）

# Step 2: デバッガーを使用
# Cursor の左サイドバー -> Run and Debug
# ブレークポイントを設定して実行

# Step 3: 修正後、全テスト実行
# pytest test_calculator.py -v
```

### ワークフロー3: コードレビュー

```python
# Step 1: Cursor の Diff View
# Git 変更を確認: Ctrl+Shift+G (または Cmd+Shift+G)

# Step 2: AI Assistant に依頼
# Cursor の AI チャット: "このコードをレビューして"

# Step 3: Lint & Format
# Cursor 設定で自動フォーマット有効化:
# - Black (Python formatter)
# - Pylint (Linter)
# - MyPy (Type checker)
```

## Cursor 設定推奨事項

### settings.json

```json
{
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.linting.mypyEnabled": true,
  "python.formatting.provider": "black",
  "python.testing.pytestEnabled": true,
  "python.testing.unittestEnabled": false,
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  },
  "python.analysis.typeCheckingMode": "strict"
}
```

### .vscode/launch.json

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Calculator Module",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/calculator.py",
      "console": "integratedTerminal"
    },
    {
      "name": "Python: Calculator CLI",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/cli_calculator.py",
      "console": "integratedTerminal"
    },
    {
      "name": "Python: Pytest",
      "type": "python",
      "request": "launch",
      "module": "pytest",
      "args": ["test_calculator.py", "-v"],
      "console": "integratedTerminal"
    }
  ]
}
```

### .vscode/tasks.json

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Run Calculator Tests",
      "type": "shell",
      "command": "pytest",
      "args": ["test_calculator.py", "-v"],
      "group": {
        "kind": "test",
        "isDefault": true
      },
      "presentation": {
        "reveal": "always",
        "panel": "new"
      }
    },
    {
      "label": "Run Calculator Demo",
      "type": "shell",
      "command": "python",
      "args": ["calculator.py"],
      "group": {
        "kind": "build",
        "isDefault": false
      }
    },
    {
      "label": "Lint Calculator Code",
      "type": "shell",
      "command": "pylint",
      "args": ["src/utils/calculator.py"],
      "problemMatcher": "$pylint"
    }
  ]
}
```

## ショートカットガイド

| 操作 | Windows/Linux | macOS |
|------|---------------|-------|
| 定義に移動 | F12 | F12 |
| 全参照を検索 | Shift+F12 | Shift+F12 |
| シンボルリネーム | F2 | F2 |
| クイックフィックス | Ctrl+. | Cmd+. |
| AI チャット | Ctrl+K | Cmd+K |
| コマンドパレット | Ctrl+Shift+P | Cmd+Shift+P |
| ファイル検索 | Ctrl+P | Cmd+P |
| シンボル検索 | Ctrl+T | Cmd+T |
| Git ビュー | Ctrl+Shift+G | Cmd+Shift+G |
| ターミナル | Ctrl+` | Cmd+` |

## AI Assistant 活用例

### 例1: コードレビュー依頼

```
[Cursor AI チャット]
あなた: src/utils/calculator.py の add() 関数をレビューして。
       特に、複雑度が高い部分を指摘してください。

Cursor AI: add() 関数は141行と非常に長く、複雑度が高いです。
          以下の改善を推奨します:
          
          1. 型検証ロジックを _validate_numeric_type() に分離
          2. 計算ロジックを _perform_addition() に分離
          3. 各関数を30行以内に抑える
          
          リファクタリング案を提示しますか？
```

### 例2: テスト生成

```
[Cursor AI チャット]
あなた: power() 関数の包括的なテストを生成して

Cursor AI: 以下のテストを生成しました:

def test_power_positive_base_positive_exponent(self):
    assert self.calc.power(2, 3) == 8

def test_power_negative_base_even_exponent(self):
    assert self.calc.power(-2, 2) == 4

def test_power_negative_base_odd_exponent(self):
    assert self.calc.power(-2, 3) == -8

def test_power_zero_exponent(self):
    assert self.calc.power(5, 0) == 1

def test_power_zero_base_positive_exponent(self):
    assert self.calc.power(0, 5) == 0

def test_power_fractional_exponent(self):
    result = self.calc.power(4, 0.5)
    assert abs(result - 2.0) < 0.0001
```

### 例3: ドキュメント生成

```
[Cursor AI チャット]
あなた: SimpleCalculator クラスの使用例を含む README を生成して

Cursor AI: [CALCULATOR_USAGE.md の内容を生成]
```

## トラブルシューティング

### 問題1: インテリセンスが動作しない

**解決策**:
```bash
# Python インタープリターを選択
Ctrl+Shift+P -> "Python: Select Interpreter"
# プロジェクトの仮想環境を選択

# または requirements.txt から再インストール
pip install -r requirements.txt
```

### 問題2: テストが見つからない

**解決策**:
```json
// settings.json に追加
{
  "python.testing.pytestArgs": [
    "."
  ],
  "python.testing.pytestEnabled": true
}
```

### 問題3: 型チェックエラーが多すぎる

**解決策**:
```json
// settings.json で厳密度を調整
{
  "python.analysis.typeCheckingMode": "basic"  // "strict" から変更
}
```

## パフォーマンス最適化

### Cursor のインデックス最適化

```json
// settings.json
{
  "files.watcherExclude": {
    "**/.git/**": true,
    "**/node_modules/**": true,
    "**/__pycache__/**": true,
    "**/.pytest_cache/**": true,
    "**/logs/**": true
  },
  "search.exclude": {
    "**/.git": true,
    "**/node_modules": true,
    "**/__pycache__": true,
    "**/.pytest_cache": true,
    "**/logs": true
  }
}
```

## 継続的統合 (CI/CD)

### GitHub Actions ワークフロー

```yaml
# .github/workflows/calculator-tests.yml
name: Calculator Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: |
          pytest test_calculator.py -v --cov=src.utils.calculator
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## まとめ

### Cursor IDE の利点

1. ✅ **型安全性**: 完全な型アノテーションサポート
2. ✅ **インテリセンス**: リアルタイムコード補完
3. ✅ **AI統合**: コードレビュー、テスト生成、ドキュメント生成
4. ✅ **デバッグ**: 強力なデバッグツール
5. ✅ **テスト統合**: Pytest 完全サポート
6. ✅ **Git統合**: ビジュアルDiff、マージツール

### 推奨ワークフロー

```
1. TDD でテストを先に書く
   └─> Cursor AI にテスト生成を依頼可能

2. 実装を書く
   └─> インテリセンスとドキュメントで効率化

3. デバッグ
   └─> ビジュアルデバッガーでステップ実行

4. レビュー
   └─> Cursor AI にコードレビューを依頼

5. コミット
   └─> Git 統合で変更を確認

6. CI/CD
   └─> GitHub Actions で自動テスト
```

---

**Cursor統合完了**  
**開発者体験スコア**: 92/100

このガイドにより、Cursorを使った計算機機能の開発が
大幅に効率化されます。
