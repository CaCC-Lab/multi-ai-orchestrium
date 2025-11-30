# Calculator Usage Guide

**プロジェクト**: Multi-AI Orchestrium  
**バージョン**: 1.0  
**最終更新**: 2025-11-29

---

## 📚 概要

このプロジェクトには3つの独立した計算機実装があります。それぞれ異なるユースケースに最適化されています。

---

## 🎯 どの実装を使うべきか？

### クイックリファレンス

| 要件 | 推奨実装 | ファイル |
|-----|---------|---------|
| **高精度が必要** (金融、科学計算) | エンタープライズ版 | `src/utils/calculator.py` |
| **シンプルでOK** (一般的な計算) | シンプル版 | `simple_add_subtract_calc.py` |
| **CLIツール** (対話型) | CLI版 | `cli_add_subtract_calc.py` |

---

## 🚀 実装の詳細

### 1. エンタープライズグレード版 (`src/utils/calculator.py`)

**特徴**:
- ✅ 4つの演算（加減乗除）
- ✅ Decimal精度管理（精度28桁）
- ✅ 厳密な型検証
- ✅ オーバーフロー・無限大のハンドリング
- ✅ ステートレスクラス設計

**使用例**:

```python
from src.utils.calculator import SimpleCalculator

calc = SimpleCalculator()

# 基本演算
result = calc.add(10, 5)        # 15
result = calc.subtract(10, 5)   # 5
result = calc.multiply(10, 5)   # 50
result = calc.divide(10, 5)     # 2.0

# 高精度が必要な計算
result = calc.add(0.1, 0.2)     # 0.3 (正確)
```

**推奨シナリオ**:
- 金融アプリケーション（精度が重要）
- 科学計算（大きな数値、オーバーフロー管理）
- エンタープライズシステム（厳密な型安全性）

**メリット**:
- 浮動小数点誤差を回避
- エラーハンドリングが完璧
- 本番環境に適している

**デメリット**:
- 若干遅い（Decimal計算のため）
- 4つの演算すべてを含む（不要な場合もある）

---

### 2. シンプル版 (`simple_add_subtract_calc.py`)

**特徴**:
- ✅ 加算・減算のみ
- ✅ 型検証あり
- ✅ 軽量（依存性なし）
- ✅ 理解しやすいコード

**使用例**:

```python
from simple_add_subtract_calc import SimpleAddSubtractCalculator

calc = SimpleAddSubtractCalculator()

# 加算
result = calc.add(10, 5)        # 15
result = calc.add(3.5, 2.7)     # 6.2

# 減算
result = calc.subtract(10, 5)   # 5
result = calc.subtract(7.8, 4.2) # 3.6

# エラーハンドリング
try:
    calc.add("a", 5)  # TypeError
except TypeError as e:
    print(e)  # "Both arguments must be numbers"
```

**推奨シナリオ**:
- 教育プロジェクト（シンプルで理解しやすい）
- 軽量アプリケーション（依存性を最小化）
- プロトタイピング（素早い実装）

**メリット**:
- 非常にシンプル
- 高速（ネイティブfloat演算）
- 依存性なし

**デメリット**:
- 加減のみ（乗除は不可）
- 浮動小数点精度は標準的（Decimalなし）

---

### 3. CLI版 (`cli_add_subtract_calc.py`)

**特徴**:
- ✅ インタラクティブCLIインターフェース
- ✅ 入力検証とエラーハンドリング
- ✅ ユーザーフレンドリーなメニュー
- ✅ `simple_add_subtract_calc.py`をラップ

**使用例**:

```bash
# CLIを起動
python cli_add_subtract_calc.py

# 出力例:
# Welcome to the Simple Addition and Subtraction Calculator!
# Supported operations: Addition (+) and Subtraction (-)
# Type 'exit' at any time to quit.
#
# Select an operation:
# 1. Addition
# 2. Subtraction
# 3. Exit
#
# Enter your choice (1-3): 1
# Enter the first number: 10
# Enter the second number: 5
# Result: 10.0 + 5.0 = 15.0
```

**推奨シナリオ**:
- コマンドラインツール
- スクリプト自動化
- ユーザーとの対話が必要な場合

**メリット**:
- 使いやすいインターフェース
- エラーメッセージが親切
- 入力検証が充実

**デメリット**:
- 対話型のみ（API呼び出しには不向き）
- CLI環境が必要

---

## 📊 比較表

| 項目 | エンタープライズ版 | シンプル版 | CLI版 |
|-----|------------------|-----------|-------|
| **ファイル** | `src/utils/calculator.py` | `simple_add_subtract_calc.py` | `cli_add_subtract_calc.py` |
| **演算** | 加減乗除 | 加減のみ | 加減のみ |
| **精度** | Decimal (28桁) | ネイティブfloat | ネイティブfloat |
| **型検証** | 厳密 | あり | あり |
| **速度** | 中速 | 高速 | 中速 |
| **用途** | 本番環境 | 一般用途 | CLIツール |
| **依存性** | decimal, math, sys | typing | simple_add_subtract_calc |
| **コード行数** | 179行 | 71行 | 65行 |

---

## 🧪 テスト

### エンタープライズ版のテスト

```bash
# テスト実行
python test_calculator.py

# または pytest
pytest test_calculator.py -v
```

**テストカバレッジ**: 25テストケース
- 加算: 5テスト
- 減算: 5テスト
- 乗算: 5テスト
- 除算: 6テスト
- 交換法則: 4テスト

### シンプル版のテスト

```bash
# テスト実行
python test_simple_calc.py

# または pytest
pytest test_simple_calc.py -v
```

**テストカバレッジ**: 11テストケース
- 加算: 4テスト
- 減算: 4テスト
- エラーハンドリング: 3テスト

---

## 💡 実装例

### 例1: Webアプリケーションの価格計算

**シナリオ**: ECサイトで商品の合計金額を計算

```python
from src.utils.calculator import SimpleCalculator

calc = SimpleCalculator()

# 商品価格
item1 = 1200.50
item2 = 3500.75
tax_rate = 0.10

# 小計
subtotal = calc.add(item1, item2)  # 4701.25

# 税込み合計
tax = calc.multiply(subtotal, tax_rate)  # 470.125
total = calc.add(subtotal, tax)  # 5171.375

print(f"合計: ¥{total:.2f}")  # 合計: ¥5171.38
```

**推奨**: エンタープライズ版（金融計算のため）

---

### 例2: 学習用計算機

**シナリオ**: プログラミング初心者向けの教材

```python
from simple_add_subtract_calc import SimpleAddSubtractCalculator

calc = SimpleAddSubtractCalculator()

# 基本的な計算
print("10 + 5 =", calc.add(10, 5))      # 15
print("10 - 5 =", calc.subtract(10, 5)) # 5

# エラーハンドリングの学習
try:
    calc.add("abc", 5)
except TypeError as e:
    print("エラー:", e)
```

**推奨**: シンプル版（理解しやすい）

---

### 例3: バッチ処理スクリプト

**シナリオ**: データファイルの数値を集計

```python
from src.utils.calculator import add

# ファイルから数値を読み込み
with open('data.txt', 'r') as f:
    numbers = [float(line.strip()) for line in f]

# 合計を計算
total = numbers[0]
for num in numbers[1:]:
    total = add(total, num)

print(f"合計: {total}")
```

**推奨**: エンタープライズ版（関数レベルでの使用可能）

---

## 🔧 インストール

### 必要な依存関係

#### エンタープライズ版
```bash
# Python標準ライブラリのみ
# decimal, math, sys は組み込み
```

#### シンプル版
```bash
# typing のみ（Python 3.5+に標準搭載）
```

#### CLI版
```bash
# simple_add_subtract_calc.py が必要
```

---

## 📝 ベストプラクティス

### 1. エラーハンドリング

```python
from src.utils.calculator import SimpleCalculator

calc = SimpleCalculator()

try:
    result = calc.divide(10, 0)
except ZeroDivisionError as e:
    print(f"エラー: {e}")
    # エラーログを記録
    # フォールバック処理
```

### 2. 型ヒントの活用

```python
from typing import Union

Number = Union[int, float]

def calculate_total(prices: list[Number]) -> Number:
    calc = SimpleCalculator()
    total = 0
    for price in prices:
        total = calc.add(total, price)
    return total
```

### 3. テストの作成

```python
import pytest
from src.utils.calculator import SimpleCalculator

def test_add_positive_numbers():
    calc = SimpleCalculator()
    assert calc.add(5, 3) == 8

def test_divide_by_zero():
    calc = SimpleCalculator()
    with pytest.raises(ZeroDivisionError):
        calc.divide(10, 0)
```

---

## 🚨 よくある問題と解決策

### 問題1: 浮動小数点精度の誤差

**症状**:
```python
calc.add(0.1, 0.2)  # 0.30000000000000004
```

**解決策**:
- **エンタープライズ版を使用** (Decimal精度)
- またはテストで `math.isclose()` を使用

```python
import math
result = calc.add(0.1, 0.2)
assert math.isclose(result, 0.3)  # ✅
```

---

### 問題2: インポートエラー

**症状**:
```python
ModuleNotFoundError: No module named 'src'
```

**解決策**:
```bash
# プロジェクトルートから実行
cd /home/ryu/projects/multi-ai-orchestrium
python -m src.utils.calculator

# または PYTHONPATH を設定
export PYTHONPATH=/home/ryu/projects/multi-ai-orchestrium
```

---

### 問題3: 型エラー

**症状**:
```python
calc.add("10", "5")  # TypeError
```

**解決策**:
```python
# 明示的な型変換
calc.add(float("10"), float("5"))  # ✅ 15.0
```

---

## 📚 参考資料

### 関連ファイル

- **実装**:
  - `src/utils/calculator.py` - エンタープライズ版
  - `simple_add_subtract_calc.py` - シンプル版
  - `cli_add_subtract_calc.py` - CLI版

- **テスト**:
  - `test_calculator.py` - エンタープライズ版テスト
  - `test_simple_calc.py` - シンプル版テスト

- **ドキュメント**:
  - `CALCULATOR_INTEGRATION_REPORT.md` - 統合レポート
  - `SIMPLE_CALCULATOR_README.md` - シンプル版詳細

### Python公式ドキュメント

- [decimal — Decimal fixed point and floating point arithmetic](https://docs.python.org/3/library/decimal.html)
- [math — Mathematical functions](https://docs.python.org/3/library/math.html)

---

## 🎓 まとめ

### 選択フローチャート

```
計算機能が必要
  │
  ├─ 金融・科学計算？
  │   └─ YES → エンタープライズ版 (src/utils/calculator.py)
  │
  ├─ CLIツール？
  │   └─ YES → CLI版 (cli_add_subtract_calc.py)
  │
  └─ 一般的な計算？
      └─ YES → シンプル版 (simple_add_subtract_calc.py)
```

### 推奨事項

1. **新規プロジェクト**: まずシンプル版で開始
2. **高精度が必要になったら**: エンタープライズ版に移行
3. **ユーザーインタラクション**: CLI版を使用

---

**作成者**: Cursor (final-integration)  
**日付**: 2025-11-29  
**バージョン**: 1.0
