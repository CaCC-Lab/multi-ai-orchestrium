# Review System Architecture

**Version**: 2.0
**Last Updated**: 2025-11-30
**Status**: v4.0 3-Layer Architecture Complete

## 📋 目次

1. [v4.0 3層アーキテクチャ](#v40-3層アーキテクチャ)
2. [概要](#概要)
3. [アーキテクチャ概要](#アーキテクチャ概要)

---

## v4.0 3層アーキテクチャ

v4.0でレビューシステムは新しい3層アーキテクチャに移行しました。

**パスマッピング:**
| レガシー（v3.x） | 新構造（v4.0） | 備考 |
|-----------------|---------------|------|
| `scripts/review/` | `engine/review/runners/` | 3コアレビュースクリプト |
| `scripts/*-review.sh` | `engine/review/ai-specific/` | AI個別レビュー（9ファイル） |
| `scripts/review/lib/review-adapters/` | `engine/review/adapters/` | AI特性別アダプター |
| `scripts/review/lib/` | `engine/review/libs/` | レビュー共通ライブラリ |
| `scripts/review-dispatcher.sh` | `engine/review/dispatcher.sh` | 自動ルーティング |
| `logs/*-reviews/` | `data/logs/reviews/{YYYYMMDD}/{ai}/` | 日付優先ログ構造 |

**フィーチャーフラグによる段階的移行:**
```bash
# 新エンジン層を有効化
export ENABLE_NEW_ENGINE_LAYER=true

# 新ログ構造を有効化
export ENABLE_NEW_LOG_STRUCTURE=true
```

**後方互換性:** レガシーパス（`scripts/`）は v5.0 まで互換性シムで動作します。

---

## 概要

Multi-AI OrchestriumのReview Systemは、REVIEW-PROMPT.md準拠の統一フォーマットで、3つの専門特化レビュースクリプトを提供します。各スクリプトはTemplate Method Patternに基づき、Primary AI + Fallback AI構成で高い可用性を実現しています。

**設計原則:**
- **単一責任**: 各スクリプトは1つの専門分野に特化
- **DRY (Don't Repeat Yourself)**: 共通コードは60%削減
- **フェイルオーバー**: Primary AIがタイムアウト時は自動的にFallback AIに切り替え
- **拡張性**: 新しいAIや機能を容易に追加可能

---

## アーキテクチャ概要

```
┌─────────────────────────────────────────────────────────────────┐
│                    Multi-AI Review System                        │
└─────────────────────────────────────────────────────────────────┘
                               │
            ┌──────────────────┼──────────────────┐
            │                  │                  │
    ┌───────▼────────┐ ┌──────▼──────┐ ┌────────▼────────┐
    │ security-review│ │quality-review│ │enterprise-review│
    │  (Gemini/Clau) │ │(Qwen/Codex)  │ │(Droid/Claude)   │
    └───────┬────────┘ └──────┬──────┘ └────────┬────────┘
            │                  │                  │
            └──────────────────┼──────────────────┘
                               │
            ┌──────────────────┴──────────────────┐
            │                                      │
    ┌───────▼──────────┐              ┌───────────▼─────────┐
    │ Common Libraries │              │  AI-Specific        │
    │  - review-common │              │  Adapters           │
    │  - prompt-loader │              │  - adapter-gemini   │
    └──────────────────┘              │  - adapter-qwen     │
                                      │  - adapter-droid    │
                                      │  - adapter-claude-* │
                                      │  - adapter-base     │
                                      └─────────────────────┘
```

**コンポーネント階層:**
1. **レビュースクリプト層** (security/quality/enterprise): ユーザーインターフェース
2. **共通ライブラリ層** (review-common/prompt-loader): 汎用機能
3. **アダプタ層** (adapter-*): AI固有の実装

---

## 3コアレビュースクリプト

### 1. security-review.sh - セキュリティ特化レビュー

**Primary AI**: Gemini (Web検索でCVE情報を自動取得)
**Fallback AI**: Claude Security (OWASP Top 10ベース)
**タイムアウト**: 600秒 (10分)

**検出項目:**
- SQLインジェクション (CWE-89)
- XSS (CWE-79)
- コマンドインジェクション (CWE-77, CWE-78)
- パストラバーサル (CWE-22)
- ハードコードされた秘密情報 (CWE-798)
- 不安全な暗号化 (CWE-327)
- CVE既知脆弱性 (Gemini Web検索)

**実行フロー:**
```bash
security-review.sh --commit abc123
  ↓
1. Git diffを取得 (review-common.sh)
2. REVIEW-PROMPTを読み込み (review-prompt-loader.sh)
3. Gemini用プロンプトを拡張 (adapter-gemini.sh)
4. Primary AI実行 (Gemini, 600秒)
   ├─ 成功 → JSON/Markdown/SARIF出力
   └─ タイムアウト → Fallback AI実行 (Claude Security, 900秒)
```

**ファイル構造:**
```
scripts/review/security-review.sh              # メインスクリプト (345行)
scripts/review/lib/review-adapters/
  ├── adapter-gemini.sh                         # Gemini用アダプタ (6742バイト)
  └── adapter-claude-security.sh                # Claude Security用アダプタ (3831バイト)
```

### 2. quality-review.sh - コード品質レビュー

**Primary AI**: Qwen (高速コード解析、93.9% HumanEval)
**Fallback AI**: Codex (自動レビュー)
**タイムアウト**: 300秒 (5分)

**検出項目:**
- コードの可読性、保守性
- 型安全性 (TypeScript、Python等)
- パフォーマンス問題 (O(n²)アルゴリズム等)
- リファクタリング提案 (具体的なコード例付き)
- ベストプラクティス違反

**高速モード:**
```bash
quality-review.sh --fast
  ↓
タイムアウト: 120秒 (2分)
優先度フィルタ: P0-P1のみ
```

**実行フロー:**
```bash
quality-review.sh --commit abc123 --fast
  ↓
1. Git diffを取得
2. REVIEW-PROMPTを読み込み
3. Qwen用プロンプトを拡張 (リファクタリング提案指示追加)
4. Primary AI実行 (Qwen, 120秒/300秒)
   ├─ 成功 → JSON/Markdown出力 (suggestionブロック付き)
   └─ タイムアウト → Fallback AI実行 (Codex, 600秒)
```

**ファイル構造:**
```
scripts/review/quality-review.sh               # メインスクリプト (489行)
scripts/review/lib/review-adapters/
  └── adapter-qwen.sh                           # Qwen用アダプタ (9665バイト)
```

### 3. enterprise-review.sh - エンタープライズレビュー

**Primary AI**: Droid (エンタープライズ基準、SLA適合性)
**Fallback AI**: Claude Comprehensive (包括レビュー)
**タイムアウト**: 900秒 (15分)

**検出項目:**
- SLA適合性 (可用性、パフォーマンス、信頼性)
- 監査ログの十分性
- セキュリティ標準遵守 (NIST、ISO27001等)
- スケーラビリティリスク
- 技術的負債の評価
- コンプライアンスチェックリスト

**コンプライアンスモード:**
```bash
enterprise-review.sh --compliance --frameworks "GDPR,SOC2,HIPAA"
  ↓
追加チェック:
  - GDPR: 個人情報保護
  - SOC2: セキュリティ管理
  - HIPAA: 医療情報保護
  - PCI-DSS: カード情報保護 (オプション)
```

**実行フロー:**
```bash
enterprise-review.sh --commit abc123 --compliance
  ↓
1. Git diffを取得
2. REVIEW-PROMPTを読み込み
3. Droid用プロンプトを拡張 (エンタープライズ基準追加)
4. Primary AI実行 (Droid, 900秒)
   ├─ 成功 → JSON/Markdown/HTML出力 + コンプライアンスチェックリスト
   └─ タイムアウト → Fallback AI実行 (Claude, 600秒)
```

**ファイル構造:**
```
scripts/review/enterprise-review.sh            # メインスクリプト (567行)
scripts/review/lib/review-adapters/
  └── adapter-droid.sh                          # Droid用アダプタ (13385バイト)
```

---

## 共通ライブラリ

### 1. review-common.sh - コアユーティリティ

**役割**: Git操作、ディレクトリ管理、ロギング、サニタイゼーション

**主要関数:**

| 関数名 | 説明 | 引数 | 戻り値 |
|--------|------|------|--------|
| `get_git_diff` | Git差分取得 | `commit_hash` | diffテキスト |
| `validate_commit_hash` | コミットハッシュ検証 | `hash` | 0=valid, 1=invalid |
| `setup_review_dirs` | ログディレクトリ作成 | `output_dir` | 0=success |
| `cleanup_review_files` | 一時ファイル削除 | `temp_dir` | 0=success |
| `vibe_review_start` | レビュー開始ログ | `ai_name, commit, timeout` | なし |
| `vibe_review_done` | レビュー完了ログ | `ai_name, exit_code, duration_ms` | なし |
| `vibe_review_error` | エラーログ | `ai_name, error_msg` | なし |
| `sanitize_commit_input` | 入力検証 | `input` | サニタイズ済み文字列 |
| `sanitize_file_path` | ファイルパス検証 | `path` | 相対パス |
| `run_review_with_timeout` | タイムアウト付き実行 | `command, timeout_sec` | 終了コード |

**VibeLogger統合:**
```bash
vibe_review_start "qwen" "abc123" "300"
# ... レビュー実行 ...
vibe_review_done "qwen" "0" "5432"  # 成功: 5.4秒
```

**ログ保存先**: `logs/vibe/YYYYMMDD/quality_review_HH.jsonl`

### 2. review-prompt-loader.sh - プロンプト管理

**役割**: REVIEW-PROMPT.md読み込み、AI別拡張、出力検証

**主要関数:**

| 関数名 | 説明 | 引数 | 戻り値 |
|--------|------|------|--------|
| `load_review_prompt` | REVIEW-PROMPT.md読み込み | なし | プロンプトテキスト |
| `validate_review_prompt` | プロンプト存在確認 | `file_path` | 0=exists |
| `extend_prompt_for_gemini` | Gemini用拡張 | `base_prompt` | 拡張プロンプト |
| `extend_prompt_for_qwen` | Qwen用拡張 | `base_prompt` | 拡張プロンプト |
| `extend_prompt_for_droid` | Droid用拡張 | `base_prompt` | 拡張プロンプト |
| `validate_review_output` | 出力検証 | `json_output` | 0=valid |
| `parse_review_json` | JSON解析 | `json_text` | 解析結果 |

**プロンプト拡張例:**
```bash
base_prompt=$(load_review_prompt)
extended_prompt=$(extend_prompt_for_gemini "$base_prompt")

# Gemini用拡張内容:
# - Web検索を活用し、この差分で使われているライブラリの最新バージョンや既知の脆弱性（CVE）がないか調査
# - Web検索を使い、このコードパターンに関する最新のベストプラクティスを報告
```

---

## AI特性別アダプタ

### Template Method Pattern

すべてのアダプタは `adapter-base.sh` を継承し、共通処理を再利用します。

**adapter-base.sh - ベーステンプレート:**
```bash
#!/bin/bash
# Template Method Pattern for reducing duplication by 60%

execute_ai_review() {
    local ai_name="$1"
    local prompt="$2"
    local timeout="$3"

    # Step 1: Common preprocessing
    local extended_prompt=$(preprocess_prompt "$ai_name" "$prompt")

    # Step 2: AI-specific execution (override in subclasses)
    local output=$(call_ai_wrapper "$ai_name" "$extended_prompt" "$timeout")

    # Step 3: Common postprocessing
    validate_review_output "$output"
}

# Hook methods (override in subclasses)
preprocess_prompt()    { ... }  # AI-specific prompt extension
call_ai_wrapper()       { ... }  # Call wrapper script
validate_review_output() { ... }  # Validate output format
```

**継承関係:**
```
adapter-base.sh (Template)
  ├── adapter-gemini.sh (Gemini特化)
  ├── adapter-qwen.sh (Qwen特化)
  ├── adapter-droid.sh (Droid特化)
  └── adapter-claude-security.sh (Claude Security特化)
```

### 1. adapter-gemini.sh - Web検索統合

**特徴**: Web検索でCVE情報、ベストプラクティスを自動取得

**実装例:**
```bash
extend_prompt_for_gemini() {
    local base_prompt="$1"

    cat <<EOF
$base_prompt

**WEB SEARCH ENHANCEMENTS**:
- Web検索を活用し、この差分で使われているライブラリの最新バージョンや既知の脆弱性（CVE）がないか調査
- Web検索を使い、このコードパターンに関する最新のベストプラクティスを報告

**CVE情報取得**:
$(get_cve_info_from_diff "$diff")
EOF
}

# CVEキャッシング (24時間TTL)
get_cve_info() {
    local library="$1"
    local version="$2"
    local cache_file="${CVE_CACHE_DIR}/${library}-${version}.json"

    if [[ -f "$cache_file" ]] && [[ $(find "$cache_file" -mmin -1440) ]]; then
        cat "$cache_file"
    else
        # Web search for CVE
        local result=$(search_cve "$library" "$version")
        echo "$result" > "$cache_file"
        echo "$result"
    fi
}
```

### 2. adapter-qwen.sh - コード品質特化

**特徴**: 高速レビュー、リファクタリング提案

**実装例:**
```bash
extend_prompt_for_qwen() {
    local base_prompt="$1"

    cat <<EOF
$base_prompt

**CODE QUALITY FOCUS**:
- 厳格なバグ判定基準: 実行時エラーにつながる問題のみ報告
- 短いコメント要求: 1段落以内でまとめる
- リファクタリング候補の素案作成: 具体的なコード例を提示

**REFACTORING SUGGESTIONS**:
- 各findingに対して、具体的な改善コードを `suggestion` ブロックに記載
- インデント保持: 元のコードスタイルを尊重
- ベストプラクティス: 言語固有の推奨事項を適用
EOF
}
```

**suggestionブロック生成:**
```json
{
  "findings": [
    {
      "title": "[P2] パフォーマンス改善: O(n²)からO(n)へ",
      "suggestion": "seen = set()\nfor item in items:\n    if item in seen:\n        duplicates.append(item)\n    seen.add(item)"
    }
  ]
}
```

### 3. adapter-droid.sh - エンタープライズ基準

**特徴**: SLA適合性、コンプライアンスチェック

**実装例:**
```bash
extend_prompt_for_droid() {
    local base_prompt="$1"

    cat <<EOF
$base_prompt

**ENTERPRISE REQUIREMENTS**:
- SLA適合性: 可用性99.9%、レイテンシ<100ms、エラー率<0.1%
- 監査ログの十分性: GDPR/SOC2/HIPAA準拠
- セキュリティ標準遵守: NIST SP 800-53、ISO27001

**COMPLIANCE CHECKLIST**:
- [ ] Security: OWASP Top 10対応
- [ ] Privacy: GDPR準拠 (個人情報保護)
- [ ] Audit: 監査ログ記録
- [ ] Performance: SLA目標達成
- [ ] Reliability: エラーハンドリング適切
EOF
}
```

### 4. adapter-claude-security.sh - セキュリティ詳細

**特徴**: OWASP Top 10、CVSS v3.1スコアリング

**実装例:**
```bash
extend_prompt_for_claude-security() {
    local base_prompt="$1"

    cat <<EOF
$base_prompt

**SECURITY REVIEW FOCUS**:
- OWASP Top 10 vulnerabilities (SQL Injection, XSS, Command Injection, etc.)
- CWE-based security patterns
- Authentication and authorization issues
- Cryptographic weaknesses (CWE-327)
- Hardcoded secrets (CWE-798)
- Path traversal (CWE-22)
- CVSS v3.1 scoring for identified vulnerabilities

**Output Requirements**:
- SARIF format support for IDE integration
- Severity classification: Critical, High, Medium, Low
- CWE mappings for all findings
- Remediation guidance
EOF
}
```

---

## Primary/Fallback機構

各レビュースクリプトは、Primary AIがタイムアウトまたはエラーの場合、自動的にFallback AIに切り替わります。

### 実装フロー

```bash
# security-review.sh の例
main() {
    local commit="$1"
    local timeout="$2"
    local fallback_timeout="$3"

    # Primary AI: Gemini
    if execute_primary_ai "gemini" "$commit" "$timeout"; then
        echo "Primary AI (Gemini) completed successfully"
        return 0
    fi

    # Fallback AI: Claude Security
    if [[ "$ENABLE_FALLBACK" == "true" ]]; then
        echo "Primary AI failed/timed out. Switching to fallback AI (Claude Security)..."
        vibe_review_start "claude-security" "$commit" "$fallback_timeout"

        if execute_fallback_ai "claude-security" "$commit" "$fallback_timeout"; then
            echo "Fallback AI (Claude Security) completed successfully"
            vibe_review_done "claude-security" "0" "$duration_ms"
            return 0
        else
            vibe_review_error "claude-security" "Fallback AI also failed"
            return 1
        fi
    else
        echo "Fallback disabled. Exiting with error."
        return 1
    fi
}
```

### タイムアウト設定

| AI | デフォルトタイムアウト | 最小 | 最大 | Fallbackタイムアウト |
|----|---------------------|------|------|-------------------|
| Gemini | 600秒 (10分) | 300秒 | 900秒 | Claude: 900秒 |
| Qwen | 300秒 (5分) | 120秒 | 600秒 | Codex: 600秒 |
| Droid | 900秒 (15分) | 600秒 | 1800秒 | Claude: 600秒 |

**タイムアウト調整例:**
```bash
# Primary AIのタイムアウトを延長
bash scripts/review/security-review.sh --commit abc123 --timeout 900

# Fallback無効化
bash scripts/review/quality-review.sh --commit abc123 --no-fallback
```

### ログ出力

```bash
[INFO] Starting security review for commit: abc123
[INFO] Primary AI: Gemini (timeout: 600s)
[WARN] Primary AI (Gemini) timed out after 600s
[INFO] Switching to fallback AI (Claude Security)
[INFO] Fallback AI: Claude Security (timeout: 900s)
[INFO] Fallback AI completed successfully
[INFO] Review report saved: logs/review-tests/security_abc123_20251026_143000.json
```

---

## REVIEW-PROMPT準拠

すべてのレビュースクリプトは、`REVIEW-PROMPT.md`で定義された統一フォーマットに準拠します。

### JSON出力形式

```json
{
  "findings": [
    {
      "title": "[P1] セキュリティ脆弱性: SQLインジェクション",
      "body": "user_input変数がサニタイズされずにSQL文に挿入されています...",
      "confidence_score": 0.95,
      "priority": 1,
      "code_location": {
        "file_path": "src/database.py",
        "line_range": {"start": 42, "end": 45}
      },
      "suggestion": "# 提案コード (Qwen/Droid専用)"
    }
  ],
  "overall_correctness": "patch is incorrect",
  "overall_explanation": "セキュリティ脆弱性が検出されました。",
  "overall_confidence_score": 0.90,
  "metadata": {
    "ai_reviewer": "gemini",
    "fallback_used": false,
    "review_duration_ms": 5432,
    "timestamp": "2025-10-26T14:30:00Z"
  }
}
```

**フィールド説明:**

| フィールド | 型 | 説明 | 必須 |
|-----------|----|----|------|
| `findings` | Array | 検出された問題のリスト | Yes |
| `findings[].title` | String | 問題のタイトル (優先度含む) | Yes |
| `findings[].body` | String | 問題の詳細説明 | Yes |
| `findings[].confidence_score` | Float | 信頼度スコア (0.0-1.0) | Yes |
| `findings[].priority` | Integer | 優先度 (0=Critical, 1=High, 2=Medium, 3=Low) | Yes |
| `findings[].code_location` | Object | コード位置情報 | Yes |
| `findings[].code_location.file_path` | String | ファイルパス (リポジトリ相対) | Yes |
| `findings[].code_location.line_range` | Object | 行範囲 | Yes |
| `findings[].suggestion` | String | 提案コード (Qwen/Droid) | No |
| `overall_correctness` | Enum | 総合判定 (`patch is correct` | `patch is incorrect` | `unclear`) | Yes |
| `overall_explanation` | String | 総合説明 | Yes |
| `overall_confidence_score` | Float | 総合信頼度 (0.0-1.0) | Yes |
| `metadata` | Object | メタデータ | Yes |

### Markdown出力形式

```markdown
# Security Review Report

**Commit**: abc123
**Reviewer**: Gemini (Primary)
**Fallback Used**: No
**Date**: 2025-10-26 14:30:00
**Duration**: 5.4s

## Overall Assessment

**Status**: ❌ Patch is incorrect
**Confidence**: 90%
**Explanation**: セキュリティ脆弱性が検出されました。

## Findings

### [P1] セキュリティ脆弱性: SQLインジェクション

**Location**: `src/database.py:42-45`
**Confidence**: 95%

user_input変数がサニタイズされずにSQL文に挿入されています...

#### 提案コード (Qwen/Droid):
\`\`\`python
import sqlite3
conn = sqlite3.connect('database.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM users WHERE id = ?", (user_input,))
\`\`\`
```

### SARIF出力形式 (security-review.sh専用)

```json
{
  "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
  "version": "2.1.0",
  "runs": [
    {
      "tool": {
        "driver": {
          "name": "Multi-AI Security Review",
          "version": "1.0.0",
          "informationUri": "https://github.com/CaCC-Lab/multi-ai-orchestrium"
        }
      },
      "results": [
        {
          "ruleId": "CWE-89",
          "level": "error",
          "message": {
            "text": "user_input変数がサニタイズされずにSQL文に挿入されています..."
          },
          "locations": [
            {
              "physicalLocation": {
                "artifactLocation": {
                  "uri": "src/database.py"
                },
                "region": {
                  "startLine": 42,
                  "endLine": 45
                }
              }
            }
          ]
        }
      ]
    }
  ]
}
```

---

## 使用例

### 1. 基本的な使用

```bash
# セキュリティレビュー
bash scripts/review/security-review.sh --commit abc123

# コード品質レビュー
bash scripts/review/quality-review.sh --commit abc123

# エンタープライズレビュー
bash scripts/review/enterprise-review.sh --commit abc123
```

### 2. 高速モード (quality-review.sh)

```bash
# 120秒タイムアウト、P0-P1のみ
bash scripts/review/quality-review.sh --commit abc123 --fast
```

### 3. コンプライアンスモード (enterprise-review.sh)

```bash
# GDPR/SOC2/HIPAA準拠チェック
bash scripts/review/enterprise-review.sh --commit abc123 --compliance

# カスタムフレームワーク
bash scripts/review/enterprise-review.sh --commit abc123 --compliance --frameworks "GDPR,PCI-DSS,SOX"
```

### 4. 出力形式指定

```bash
# JSON出力のみ
bash scripts/review/security-review.sh --commit abc123 --format json

# Markdown出力のみ
bash scripts/review/quality-review.sh --commit abc123 --format markdown

# すべての形式 (JSON + Markdown + SARIF/HTML)
bash scripts/review/security-review.sh --commit abc123 --format all
```

### 5. デバッグモード

```bash
# デバッグ出力を有効化
DEBUG_REVIEW=1 bash scripts/review/quality-review.sh --commit abc123

# 一時ファイルを保存 (デバッグ時)
DEBUG_REVIEW=1 bash scripts/review/security-review.sh --commit abc123
# → /tmp/adapter-output-debug.json に保存
```

### 6. タイムアウト調整

```bash
# Primary AIのタイムアウトを900秒に延長
bash scripts/review/security-review.sh --commit abc123 --timeout 900

# Fallback無効化
bash scripts/review/quality-review.sh --commit abc123 --no-fallback
```

---

## 拡張性

### 1. 新しいAIアダプタの追加

**手順:**
1. `scripts/review/lib/review-adapters/adapter-<ai-name>.sh` を作成
2. `adapter-base.sh` を継承
3. `extend_prompt_for_<ai-name>()` を実装
4. レビュースクリプトでアダプタをロード

**例: adapter-amp.sh (PM視点レビュー)**
```bash
#!/bin/bash
# adapter-amp.sh - Amp PM Review Adapter

# Source base adapter
ADAPTER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$ADAPTER_DIR/adapter-base.sh"

# AI-specific prompt extension
extend_prompt_for_amp() {
    local base_prompt="$1"

    cat <<EOF
$base_prompt

**PM REVIEW FOCUS**:
- 要件整合性: PRD/仕様との一致
- ユーザー体験: UXベストプラクティス
- OKR達成度: ビジネス目標との整合性
EOF
}

# Export functions
export -f extend_prompt_for_amp
```

**使用:**
```bash
# pm-review.sh
source "$REVIEW_SCRIPT_DIR/lib/review-adapters/adapter-amp.sh"
execute_ai_review "amp" "$prompt" "600"
```

### 2. 新しいレビュースクリプトの追加

**手順:**
1. `scripts/review/<review-type>-review.sh` を作成
2. 共通ライブラリをロード
3. 適切なアダプタを選択
4. Primary/Fallback AIを設定

**例: accessibility-review.sh (アクセシビリティレビュー)**
```bash
#!/usr/bin/env bash
# accessibility-review.sh - Accessibility review using AI

REVIEW_SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Load common libraries
source "$REVIEW_SCRIPT_DIR/lib/review-common.sh"
source "$REVIEW_SCRIPT_DIR/lib/review-adapters/adapter-gemini.sh"  # Web検索でWCAG情報取得

# Configuration
REVIEW_TYPE="accessibility"
DEFAULT_TIMEOUT=600  # 10 minutes

main() {
    local commit="$1"

    # Get git diff
    local diff=$(get_git_diff "$commit")

    # Execute review
    execute_ai_review "gemini" "$diff" "$DEFAULT_TIMEOUT"
}

main "$@"
```

### 3. カスタムプロンプト拡張

**review-prompt-loader.sh での実装:**
```bash
extend_prompt_for_custom() {
    local base_prompt="$1"
    local custom_focus="$2"

    cat <<EOF
$base_prompt

**CUSTOM FOCUS**: $custom_focus

**Additional Requirements**:
- カスタム要件1
- カスタム要件2
EOF
}
```

**使用:**
```bash
bash scripts/review/quality-review.sh --commit abc123 --custom-focus "React Hooks"
```

---

## 参考資料

- [REVIEW-PROMPT.md](../REVIEW-PROMPT.md) - レビュー出力形式仕様
- [OPTION_D++_IMPLEMENTATION_PLAN.md](../docs/OPTION_D++_IMPLEMENTATION_PLAN.md) - 実装計画書
- [README.md](../README.md) - プロジェクト概要

---

**作成日**: 2025-10-26
**最終更新**: 2025-10-26
**バージョン**: 1.0
**ステータス**: Phase 1完了
