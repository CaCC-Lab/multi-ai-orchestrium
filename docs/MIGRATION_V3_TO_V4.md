# Multi-AI Orchestrium v3.x → v4.0 マイグレーションガイド

**Version**: 1.0
**Last Updated**: 2025-11-30
**Status**: Production Ready

---

## 📋 概要

v4.0は、プロジェクト構造を3層アーキテクチャに刷新した大型アップデートです。
このガイドでは、v3.x から v4.0 への移行手順を説明します。

**主な変更点:**
- ディレクトリ構造の全面刷新（3層アーキテクチャ）
- ログシステムの統合（日付優先構造）
- フィーチャーフラグによる段階的移行サポート

---

## 🔄 ディレクトリ構造の変更

### パスマッピング一覧

| レガシー（v3.x） | 新構造（v4.0） | 説明 |
|-----------------|---------------|------|
| `bin/` | `cli/` | CLIレイヤー |
| `bin/*-wrapper.sh` | `cli/wrappers/*-wrapper.sh` | AIラッパー |
| `bin/common-wrapper-lib.sh` | `cli/libs/common-wrapper-lib.sh` | 共通ライブラリ |
| `bin/vibe-logger-lib.sh` | `cli/libs/vibe-logger-lib.sh` | VibeLogger |
| `scripts/` | `engine/` | エンジンレイヤー |
| `scripts/orchestrate/` | `engine/orchestration/` | オーケストレーション |
| `scripts/orchestrate/lib/` | `engine/orchestration/libs/` | オーケストレーション共通 |
| `scripts/review/` | `engine/review/runners/` | 3コアレビュー |
| `scripts/*-review.sh` | `engine/review/ai-specific/` | AI個別レビュー |
| `scripts/review/lib/review-adapters/` | `engine/review/adapters/` | AI特性別アダプター |
| `scripts/review/lib/` | `engine/review/libs/` | レビュー共通 |
| `scripts/review-dispatcher.sh` | `engine/review/dispatcher.sh` | 自動ルーティング |
| `scripts/tdd/` | `engine/tdd/` | TDDエンジン |
| `scripts/lib/` | `engine/libs/` | エンジン共通 |
| `src/` | `platform/` | プラットフォームレイヤー |
| `logs/` | `data/logs/` | ログデータ |
| `logs/*-reviews/` | `data/logs/reviews/{YYYYMMDD}/{ai}/` | 日付優先ログ |

---

## 🚀 移行手順

### ステップ1: バックアップ作成

```bash
# 現在の状態をタグ付け
git tag -a v3.2-backup -m "Backup before v4.0 migration"
git push origin v3.2-backup
```

### ステップ2: v4.0にアップデート

```bash
# リポジトリを最新化
git pull origin main

# 必要に応じてリモートから特定タグを取得
git fetch --tags
git checkout v4.0.0
```

### ステップ3: フィーチャーフラグで段階的移行

v4.0はフィーチャーフラグにより、レガシーモードと新構造モードを切り替えられます。

```bash
# デフォルト: レガシーモード（全フラグ off）
# 新ログ構造を試す
export ENABLE_NEW_LOG_STRUCTURE=true

# 新CLI層を試す（準備中）
export ENABLE_NEW_CLI_LAYER=true

# 新エンジン層を試す（準備中）
export ENABLE_NEW_ENGINE_LAYER=true
```

### ステップ4: 動作確認

```bash
# 構文チェック
find engine/ -name "*.sh" -exec bash -n {} \; 2>&1 | head -20

# オーケストレーターのロード確認
source scripts/orchestrate/orchestrate-multi-ai.sh
echo "Legacy orchestrator loaded: $?"

# 新オーケストレーターのロード確認
source engine/orchestration/orchestrate.sh
echo "New orchestrator loaded: $?"
```

### ステップ5: 完全移行（オプション）

すべてのフィーチャーフラグを有効化し、新構造のみを使用:

```bash
# .bashrc または .zshrc に追加
export ENABLE_NEW_LOG_STRUCTURE=true
export ENABLE_NEW_CLI_LAYER=true
export ENABLE_NEW_ENGINE_LAYER=true
```

---

## ⚠️ 互換性に関する注意

### 後方互換性

- レガシーパス（`bin/`, `scripts/`, `logs/`）は **v5.0まで** 互換性シムで動作
- 既存のスクリプトやエイリアスはそのまま使用可能
- 互換性シムはv5.0で削除予定

### 非推奨警告

以下のパスを直接参照しているスクリプトは更新を推奨:

```bash
# 非推奨
source bin/claude-wrapper.sh
source scripts/orchestrate/orchestrate-multi-ai.sh

# 推奨（v4.0以降）
source cli/wrappers/claude-wrapper.sh
source engine/orchestration/orchestrate.sh
```

---

## 📝 スクリプト更新例

### オーケストレーションスクリプトの更新

**v3.x（レガシー）:**
```bash
#!/usr/bin/env bash
source scripts/orchestrate/orchestrate-multi-ai.sh
multi-ai-full-orchestrate "タスク"
```

**v4.0（新構造）:**
```bash
#!/usr/bin/env bash
# フィーチャーフラグチェック
if [[ "${ENABLE_NEW_ENGINE_LAYER:-false}" == "true" ]]; then
    source engine/orchestration/orchestrate.sh
else
    source scripts/orchestrate/orchestrate-multi-ai.sh
fi
multi-ai-full-orchestrate "タスク"
```

### レビュースクリプトの更新

**v3.x（レガシー）:**
```bash
bash scripts/gemini-review.sh --commit HEAD
```

**v4.0（新構造）:**
```bash
# レガシーモード（デフォルト）
bash scripts/gemini-review.sh --commit HEAD

# 新構造モード
bash engine/review/ai-specific/gemini-review.sh --commit HEAD
```

---

## 🔧 トラブルシューティング

### 問題: スクリプトが見つからない

```
Error: source: scripts/orchestrate/lib/multi-ai-core.sh: No such file or directory
```

**解決策:**
```bash
# engine/ 内のスクリプトはパスが変更されています
# 正しいパス
source engine/orchestration/libs/core.sh
```

### 問題: ログディレクトリが見つからない

```
Error: Directory logs/gemini-reviews/ does not exist
```

**解決策:**
```bash
# 新ログ構造を無効化（レガシーモードに戻す）
unset ENABLE_NEW_LOG_STRUCTURE

# または新ログディレクトリを作成
mkdir -p data/logs/reviews/$(date +%Y%m%d)/{claude,gemini,qwen,cursor,amp,droid,codex,coderabbit,multi-ai}
```

### 問題: フィーチャーフラグが反映されない

```bash
# キャッシュをクリア
unset _FEATURE_FLAGS_CACHE
declare -gA _FEATURE_FLAGS_CACHE

# 再読み込み
source scripts/lib/feature-flags.sh
_load_feature_flags

# 確認
echo "ENABLE_NEW_LOG_STRUCTURE: ${ENABLE_NEW_LOG_STRUCTURE:-false}"
```

---

## 🔙 ロールバック手順

移行に問題がある場合:

```bash
# バックアップタグに戻す
git checkout v3.2-backup

# または
git checkout v3.2-pre-refactor

# フィーチャーフラグをリセット
unset ENABLE_NEW_LOG_STRUCTURE
unset ENABLE_NEW_CLI_LAYER
unset ENABLE_NEW_ENGINE_LAYER
```

---

## 📚 関連ドキュメント

- [REFACTORING_UNIFIED_PLAN_V5.md](REFACTORING_UNIFIED_PLAN_V5.md) - 統合リファクタリング計画
- [REVIEW_ARCHITECTURE.md](REVIEW_ARCHITECTURE.md) - レビューシステムアーキテクチャ
- [REVIEW_SYSTEM_GUIDE.md](REVIEW_SYSTEM_GUIDE.md) - レビューシステムユーザーガイド

---

**Version**: v4.0 | **Migration Guide Version**: 1.0 | **Last Updated**: 2025-11-30
