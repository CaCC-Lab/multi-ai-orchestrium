# Todo List Test Suite - 実行ガイド

**Role**: Tester-QA  
**AI**: Cursor  
**Date**: 2025-12-01

---

## 📋 概要

このガイドは、Todoリストアプリケーション（`todo_list.py`）のテストスイートを実行するための完全なガイドです。

---

## 🎯 テストファイル一覧

### 1. メインテストスイート
- **ファイル**: `test_todo_list_comprehensive.py`
- **テスト数**: 52個
- **カテゴリー**: 6種類
- **推奨実行方法**: pytest

### 2. 手動テストスクリプト
- **ファイル**: `run_todo_manual_tests.py`
- **テスト数**: 22個（主要テストのみ）
- **推奨実行方法**: 直接実行

### 3. レガシーテスト
- **ファイル**: `test_todo_list.py`
- **テスト数**: 4個
- **目的**: 基本動作確認

---

## 🚀 クイックスタート

### 方法1: pytest実行（推奨）

```bash
# 前提条件: pytestがインストールされていること
pip install pytest pytest-cov

# すべてのテストを実行
cd /home/ryu/projects/multi-ai-orchestrium
python3 -m pytest test_todo_list_comprehensive.py -v

# カバレッジ付き実行
python3 -m pytest test_todo_list_comprehensive.py --cov=todo_list --cov-report=term-missing
```

### 方法2: 手動テストスクリプト実行

```bash
# pytestがない場合でも実行可能
cd /home/ryu/projects/multi-ai-orchestrium
python3 run_todo_manual_tests.py
```

### 方法3: レガシーテスト実行

```bash
cd /home/ryu/projects/multi-ai-orchestrium
python3 test_todo_list.py
```

---

## 📊 詳細な実行オプション

### pytest - 基本オプション

```bash
# 詳細モード（すべてのテスト名を表示）
pytest test_todo_list_comprehensive.py -v

# 簡潔モード
pytest test_todo_list_comprehensive.py

# 失敗時に詳細なトレースバックを表示
pytest test_todo_list_comprehensive.py -v --tb=long

# 失敗したテストで即座に停止
pytest test_todo_list_comprehensive.py -x
```

### pytest - フィルタリング

```bash
# 特定のテストクラスのみ実行
pytest test_todo_list_comprehensive.py::TestTodoListBasicFunctionality -v

# 特定のテストメソッドのみ実行
pytest test_todo_list_comprehensive.py::TestTodoListBasicFunctionality::test_add_single_task -v

# キーワードマッチング（名前に"delete"を含むテスト）
pytest test_todo_list_comprehensive.py -k delete -v

# キーワード除外（"performance"を含まないテスト）
pytest test_todo_list_comprehensive.py -k "not performance" -v
```

### pytest - カバレッジレポート

```bash
# ターミナルに表示
pytest test_todo_list_comprehensive.py --cov=todo_list --cov-report=term

# カバーされていない行を表示
pytest test_todo_list_comprehensive.py --cov=todo_list --cov-report=term-missing

# HTMLレポート生成
pytest test_todo_list_comprehensive.py --cov=todo_list --cov-report=html
# → htmlcov/index.html が生成されます

# XMLレポート生成（CI/CD用）
pytest test_todo_list_comprehensive.py --cov=todo_list --cov-report=xml
```

### pytest - 並列実行

```bash
# pytest-xdist を使用した並列実行
pip install pytest-xdist

# 4プロセスで並列実行
pytest test_todo_list_comprehensive.py -n 4

# 自動でCPU数を検出
pytest test_todo_list_comprehensive.py -n auto
```

---

## 🎨 出力例

### 成功時の出力

```
================================ test session starts ================================
platform linux -- Python 3.9.7, pytest-7.4.0, pluggy-1.2.0
collected 52 items

test_todo_list_comprehensive.py::TestTodoListBasicFunctionality::test_init_creates_empty_list PASSED [  1%]
test_todo_list_comprehensive.py::TestTodoListBasicFunctionality::test_add_single_task PASSED [  3%]
test_todo_list_comprehensive.py::TestTodoListBasicFunctionality::test_add_multiple_tasks PASSED [  5%]
...
test_todo_list_comprehensive.py::TestTodoListErrorHandling::test_multiple_deletions_same_id PASSED [100%]

================================ 52 passed in 0.15s =================================
```

### カバレッジレポート例

```
---------- coverage: platform linux, python 3.9.7-final-0 -----------
Name            Stmts   Miss  Cover   Missing
---------------------------------------------
todo_list.py       45      2    95%   107-108
---------------------------------------------
TOTAL              45      2    95%
```

---

## 📝 テストカテゴリー別実行

### 1. 基本機能テストのみ

```bash
pytest test_todo_list_comprehensive.py::TestTodoListBasicFunctionality -v
```

**含まれるテスト**:
- 初期化
- タスク追加（単一・複数）
- タスク削除
- 一覧表示
- 完了マーク

### 2. エッジケーステストのみ

```bash
pytest test_todo_list_comprehensive.py::TestTodoListEdgeCases -v
```

**含まれるテスト**:
- 空文字列
- Unicode文字
- 長文タスク
- 特殊文字
- ID連続性

### 3. パフォーマンステストのみ

```bash
pytest test_todo_list_comprehensive.py::TestTodoListPerformance -v
```

**含まれるテスト**:
- 100タスク追加
- 1000タスク追加（<1秒）
- 大量データからの削除
- 大量データでの完了マーク

### 4. 統合テストのみ

```bash
pytest test_todo_list_comprehensive.py::TestTodoListIntegration -v
```

**含まれるテスト**:
- 典型的なワークフロー
- ライフサイクルテスト
- マルチセッションシミュレーション
- 空リスト操作

### 5. データ整合性テストのみ

```bash
pytest test_todo_list_comprehensive.py::TestTodoListDataIntegrity -v
```

**含まれるテスト**:
- IDのユニーク性
- IDの連続性
- タスク構造の正当性
- 削除時の他タスク保護

### 6. エラーハンドリングテストのみ

```bash
pytest test_todo_list_comprehensive.py::TestTodoListErrorHandling -v
```

**含まれるテスト**:
- 負のID操作
- ゼロID操作
- 重複削除

---

## 🔧 トラブルシューティング

### エラー: pytest not found

```bash
# pytestをインストール
pip install pytest

# または pip3 を使用
pip3 install pytest
```

### エラー: ModuleNotFoundError: No module named 'todo_list'

```bash
# プロジェクトルートで実行していることを確認
cd /home/ryu/projects/multi-ai-orchestrium

# または PYTHONPATH を設定
export PYTHONPATH=/home/ryu/projects/multi-ai-orchestrium:$PYTHONPATH
python3 -m pytest test_todo_list_comprehensive.py -v
```

### エラー: ImportError related to pytest

```bash
# pytest を再インストール
pip uninstall pytest pytest-cov
pip install pytest pytest-cov
```

### テストが実行されない

```bash
# テストファイルの構文チェック
python3 -m py_compile test_todo_list_comprehensive.py

# pytest のテスト収集を確認
pytest test_todo_list_comprehensive.py --collect-only
```

---

## 📈 CI/CD統合

### GitHub Actions

`.github/workflows/test.yml`:

```yaml
name: Todo List Tests

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    strategy:
      matrix:
        python-version: [3.8, 3.9, '3.10', '3.11']
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install pytest pytest-cov
    
    - name: Run tests with coverage
      run: |
        pytest test_todo_list_comprehensive.py \
          --cov=todo_list \
          --cov-report=xml \
          --cov-report=term-missing \
          -v
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
        flags: unittests
        name: codecov-umbrella
```

### GitLab CI

`.gitlab-ci.yml`:

```yaml
image: python:3.9

stages:
  - test

test:
  stage: test
  script:
    - pip install pytest pytest-cov
    - pytest test_todo_list_comprehensive.py 
        --cov=todo_list 
        --cov-report=term-missing 
        --cov-report=xml 
        -v
  coverage: '/TOTAL.*\s+(\d+%)$/'
  artifacts:
    reports:
      coverage_report:
        coverage_format: cobertura
        path: coverage.xml
```

---

## 🎯 推奨ワークフロー

### 開発中

```bash
# 高速フィードバックループ
pytest test_todo_list_comprehensive.py::TestTodoListBasicFunctionality -v

# 変更した部分に関連するテストのみ
pytest test_todo_list_comprehensive.py -k "add or delete" -v
```

### コミット前

```bash
# すべてのテストを実行
pytest test_todo_list_comprehensive.py -v

# カバレッジ確認
pytest test_todo_list_comprehensive.py --cov=todo_list --cov-report=term-missing
```

### リリース前

```bash
# 完全なテストスイート + カバレッジ + HTMLレポート
pytest test_todo_list_comprehensive.py \
  --cov=todo_list \
  --cov-report=html \
  --cov-report=term-missing \
  -v \
  --tb=short

# レポート確認
open htmlcov/index.html
```

---

## 📚 参考資料

### ドキュメント

- **QAレポート**: `TODO_LIST_QA_REPORT.md`
- **実装コード**: `todo_list.py`
- **メインテスト**: `test_todo_list_comprehensive.py`
- **手動テスト**: `run_todo_manual_tests.py`

### pytest公式ドキュメント

- [pytest公式サイト](https://pytest.org/)
- [pytestカバレッジ](https://pytest-cov.readthedocs.io/)

### プロジェクト内の関連ドキュメント

- TDD計画: `TODOLIST_TDD_PLAN.md`
- アーカイブテスト: `.archived/test_todo_*.py`

---

## ✅ チェックリスト

テスト実行前の確認事項:

- [ ] Python 3.7以上がインストールされている
- [ ] プロジェクトルートディレクトリにいる
- [ ] `todo_list.py` が存在する
- [ ] pytest がインストールされている（推奨）
- [ ] テストファイルが最新である

テスト実行後の確認事項:

- [ ] すべてのテストが成功した (52/52 passed)
- [ ] カバレッジが95%以上である
- [ ] 失敗したテストがある場合は原因を調査した
- [ ] パフォーマンステストが要件を満たしている（<1秒）

---

## 💡 ベストプラクティス

### テスト実行のヒント

1. **定期的に実行**: コミット前に必ずテストを実行
2. **カバレッジを確認**: 新機能追加時はカバレッジを維持
3. **失敗を放置しない**: 失敗したテストは即座に修正
4. **パフォーマンスを監視**: パフォーマンステストの結果を記録
5. **CI/CDで自動化**: プルリクエスト時に自動実行

### テストの追加方法

新しいテストを追加する場合:

1. 適切なテストクラスを選択（または新規作成）
2. テストメソッド名は `test_` で開始
3. docstringで何をテストしているか記述
4. assert文で期待値を明確に検証
5. 必要に応じてsetup/teardownを使用

---

**Last Updated**: 2025-12-01  
**Maintained by**: Cursor (QA Role)  
**Version**: 1.0
