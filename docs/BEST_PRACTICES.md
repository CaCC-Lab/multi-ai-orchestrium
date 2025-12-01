# Multi-AI Orchestrium ベストプラクティス

**作成日**: 2025-12-01
**バージョン**: v4.0

このドキュメントは、Multi-AI Orchestriumを効果的に活用するためのベストプラクティスをまとめています。

> **初めての方へ**: プロジェクトへの導入方法は [導入ガイド (INSTALLATION_GUIDE.md)](INSTALLATION_GUIDE.md) を参照してください。Git Submodule、Subtree、直接コピーの各方式を詳しく解説しています。

---

## 目次

0. [ベストコンビネーション](#ベストコンビネーション) ★推奨
1. [ワークフロー選択](#ワークフロー選択)
2. [AI役割分担](#ai役割分担)
3. [タイムアウト設定](#タイムアウト設定)
4. [レビュー戦略](#レビュー戦略)
5. [Lite Mode活用](#lite-mode活用)
6. [エラーハンドリング](#エラーハンドリング)
7. [パフォーマンス最適化](#パフォーマンス最適化)
8. [セキュリティ](#セキュリティ)
9. [TDD（テスト駆動開発）](#tddテスト駆動開発)
10. [ChatDev開発](#chatdev開発)
11. [Chain-of-Agents（CoA）](#chain-of-agentscoa)
12. [AsyncThink](#asyncthink)
13. [CodeRabbit統合](#coderabbit統合)

---

## ベストコンビネーション

機能を組み合わせることで、単体使用を超える相乗効果が得られます。

### コンビネーション一覧

| パターン名 | 組み合わせ | 効果 | 所要時間 |
|-----------|-----------|------|----------|
| 🚀 Ultimate Pipeline | ChatDev + TDD + Review + CoA | 設計から品質保証まで完全自動化 | 60-90分 |
| ⚡ Turbo Parallel | Git Worktrees + orchestrate + AsyncThink | ファイル競合なし並列バックグラウンド処理 | 10-15分 |
| 🎯 Quality Max | TDD + Quad Review + CodeRabbit | テスト駆動 + 多層レビュー | 30-45分 |
| 🌱 Starter Combo | Lite Mode + TDD + Review | 1-3 AIで始める品質保証開発 | 15-25分 |
| 📊 Deep Analysis | CoA + Review + CodeRabbit | 大規模コードベースの徹底解析 | 20-30分 |

---

### 🚀 Pattern 1: Ultimate Pipeline（最強パイプライン）

**組み合わせ**: ChatDev + TDD + Review + CoA

設計から実装、テスト、レビュー、最終分析まで一気通貫で実行する究極のパイプライン。

```
┌─────────────────────────────────────────────────────────────────┐
│                    Ultimate Pipeline                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Phase 1: ChatDev設計（20分）                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ CEO(Claude) → CTO(Gemini) → Design Document             │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                      │
│                          ▼                                      │
│  Phase 2: TDD実装（25分）                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ RED → GREEN → REFACTOR (Qwen + Droid並列)               │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                      │
│                          ▼                                      │
│  Phase 3: Quad Review（20分）                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Security + Quality + CodeRabbit + Codex 並列            │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                      │
│                          ▼                                      │
│  Phase 4: CoA最終分析（15分）                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Workers(並列) → Manager(統合) → Final Report            │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**実行コマンド**:

```bash
#!/bin/bash
# ultimate-pipeline.sh

set -euo pipefail
PROJECT="$1"

echo "=== Phase 1: ChatDev設計 ==="
multi-ai-chatdev-develop "$PROJECT - 設計フェーズ"

echo "=== Phase 2: TDD実装 ==="
export TDD_PROFILE=quality_first
tdd-multi-ai-cycle "$PROJECT"

echo "=== Phase 3: Quad Review ==="
multi-ai-quad-review "$PROJECT - 実装レビュー"

echo "=== Phase 4: CoA最終分析 ==="
multi-ai-coa-analyze "$(cat logs/latest-implementation.md)"

echo "✅ Ultimate Pipeline完了"
```

**推奨シナリオ**: 新規プロダクト開発、重要機能のフルスクラッチ実装

---

### ⚡ Pattern 2: Turbo Parallel（超並列処理）

**組み合わせ**: Git Worktrees + orchestrate + AsyncThink

7AIが独立したワークツリーでバックグラウンド並列実行。ファイル競合ゼロ。

```
┌─────────────────────────────────────────────────────────────────┐
│                     Turbo Parallel                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Main Repository                                                │
│       │                                                         │
│       ├── worktrees/claude/   ← Claude独立作業                 │
│       ├── worktrees/gemini/   ← Gemini独立作業                 │
│       ├── worktrees/qwen/     ← Qwen独立作業                   │
│       ├── worktrees/droid/    ← Droid独立作業                  │
│       ├── worktrees/codex/    ← Codex独立作業                  │
│       ├── worktrees/cursor/   ← Cursor独立作業                 │
│       └── worktrees/amp/      ← Amp独立作業                    │
│                                                                 │
│  AsyncThink: バックグラウンドで進捗監視 & 結果収集             │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**実行コマンド**:

```bash
# Git Worktrees有効化
export ENABLE_WORKTREES=true

# AsyncThinkでバックグラウンド投入
asyncthink-integration.sh submit-spec \
    --spec feature-spec.md \
    --async-mode local \
    --priority high

# オーケストレーション実行（バックグラウンド）
multi-ai-full-orchestrate "大規模機能実装" &
JOB_PID=$!

# 進捗監視
asyncthink-integration.sh status "$JOB_ID"

# 完了待機（最大15分）
asyncthink-integration.sh wait "$JOB_ID" --timeout 900
```

**推奨シナリオ**: 大規模リファクタリング、複数ファイル同時変更、CI/CDパイプライン

---

### 🎯 Pattern 3: Quality Max（品質最大化）

**組み合わせ**: TDD + Quad Review + CodeRabbit

テスト駆動 + ローカルQuadレビュー + GitHub PR自動レビューの三重保証。

```
┌─────────────────────────────────────────────────────────────────┐
│                      Quality Max                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Layer 1: TDD品質保証                                          │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ テストファースト → 実装 → リファクタリング              │   │
│  │ カバレッジ目標: 80%以上                                 │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                      │
│                          ▼                                      │
│  Layer 2: Quad Review（ローカル）                              │
│  ┌───────────┬───────────┬───────────┬───────────┐            │
│  │ Security  │ Quality   │ CodeRabbit│ Codex     │            │
│  │ (Gemini)  │ (Qwen)    │ (CLI)     │ (Review)  │            │
│  └───────────┴───────────┴───────────┴───────────┘            │
│                          │                                      │
│                          ▼                                      │
│  Layer 3: CodeRabbit（GitHub PR）                              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ 自動PRコメント + チーム可視化 + 継続的フィードバック    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**実行コマンド**:

```bash
# Layer 1: TDD
export TDD_PROFILE=quality_first
tdd-multi-ai-cycle "セキュリティ機能"

# Layer 2: Quad Review
multi-ai-quad-review "セキュリティ機能レビュー"

# Layer 3: PRを作成してCodeRabbit自動レビュー発動
git checkout -b feature/security-feature
git add . && git commit -m "feat: Add security feature"
git push -u origin feature/security-feature
gh pr create --title "Security Feature" --body "..."
# → .coderabbit.yaml により自動レビュー開始
```

**推奨シナリオ**: セキュリティクリティカルな機能、本番リリース前、規制対応

---

### 🌱 Pattern 4: Starter Combo（スターターコンボ）

**組み合わせ**: Lite Mode + TDD + Review

1-3個のAIでも品質の高い開発を実現するライトウェイトパターン。

```
┌─────────────────────────────────────────────────────────────────┐
│                     Starter Combo                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  利用可能AI数に応じた自動最適化                                │
│                                                                 │
│  Single (1 AI):  Claude → TDD-lite → Self-review              │
│  Basic (2-3 AI): Claude + Gemini → TDD → Cross-review         │
│  Standard (4-5): + Qwen/Droid → Full TDD → Multi-review       │
│                                                                 │
│  自動フォールバック: 不足AIは利用可能AIで代替                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**実行コマンド**:

```bash
# 現在の環境確認
bash run lite check
bash run lite mode  # → single / basic / standard / full

# Lite Modeでオーケストレーション
bash run lite orchestrate "新機能実装"

# TDD実行（利用可能AIで自動調整）
export TDD_PROFILE=balanced
tdd-multi-ai-cycle "機能"

# 自動ルーティングレビュー
bash run review dispatcher
```

**推奨シナリオ**: 個人開発、学習目的、環境構築中、コスト最適化

---

### 📊 Pattern 5: Deep Analysis（深層分析）

**組み合わせ**: CoA + Review + CodeRabbit

大規模コードベースを複数視点で徹底分析。

```
┌─────────────────────────────────────────────────────────────────┐
│                     Deep Analysis                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Target: 大規模コードベース / レガシーシステム                 │
│                                                                 │
│  Step 1: CoA並列分析                                           │
│  ┌───────────┬───────────┬───────────┐                        │
│  │ Worker 1  │ Worker 2  │ Worker 3  │                        │
│  │ アーキ分析│ セキュリティ│ パフォーマンス│                    │
│  └─────┬─────┴─────┬─────┴─────┬─────┘                        │
│        └───────────┼───────────┘                               │
│                    ▼                                            │
│              Manager統合                                        │
│                    │                                            │
│                    ▼                                            │
│  Step 2: 多層レビュー                                          │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Security Review → Quality Review → Enterprise Review    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                    │                                            │
│                    ▼                                            │
│  Step 3: CodeRabbit継続監視                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ PRごとの自動レビュー → 技術的負債トラッキング           │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**実行コマンド**:

```bash
# Step 1: CoA分析
multi-ai-coa-analyze "$(find src -name '*.ts' | head -50 | xargs cat)"

# Step 2: 多層レビュー
bash run review multi-ai --type all

# Step 3: CodeRabbit設定確認
cat .coderabbit.yaml
# PRを作成すると自動的に継続監視開始
```

**推奨シナリオ**: レガシー移行、技術的負債評価、アーキテクチャ監査

---

### 組み合わせ選択ガイド

```
                    ┌─────────────────┐
                    │ 何を重視する？  │
                    └────────┬────────┘
                             │
           ┌─────────────────┼─────────────────┐
           │                 │                 │
           ▼                 ▼                 ▼
    ┌──────────┐      ┌──────────┐      ┌──────────┐
    │ 品質重視 │      │ 速度重視 │      │ コスト重視│
    └────┬─────┘      └────┬─────┘      └────┬─────┘
         │                 │                 │
         ▼                 ▼                 ▼
  ┌────────────┐    ┌────────────┐    ┌────────────┐
  │Quality Max │    │Turbo       │    │Starter     │
  │または       │    │Parallel    │    │Combo       │
  │Ultimate    │    │            │    │            │
  │Pipeline    │    │            │    │            │
  └────────────┘    └────────────┘    └────────────┘
```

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

## TDD（テスト駆動開発）

Multi-AI Orchestriumは7AIを活用したTDDワークフローを提供します。

### TDDサイクル

```
┌─────────────────────────────────────────────────────┐
│                  TDDサイクル                        │
├─────────────────────────────────────────────────────┤
│                                                     │
│   PLAN → RED → GREEN → REFACTOR → REVIEW          │
│    Amp   Claude  Qwen    Droid     Codex           │
│          Gemini                    Cursor          │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 利用可能なプロファイル

| プロファイル | 特徴 | 所要時間 |
|------------|------|----------|
| `classic_cycle` | 伝統的TDD | 15-20分 |
| `speed_first` | Qwen中心の高速TDD | 10-12分 |
| `quality_first` | Droid中心の高品質TDD | 20-25分 |
| `balanced` | バランス型（デフォルト） | 15-19分 |
| `six_phases` | 6フェーズ完全TDD | 25-30分 |

### 基本コマンド

```bash
# プロファイル設定
export TDD_PROFILE=balanced

# TDDサイクル実行
bash run tdd tdd-multi-ai-cycle "認証機能"

# 高速TDD（一時停止なし）
bash run tdd tdd-multi-ai-fast "シンプルな機能"

# 個別フェーズ実行
tdd-multi-ai-plan "機能"      # Phase 0: 計画
tdd-multi-ai-red "機能"       # Phase 1: 失敗するテスト
tdd-multi-ai-green "テスト"   # Phase 2: テストを通す
tdd-multi-ai-refactor "コード" # Phase 3: リファクタリング
tdd-multi-ai-review "実装"    # Phase 4: レビュー
```

### ペアプログラミング

```bash
# ドライバーモード（Qwen + Droid）
pair-multi-ai-driver "タスク"

# ナビゲーターモード（Gemini + Amp）
pair-multi-ai-navigator "コード"
```

---

## ChatDev開発

ChatDevパターンは、AIに役割（ロール）を割り当てて階層的に開発を進める手法です。

### ロール階層

```
┌─────────────────────────────────────────────────────┐
│                 ChatDev ロール階層                   │
├─────────────────────────────────────────────────────┤
│                                                     │
│   CEO (Claude)                                      │
│     └── CTO (Gemini)                               │
│           └── Programmers (Qwen + Droid 並列)       │
│                 └── Reviewer (Codex)               │
│                       └── Tester (Cursor)          │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 使用方法

```bash
# ChatDev開発ワークフロー実行
multi-ai-chatdev-develop "Eコマースサイト"

# YAML設定での役割定義
# config/multi-ai-profiles.yaml
```

### 各ロールの責務

| ロール | AI | 責務 |
|--------|-----|------|
| CEO | Claude | 戦略決定、最終承認 |
| CTO | Gemini | 技術選定、アーキテクチャ |
| Programmers | Qwen, Droid | コード実装（並列） |
| Reviewer | Codex | コードレビュー、品質保証 |
| Tester | Cursor | テスト実行、統合確認 |

### 推奨シナリオ

- 新規プロジェクトの立ち上げ
- 複雑なシステムの設計・実装
- チーム開発のシミュレーション

---

## Chain-of-Agents（CoA）

CoAは長文ドキュメントや複雑な分析を「分割統治」で処理するパターンです。

### アーキテクチャ

```
┌─────────────────────────────────────────────────────┐
│               Chain-of-Agents (CoA)                 │
├─────────────────────────────────────────────────────┤
│                                                     │
│   Document                                          │
│      │                                              │
│      ▼                                              │
│   ┌──────────┬──────────┬──────────┐               │
│   │ Worker 1 │ Worker 2 │ Worker 3 │  並列分析     │
│   │ (Qwen)   │ (Droid)  │ (Cursor) │               │
│   └────┬─────┴────┬─────┴────┬─────┘               │
│        │          │          │                      │
│        └──────────┼──────────┘                      │
│                   ▼                                 │
│             Manager (Claude)     統合・要約         │
│                   │                                 │
│                   ▼                                 │
│            Final Analysis                           │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 計算複雑度

- **従来**: O(n²) - 全AI間で直接通信
- **CoA**: O(nk) - Manager経由で効率化

### 使用方法

```bash
# CoA分析実行
multi-ai-coa-analyze "大規模技術ドキュメント"

# 長文レポート分析
multi-ai-coa-analyze "$(cat docs/ARCHITECTURE.md)"
```

### 推奨シナリオ

- 大規模ドキュメントの分析（100KB以上）
- 複数視点からの包括的評価
- レガシーコードベースの理解

---

## AsyncThink

AsyncThinkはバックグラウンドオーケストレーションと進捗監視を提供する非同期処理フレームワークです。

### 概要

```
┌─────────────────────────────────────────────────────┐
│                   AsyncThink                        │
├─────────────────────────────────────────────────────┤
│                                                     │
│   submit-spec → Job Queue → Background Execution    │
│                     │                               │
│                     ▼                               │
│              Progress Monitoring                    │
│                     │                               │
│                     ▼                               │
│               Result Collection                     │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 主要コマンド

```bash
# ジョブ投入
asyncthink-integration.sh submit-spec --spec spec.md --priority high

# ステータス確認
asyncthink-integration.sh status <job_id>

# ジョブ一覧
asyncthink-integration.sh list

# ログ確認
asyncthink-integration.sh logs <job_id> --tail 50

# 完了待機
asyncthink-integration.sh wait <job_id> --timeout 900

# キャンセル
asyncthink-integration.sh cancel <job_id>
```

### JOIN待機ポリシー

| ポリシー | 説明 | ユースケース |
|---------|------|-------------|
| `eager` | 全ワーカー完了を待機 | 品質重視 |
| `lazy` | 最初の成功で続行 | 速度重視 |
| `hybrid` | タイムアウト付き待機（デフォルト） | バランス |

```bash
# ポリシー設定
export JOIN_POLICY=hybrid
```

### ストレージ構造

```
logs/asyncthink/
├── jobs/          # ジョブメタデータ（JSON）
├── logs/          # 実行ログ
└── tmp/           # 一時ファイル
```

### 推奨シナリオ

- 長時間実行タスクのバックグラウンド処理
- 複数AIの非同期協調
- CI/CDパイプラインへの統合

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
