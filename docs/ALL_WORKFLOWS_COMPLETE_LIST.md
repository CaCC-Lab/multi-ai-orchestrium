# プロジェクト全体のワークフロー完全リスト

**作成日時**: 2025-11-19 07:55
**更新日時**: 2025-11-30 (v4.0 3層アーキテクチャ対応)
**確認対象**: プロジェクト全体のすべてのワークフロー
**ステータス**: ✅ **完全リスト作成完了（v4.0対応済み）**

---

## 🆕 v4.0 3層アーキテクチャ パスマッピング

| レガシーパス（v3.x） | 新パス（v4.0） |
|---------------------|----------------|
| `scripts/orchestrate/` | `engine/orchestration/` |
| `scripts/orchestrate/lib/workflows-*.sh` | `engine/orchestration/workflows/*.sh` |
| `scripts/tdd/` | `engine/tdd/` |
| `scripts/*-review.sh` | `engine/review/ai-specific/*-review.sh` |
| `scripts/review/` | `engine/review/runners/` |
| `scripts/review-dispatcher.sh` | `engine/review/dispatcher.sh` |
| `bin/*-wrapper.sh` | `cli/wrappers/*-wrapper.sh` |

**フィーチャーフラグ**:
```bash
export ENABLE_NEW_ENGINE_LAYER=true  # 新エンジン層有効化
```

---

## 📊 ワークフロー総数

**合計**: **24+ワークフロー関数**

---

## 🔍 ワークフロー一覧（カテゴリ別）

### 1. コアワークフロー（9関数）

| # | ワークフロー名 | 関数名 | 説明 | 所要時間 |
|---|--------------|--------|------|---------|
| 1 | バランス型ワークフロー | `multi-ai-full-orchestrate` | 全AI活用（速度と品質の両立） | 5-8分 |
| 2 | 高速プロトタイプ | `multi-ai-speed-prototype` | Qwen主体の超高速開発 | 2-4分 |
| 3 | エンタープライズ品質 | `multi-ai-enterprise-quality` | Droid主体の徹底品質管理 | 15-20分 |
| 4 | ハイブリッド開発 | `multi-ai-hybrid-development` | 適応型開発（推奨） | 5-15分 |
| 5 | 合意形成レビュー | `multi-ai-consensus-review` | 7AI合意形成レビュー | 10分 |
| 6 | ChatDev開発 | `multi-ai-chatdev-develop` | ロールベース開発サイクル | 10-15分 |
| 7 | 協調計画 | `multi-ai-collaborative-planning` | 7AI協調実装計画書生成 | ~45分 |
| 8 | 協調テスト | `multi-ai-collaborative-testing` | 7AI協調テストコード生成 | ~70分 |
| 9 | Simple Fork-Join | `multi-ai-simple-fork-join` | 基本Fork-Joinパターン | 5-10分 |

**実装ファイル**:
- v4.0: `engine/orchestration/workflows/core.sh`
- レガシー: `scripts/orchestrate/lib/workflows-core.sh`

---

### 2. ディスカッションワークフロー（2関数）

| # | ワークフロー名 | 関数名 | 説明 | 所要時間 |
|---|--------------|--------|------|---------|
| 10 | 実装前ディスカッション | `multi-ai-discuss-before` | 実装前の多角的議論 | ~10分 |
| 11 | 実装後レビュー | `multi-ai-review-after` | 実装後の包括的レビュー | ~10分 |

**実装ファイル**:
- v4.0: `engine/orchestration/workflows/discussion.sh`
- レガシー: `scripts/orchestrate/lib/workflows-discussion.sh`

---

### 3. Chain-of-Agents（CoA）ワークフロー（1関数）

| # | ワークフロー名 | 関数名 | 説明 | 所要時間 |
|---|--------------|--------|------|---------|
| 12 | CoA分析 | `multi-ai-coa-analyze` | 長文ドキュメント・複雑トピックの分割統治解析 | 10-15分 |

**実装ファイル**:
- v4.0: `engine/orchestration/workflows/coa.sh`
- レガシー: `scripts/orchestrate/lib/workflows-coa.sh`

---

### 4. レビューワークフロー（5関数）

| # | ワークフロー名 | 関数名 | 説明 | 所要時間 |
|---|--------------|--------|------|---------|
| 13 | Quad Review | `multi-ai-quad-review` | 4自動レビュー + 6AI協調分析 | ~30分 |
| 14 | Code Review | `multi-ai-code-review` | Codexコードレビュー | 10分 |
| 15 | CodeRabbit Review | `multi-ai-coderabbit-review` | CodeRabbit自動レビュー | 15分 |
| 16 | Full Review | `multi-ai-full-review` | 包括的コードレビュー | 15-20分 |
| 17 | Dual Review | `multi-ai-dual-review` | Codex + CodeRabbit統合レビュー | ~15分 |

**実装ファイル**:
- v4.0: `engine/orchestration/workflows/review-quad.sh` (Quad Review)
- v4.0: `engine/orchestration/workflows/review.sh` (その他4関数)
- レガシー: `scripts/orchestrate/lib/workflows-review-quad.sh`
- レガシー: `scripts/orchestrate/lib/workflows-review.sh`

---

### 5. TDDワークフロー（8関数）

| # | ワークフロー名 | 関数名 | 説明 | 所要時間 |
|---|--------------|--------|------|---------|
| 18 | TDDサイクル | `tdd-multi-ai-cycle` | インタラクティブTDDサイクル | 7-10分 |
| 19 | TDD高速サイクル | `tdd-multi-ai-fast` | 高速TDDサイクル（一時停止なし） | 5-7分 |
| 20 | TDD計画 | `tdd-multi-ai-plan` | Phase 0: 計画 | 5分 |
| 21 | TDD Red | `tdd-multi-ai-red` | Phase 1: 失敗するテスト作成 | 5-10分 |
| 22 | TDD Green | `tdd-multi-ai-green` | Phase 2: テストを通す | 5分 |
| 23 | TDD Refactor | `tdd-multi-ai-refactor` | Phase 3: 最適化 | 5分 |
| 24 | TDD Review | `tdd-multi-ai-review` | Phase 4: レビュー | 5分 |
| 25 | ペアプログラミング（ドライバー） | `pair-multi-ai-driver` | Qwen + Droidペア開発 | 5-10分 |
| 26 | ペアプログラミング（ナビゲーター） | `pair-multi-ai-navigator` | Gemini + Ampペア開発 | 5-10分 |

**実装ファイル**:
- v4.0: `engine/tdd/tdd-orchestrator.sh` (基本TDD関数)
- v4.0: `engine/tdd/tdd-phases.sh` (6フェーズTDD)
- レガシー: `scripts/tdd/tdd-multi-ai.sh`
- レガシー: `scripts/tdd/tdd-multi-ai-phases.sh`

**TDDプロファイル**:
- `classic_cycle`: 伝統的な3フェーズTDD
- `speed_first`: Qwen主体の超高速TDD（2-4分）
- `quality_first`: Droid主体のエンタープライズ品質TDD（15-20分）
- `balanced`: 速度と品質の最適バランス（7-10分、推奨デフォルト）
- `six_phases`: 7フェーズ包括的TDD（Phase0-6）

---

### 6. その他のワークフロー（YAML定義のみ）

| # | ワークフロー名 | プロファイル | 説明 |
|---|--------------|------------|------|
| 27 | prototype-workflow | `simple-fork-join` | Simple Fork-Joinパターン（v4.0 Canary） |
| 28 | multi-ai-orchestrate | `speed-first-multi-ai` | 高速開発プロファイル |
| 29 | multi-ai-orchestrate | `quality-first-multi-ai` | 徹底品質管理プロファイル |

**実装ファイル**: `config/multi-ai-profiles.yaml`（YAML定義）

---

## 📋 YAML定義ワークフロー一覧

**YAML設定ファイル**: `config/multi-ai-profiles.yaml`

### balanced-multi-aiプロファイル

1. ✅ `multi-ai-full-orchestrate` - バランス型ワークフロー
2. ✅ `multi-ai-speed-prototype` - 高速プロトタイプ
3. ✅ `multi-ai-enterprise-quality` - エンタープライズ品質
4. ✅ `multi-ai-hybrid-development` - ハイブリッド開発
5. ✅ `multi-ai-consensus-review` - 合意形成レビュー
6. ✅ `multi-ai-chatdev-develop` - ChatDev開発
7. ✅ `multi-ai-discuss-before` - 実装前ディスカッション
8. ✅ `multi-ai-review-after` - 実装後レビュー
9. ✅ `multi-ai-coa-analyze` - CoA分析
10. ✅ `multi-ai-collaborative-planning` - 協調計画
11. ✅ `multi-ai-collaborative-testing` - 協調テスト

### simple-fork-joinプロファイル

12. ✅ `prototype-workflow` - Simple Fork-Joinパターン

### speed-first-multi-aiプロファイル

13. ✅ `multi-ai-orchestrate` - 高速開発ワークフロー

### quality-first-multi-aiプロファイル

14. ✅ `multi-ai-orchestrate` - 徹底品質管理ワークフロー

---

## 🔍 追加のワークフロー関連機能

### 仕様駆動開発ワークフロー

| 機能 | スクリプト | 説明 |
|------|-----------|------|
| TaskRouter | `scripts/lib/task-router.sh` | Markdown仕様書解析・タスク抽出 |
| AgentMatcher | `scripts/lib/agent-matcher.sh` | AI自動割り当て |
| SpecialistAgent | `scripts/specialist-agent.sh` | 7AI統一インターフェース |
| Task Executor | `scripts/lib/task-executor.sh` | タスク実行エンジン |

**CLI**: `bin/spec-driven` (init/route/execute/review/status)

---

### AsyncThinkワークフロー

| 機能 | スクリプト | 説明 |
|------|-----------|------|
| AsyncThink統合 | `scripts/lib/asyncthink-integration.sh` | バックグラウンド実行・進捗監視 |
| エラーリカバリー | `scripts/lib/error-recovery.sh` | エラー分類・自動リトライ |
| パターン認識 | `scripts/lib/error-classifier.sh` | エラーパターン認識 |
| 部分結果受容 | `scripts/lib/partial-result-handler.sh` | 部分成功の検出・受容 |

---

### Git Worktreesワークフロー

| 機能 | スクリプト | 説明 |
|------|-----------|------|
| Worktree作成 | `scripts/orchestrate/lib/worktree-core.sh` | Worktree作成・管理 |
| Worktree実行 | `scripts/orchestrate/lib/worktree-execution.sh` | AI実行分離 |
| Worktreeマージ | `scripts/orchestrate/lib/worktree-merge.sh` | マージ戦略 |
| Worktreeクリーンアップ | `scripts/orchestrate/lib/worktree-cleanup.sh` | クリーンアップ |
| Worktreeキャッシュ | `scripts/orchestrate/lib/worktree-cache.sh` | キャッシュ管理 |
| Worktreeメトリクス | `scripts/lib/worktree-metrics.sh` | Prometheus統合 |
| Worktree診断 | `scripts/worktree-diagnose.sh` | 自動診断ツール |

---

### レビューシステムワークフロー

| 機能 | v4.0パス | レガシーパス | 説明 |
|------|----------|-------------|------|
| Claude Review | `engine/review/ai-specific/claude-review.sh` | `scripts/claude-review.sh` | Claude包括的レビュー |
| Claude Security | `engine/review/ai-specific/claude-security-review.sh` | `scripts/claude-security-review.sh` | Claudeセキュリティレビュー |
| Codex Review | `engine/review/ai-specific/codex-review.sh` | `scripts/codex-review.sh` | Codexコードレビュー |
| Gemini Review | `engine/review/ai-specific/gemini-review.sh` | `scripts/gemini-review.sh` | Geminiセキュリティレビュー |
| Qwen Review | `engine/review/ai-specific/qwen-review.sh` | `scripts/qwen-review.sh` | Qwenコード品質レビュー |
| Cursor Review | `engine/review/ai-specific/cursor-review.sh` | `scripts/cursor-review.sh` | Cursor IDE統合レビュー |
| Amp Review | `engine/review/ai-specific/amp-review.sh` | `scripts/amp-review.sh` | Ampプロジェクト管理レビュー |
| Droid Review | `engine/review/ai-specific/droid-review.sh` | `scripts/droid-review.sh` | Droidエンタープライズレビュー |
| Multi-AI Review | `engine/review/runners/multi-ai-review.sh` | `scripts/multi-ai-review.sh` | 統一インターフェース |
| Review Dispatcher | `engine/review/dispatcher.sh` | `scripts/review-dispatcher.sh` | 自動ルーティング |

---

## 📊 ワークフロー統計

### カテゴリ別統計

| カテゴリ | 関数数 | スクリプト数 |
|---------|--------|------------|
| **コアワークフロー** | 9 | 1 |
| **ディスカッションワークフロー** | 2 | 1 |
| **Chain-of-Agents** | 1 | 1 |
| **レビューワークフロー** | 5 | 2 |
| **TDDワークフロー** | 8 | 2 |
| **YAML定義ワークフロー** | 3 | 1 (YAML) |
| **仕様駆動開発** | 4 | 4 |
| **AsyncThink** | 4 | 4 |
| **Git Worktrees** | 7 | 7 |
| **レビューシステム** | 10 | 10 |
| **合計** | **53+** | **33+** |

---

## ✅ 検証結果

### すべてのワークフローが実行可能

- ✅ **コアワークフロー**: 9関数すべて利用可能
- ✅ **ディスカッションワークフロー**: 2関数すべて利用可能
- ✅ **Chain-of-Agents**: 1関数利用可能
- ✅ **レビューワークフロー**: 5関数すべて利用可能
- ✅ **TDDワークフロー**: 8関数すべて利用可能
- ✅ **YAML定義ワークフロー**: 3ワークフローすべて定義済み

### 構文チェック

- ✅ すべてのワークフロースクリプトで構文エラーなし
- ✅ すべての関数が正常にロード可能

---

## 🎯 結論

**プロジェクト全体で53+のワークフロー関数が定義されており、すべて実行可能です。**

### 主要ワークフロー（24+関数）

1. ✅ **コアワークフロー**: 9関数
2. ✅ **ディスカッションワークフロー**: 2関数
3. ✅ **Chain-of-Agents**: 1関数
4. ✅ **レビューワークフロー**: 5関数
5. ✅ **TDDワークフロー**: 8関数

### 補助ワークフロー（29+関数）

6. ✅ **仕様駆動開発**: 4関数
7. ✅ **AsyncThink**: 4関数
8. ✅ **Git Worktrees**: 7関数
9. ✅ **レビューシステム**: 10関数
10. ✅ **YAML定義ワークフロー**: 3ワークフロー

---

**作成者**: Claude (AI Assistant)
**作成日時**: 2025-11-19 07:55
**バージョン**: 1.0
