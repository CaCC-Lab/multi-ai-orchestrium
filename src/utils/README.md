# Utils Directory

このディレクトリには、Multi-AI Orchestriumプロジェクトで使用されるユーティリティモジュールが含まれています。

## 含まれるモジュール

### calculator.py

シンプルな計算機能（加算・減算）を提供するモジュール。

#### クイックスタート

```python
from src.utils.calculator import SimpleCalculator, add, subtract

# クラスの使用
calc = SimpleCalculator()
result = calc.add(10, 5)  # 15

# モジュール関数の使用（推奨）
result = add(3, 7)        # 10
result = subtract(15, 8)  # 7
```

#### CLI使用方法

```bash
# 加算
python3 cli/utils/calculator_cli.py add 10 5

# 減算
python3 cli/utils/calculator_cli.py sub 10 5

# ヘルプ
python3 cli/utils/calculator_cli.py --help
```

#### 詳細ドキュメント

完全なドキュメントは以下を参照してください：
- [CALCULATOR_INTEGRATION.md](../../docs/CALCULATOR_INTEGRATION.md)

#### テスト

```bash
# 統合テストの実行
bash tests/integration/test_calculator_integration.sh
```

## 今後の追加予定

- 追加の数学ユーティリティ
- 文字列処理ヘルパー
- データ変換ツール

---

**Last Updated**: 2025-12-01
