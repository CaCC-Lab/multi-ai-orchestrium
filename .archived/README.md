# Archive Directory

このディレクトリには、GitHubリポジトリにプッシュする必要のないファイルが整理されています。

## アーカイブ日時
2025-10-28

## ディレクトリ構造

```
.archived/
├── demo-projects/     # デモプロジェクト・サンプルコード
├── documentation/     # プロジェクトドキュメント
├── cache/            # キャッシュファイル
└── backups/          # バックアップファイル
```

## 詳細

### 1. デモプロジェクト (`demo-projects/`)

開発中に作成されたテスト用プロジェクト。本番コードではありません。

| プロジェクト | サイズ | 説明 |
|------------|--------|------|
| calculator | 20KB | 計算機アプリ |
| calculator-app | 24KB | 計算機アプリ (別バージョン) |
| tetris | 37MB | テトリスゲーム (node_modules含む) |
| evangelion-puyopuyo | 96KB | エヴァンゲリオンぷよぷよゲーム |
| ecommerce-app | 212MB | ECサイトアプリ |
| ecommerce-shopping-cart | 345MB | ECショッピングカート |

**合計サイズ**: ~594MB

### 2. ドキュメント (`documentation/`)

プロジェクトの技術ドキュメント、ガイド、実装計画。

**主要ファイル:**
- アーキテクチャガイド (ARCHITECTURE.md, CONTRIBUTING.md)
- レビューシステムガイド (FIVE_AI_REVIEW_GUIDE.md)
- 実装計画 (FIVE_AI_REVIEW_SCRIPTS_IMPLEMENTATION_PLAN.md)
- AI別レビューガイド (gemini, qwen, cursor, amp, droid)
- テスト観察レポート
- 実装計画書・設計書

**合計サイズ**: 1.2MB (52ファイル)

### 3. キャッシュ (`cache/`)

AI実行時のキャッシュファイル。

- `.coderabbit-cache/` - CodeRabbitのキャッシュ (48KB)
- `.coderabbit_last_run` - CodeRabbitの最終実行情報

**合計サイズ**: 52KB

### 4. バックアップ (`backups/`)

スクリプトのバックアップファイル。

- `scripts/multi-ai-review.sh.backup-1761459480` - レビュースクリプトのバックアップ

**合計サイズ**: 32KB

## 統計情報

- **総ファイル数**: 52,467ファイル (52,415 + 52 docs)
- **総サイズ**: ~593.2MB (592MB demo + 1.2MB docs)
- **アーカイブディレクトリ数**: 29ディレクトリ

## .gitignoreへの追加

以下のパターンが`.gitignore`に追加されました：

```gitignore
# Archived files
.archived/

# Documentation and tests
docs/
tests/

# CodeRabbit cache
.coderabbit-cache/
.coderabbit_last_run

# Timestamped backup files
*.backup-*
```

## 復元方法

必要に応じて、以下のコマンドでファイルを復元できます：

```bash
# デモプロジェクトを復元
mv .archived/demo-projects/PROJECT_NAME ./

# ドキュメントを復元
mv .archived/documentation/docs ./

# キャッシュを復元
mv .archived/cache/.coderabbit-cache ./
mv .archived/cache/.coderabbit_last_run ./

# バックアップを復元
mv .archived/backups/scripts/BACKUP_FILE ./scripts/
```

## 注意事項

- このディレクトリはGitで追跡されません
- ローカル環境にのみ存在します
- 必要に応じて安全に削除できます
- リポジトリをクローンした場合、このディレクトリは含まれません
