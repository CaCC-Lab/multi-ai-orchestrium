# 統一エントリーポイント使用ガイド

このドキュメントでは、Multi-AI Orchestriumの新しい統一エントリーポイントスクリプト `run` の使用方法について説明します。

## 概要

`run` スクリプトは、プロジェクトのすべての主要機能にアクセスするための単一のインターフェースを提供します。これにより、以下の利点が得られます：

- セキュリティの強化（`source` コマンドの使用を避ける）
- マイグレーションの簡素化（レガシーと新エンジンの両方をサポート）
- 統一されたコマンド構造

## 使用方法

### 基本構文

```bash
bash run {orchestrate|review|tdd} [options...]
```

### オーケストレーション

```bash
# オーケストレーションを実行
bash run orchestrate

# 特定のオーケストレーションワークフローを実行
bash run orchestrate multi-ai-speed-prototype "シンプルなAPIエンドポイント"
bash run orchestrate multi-ai-full-orchestrate "ユーザー認証機能"
bash run orchestrate multi-ai-enterprise-quality "本番環境向け決済システム"
bash run orchestrate multi-ai-discuss-before "マイクロサービス移行計画"
bash run orchestrate multi-ai-review-after "プルリクエスト #123"
```

### レビューシステム

```bash
# 自動ルーティングレビュー
bash run review dispatcher

# 統一インターフェースレビュー
bash run review multi-ai --type security
bash run review multi-ai --type quality
bash run review multi-ai --type all

# AI個別レビュー
bash run review claude --commit abc123
bash run review gemini --commit abc123
bash run review qwen --commit abc123
bash run review cursor --commit abc123
bash run review droid --commit abc123
bash run review amp --commit abc123
bash run review codex --commit abc123
```

### TDDワークフロー

```bash
# TDDオーケストレーターを実行
bash run tdd

# TDDサイクルを実行
bash run tdd tdd-multi-ai-cycle "新機能"
```

## 環境変数

### エンジン選択

デフォルトでは、新しいエンジンレイヤーが有効になっています。レガシーエンジンを使用する場合は、以下の環境変数を設定してください：

```bash
# レガシーエンジンを使用
export ENABLE_LEGACY_ENGINE=true
bash run orchestrate

# 新しいエンジンを使用（デフォルト）
export ENABLE_NEW_ENGINE_LAYER=true
bash run orchestrate
```

## セキュリティ上の考慮事項

- `source` コマンドの使用を避け、常に `bash` でスクリプトを実行してください
- `run` スクリプトは内部でサブシェルを生成するため、現在のシェル環境に影響を与えません
- これは、スクリプトが現在のシェルに変数や関数を不正に注入する可能性を排除します

## マイグレーションガイド

### 以前のコマンドからの移行

| 以前のコマンド | 新しいコマンド |
|----------------|----------------|
| `source engine/orchestration/orchestrate.sh && multi-ai-speed-prototype "..."` | `bash run orchestrate multi-ai-speed-prototype "..."` |
| `bash engine/review/dispatcher.sh` | `bash run review dispatcher` |
| `bash engine/tdd/tdd-orchestrator.sh && tdd-multi-ai-cycle "..."` | `bash run tdd tdd-multi-ai-cycle "..."` |

## トラブルシューティング

### エラー: Permission denied

スクリプトに実行権限が付与されていることを確認してください：

```bash
chmod +x run
```

### 環境変数が認識されない

環境変数が正しく設定されていることを確認してください：

```bash
echo $ENABLE_NEW_ENGINE_LAYER
```

## 今後の計画

- v5.0では、レガシーなスクリプトパス（`scripts/`）が削除されます
- `run` スクリプトが唯一の公式インターフェースになります
- ユーザーは新しいエンジンレイヤーへの完全移行を推奨されます