# Multi-AI Orchestrium ベストプラクティス

**作成日**: 2025-12-01
**バージョン**: v4.0

このドキュメントは、Multi-AI Orchestriumを効果的に活用するためのベストプラクティスをまとめています。

---

## 目次

1. [ワークフロー選択](#ワークフロー選択)
2. [AI役割分担](#ai役割分担)
3. [タイムアウト設定](#タイムアウト設定)
4. [レビュー戦略](#レビュー戦略)
5. [Lite Mode活用](#lite-mode活用)
6. [エラーハンドリング](#エラーハンドリング)
7. [パフォーマンス最適化](#パフォーマンス最適化)
8. [セキュリティ](#セキュリティ)
9. [CodeRabbit統合](#coderabbit統合)

---

## ワークフロー選択

### タスクに応じたワークフロー

| タスクタイプ | 推奨ワークフロー | 所要時間 |
|------------|----------------|---------|
| 簡易プロトタイプ | `multi-ai-speed-prototype` | 2-4分 |
| 通常開発 | `multi-ai-full-orchestrate` | 5-8分 |
| 本番リリース | `multi-ai-enterprise-quality` | 15-20分 |
| 設計レビュー | `multi-ai-discuss-before` | 3-5分 |
| コードレビュー | `multi-ai-review-after` | 5-10分 |

### 推奨フロー

```bash
# 1. 実装前ディスカッション（推奨）
multi-ai-discuss-before "新機能の設計"

# 2. TDDサイクル
source scripts/tdd/tdd-multi-ai.sh
tdd-multi-ai-cycle "機能実装"

# 3. 自動ルーティングレビュー
bash scripts/review-dispatcher.sh
```

---

## AI役割分担

### 二大巨頭パターン

- **Claude CLI**: 戦略・アーキテクチャ分析（最高品質）
- **Cursor CLI**: マルチモデル対応・柔軟性（フォールバック）

### 3層アーキテクチャ

```
戦略層     → Claude, Gemini, Amp     → 設計・計画・PM
実装層     → Qwen, Droid             → 高速(37s) + 品質(180s)
統合層     → Codex, Cursor           → レビュー・統合
```

### 並列 vs 順次実行

**並列実行が適切な場合:**
- 独立したタスク（Qwen高速プロトタイプ + Droidエンタープライズ）
- 複数AIからの意見収集

**順次実行が適切な場合:**
- 依存関係があるタスク
- 前フェーズの出力を使用する場合

---

## タイムアウト設定

### 推奨タイムアウト値

| AI | 推奨値 | 用途 |
|----|-------|------|
| Claude | 300秒 | 戦略・設計 |
| Gemini | 300-600秒 | Web検索・セキュリティ |
| Amp | 600秒 | PM・ドキュメント |
| Qwen | 300秒 | 高速プロトタイプ |
| Droid | 900秒 | エンタープライズ品質 |
| Codex | 300秒 | コードレビュー |
| Cursor | 300-600秒 | IDE統合 |

### タイムアウト調整

```bash
# 環境変数で上書き可能
CLAUDE_MCP_TIMEOUT=600s ./bin/claude-wrapper.sh --prompt "複雑なタスク"

# YAMLで設定（推奨）
# config/multi-ai-profiles.yaml
phases:
  - ai: droid
    timeout: 1200  # 複雑なタスク用に延長
```

---

## レビュー戦略

### レビュータイプ選択

| 変更内容 | 推奨レビュー | コマンド |
|---------|------------|---------|
| セキュリティ関連 | security | `bash run review multi-ai --type security` |
| コード品質 | quality | `bash run review multi-ai --type quality` |
| 本番リリース | enterprise | `bash run review multi-ai --type enterprise` |
| 不明な場合 | dispatcher | `bash run review dispatcher` |

### 自動ルーティング活用

```bash
# Git diffを解析して最適なレビューを自動選択
bash run review dispatcher

# Dry-run（判定のみ確認）
bash run review dispatcher --dry-run
```

### 重要リリース時のQuad Review

```bash
# 4種類のレビューを統合実行（約30分）
multi-ai-quad-review "v2.0.0リリースレビュー"
```

---

## Lite Mode活用

### 段階的導入

1-3個のAIでも動作可能。全7AI不要で始められます。

```bash
# 現在の状態確認
bash run lite check

# モード確認
bash run lite mode
# → single(1) / basic(2-3) / standard(4-5) / full(6-7)

# 推奨AI確認
bash run lite recommend
```

### 最小構成の推奨

| 優先度 | AI | 理由 |
|-------|-----|------|
| 1 | Claude | 戦略・品質の中核 |
| 2 | Gemini | Web検索・セキュリティ |
| 3 | Qwen | 高速プロトタイプ |

---

## エラーハンドリング

### フォールバック機構

Primary AI失敗時に自動でFallback AIを試行:

| Primary | Fallback | 最終手段 |
|---------|----------|---------|
| Gemini | Claude Security | Cursor (gemini-3-pro) |
| Qwen | Codex | Cursor (composer-1) |
| Droid | Claude | Cursor (gpt-5.1-codex) |

### エラー時のリカバリ

```bash
# 特定のAIをスキップして実行
SKIP_AI="droid" multi-ai-full-orchestrate "タスク"

# Cursorモデルフォールバックを強制
FORCE_CURSOR_FALLBACK=true multi-ai-speed-prototype "タスク"
```

---

## パフォーマンス最適化

### 並列実行の活用

```yaml
# config/multi-ai-profiles.yaml
phases:
  - name: "並列実装"
    parallel:
      - {ai: qwen, timeout: 300}   # 37秒で完了
      - {ai: droid, timeout: 900}  # 180秒で完了
    # 両方の結果を待機し、Codexで統合
```

### キャッシュ活用

```bash
# YAML設定キャッシュの有効化（デフォルト有効）
export ENABLE_YAML_CACHE=true

# キャッシュベンチマーク
bash scripts/benchmark-yaml-caching.sh
```

### Git Worktrees統合

ファイル競合なしの完全並列実行:

```bash
export ENABLE_WORKTREES=true
multi-ai-full-orchestrate "機能実装"
```

---

## セキュリティ

### 入力検証

すべてのユーザー入力は`sanitize.sh`で検証:

```bash
# 安全な入力処理
source scripts/lib/sanitize.sh
sanitized=$(sanitize_input_strict "$user_input")
```

### 機密情報の保護

```bash
# .envファイルはコミットしない
# credentials.jsonはレビュー対象外

# レビュー時の警告
bash scripts/review-dispatcher.sh
# → 機密ファイルが含まれる場合は警告表示
```

### sourceコマンドの最小化

```bash
# 推奨: bash サブシェル実行
bash run orchestrate "タスク"

# 非推奨: source による関数読み込み
# source scripts/orchestrate/orchestrate-multi-ai.sh  # 避ける
```

---

## 推奨ワークフロー例

### 新機能開発

```bash
# 1. 設計ディスカッション
multi-ai-discuss-before "ユーザー認証機能の設計"

# 2. TDD開発
source scripts/tdd/tdd-multi-ai.sh
tdd-multi-ai-cycle "ユーザー認証"

# 3. レビュー
bash run review dispatcher

# 4. コミット
git add . && git commit -m "feat: Add user authentication"
```

### 本番リリース

```bash
# 1. エンタープライズ品質チェック
multi-ai-enterprise-quality "v2.0.0リリース準備"

# 2. Quad Review
multi-ai-quad-review "v2.0.0最終確認"

# 3. セキュリティ特化レビュー
bash run review multi-ai --type security

# 4. リリース
git tag v2.0.0 && git push --tags
```

### 緊急バグ修正

```bash
# 1. 高速プロトタイプで修正
multi-ai-speed-prototype "クリティカルバグ修正"

# 2. 高速レビュー
bash run review multi-ai --profile fast

# 3. 即座にデプロイ
```

---

## アンチパターン

### 避けるべき実践

1. **タイムアウトなしの長時間実行**
   - 常にタイムアウトを設定

2. **単一AIへの過度な依存**
   - フォールバック機構を活用

3. **レビューなしのマージ**
   - 最低限`review-dispatcher.sh`を実行

4. **YAML設定のハードコーディング**
   - `config/multi-ai-profiles.yaml`で管理

5. **ログ出力の無視**
   - `logs/`ディレクトリを定期確認

---

## CodeRabbit統合

Multi-AI OrchestiumはCodeRabbitと2つの経路で連携します。

### デュアルレビューアーキテクチャ

```
┌─────────────────────────────────────────────────────┐
│                   開発フロー                         │
├─────────────────────────────────────────────────────┤
│                                                     │
│   ローカル開発                 GitHub PR            │
│       │                           │                │
│       ▼                           ▼                │
│  ┌─────────────┐          ┌─────────────┐         │
│  │ Quad Review │          │ CodeRabbit  │         │
│  │    (CLI)    │          │   (自動)     │         │
│  │ タイムアウト:│          │ .coderabbit │         │
│  │   900秒     │          │   .yaml     │         │
│  └─────────────┘          └─────────────┘         │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 1. ローカルレビュー（CLI）

```bash
# Quad Review（CodeRabbit + Codex + Security + Quality）
multi-ai-quad-review "v2.0.0リリースレビュー"

# CodeRabbit単独レビュー
bash scripts/coderabbit-review.sh --commit abc123
```

### 2. GitHub PR自動レビュー

プロジェクトに`.coderabbit.yaml`を配置するとPRへの自動レビューが有効になります。

```bash
# テンプレートをコピー
cp examples/coderabbit.yaml.example .coderabbit.yaml

# プロジェクトに合わせてカスタマイズ
vim .coderabbit.yaml
```

### 設定例（.coderabbit.yaml）

```yaml
# yaml-language-server: $schema=https://coderabbit.ai/integrations/schema.v2.json
language: ja

reviews:
  auto_review:
    enabled: true
    drafts: false
  profile: assertive
  high_level_summary: true

  path_filters:
    - "!scratch/**"
    - "!logs/**"
    - "!node_modules/**"

  path_instructions:
    - path: "**/*.sh"
      instructions: |
        - set -euo pipefail の使用確認
        - 入力検証の確認
        - タイムアウト設定の妥当性

tools:
  shellcheck:
    enabled: true
  gitleaks:
    enabled: true
```

### メリット

| 観点 | ローカル（CLI） | GitHub（自動） |
|------|---------------|---------------|
| タイミング | コミット前/後 | PR作成時 |
| 統合 | Quad Reviewの一部 | 単独動作 |
| フィードバック | ターミナル出力 | PRコメント |
| チーム共有 | ログファイル | GitHub上で可視化 |

---

## 関連ドキュメント

- [README.md](../README.md) - プロジェクト概要
- [CLAUDE.md](../CLAUDE.md) - Claude Code向けガイド
- [CONTRIBUTING.md](../CONTRIBUTING.md) - 貢献ガイドライン
- [REVIEW_SYSTEM_GUIDE.md](REVIEW_SYSTEM_GUIDE.md) - レビューシステム詳細
- [MIGRATION_V3_TO_V4.md](MIGRATION_V3_TO_V4.md) - v4.0移行ガイド

---

**最終更新**: 2025-12-01
