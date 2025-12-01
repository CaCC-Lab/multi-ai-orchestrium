# プロジェクト全体のワークフロー完全リスト

**作成日時**: 2025-12-01
**更新日時**: 2025-12-01 (TDDテスト100%成功・Lite Mode v4.0移行完了)
**確認対象**: プロジェクト全体のすべてのワークフロー
**ステータス**: ✅ **モジュール分割完了（v4.0対応）**

---

## モジュール分割されたワークフロー

このドキュメントはアーカイブ用です。現在のワークフロー情報は以下のモジュールに分割されています：

1. **[コアワークフロー](workflows/CORE_WORKFLOWS.md)** - コアオーケストレーション、レビュー、ディスカッション
2. **[TDDワークフロー](workflows/TDD_WORKFLOWS.md)** - テスト駆動開発ワークフロー
3. **[特化型ワークフロー](workflows/SPECIALIZED_WORKFLOWS.md)** - 仕様駆動、AsyncThink、Git Worktreesなど
4. **[Lite Mode](../engine/lite-mode/)** - 1-3 AIで動作する軽量モード（v4.0移行完了）
5. **[アーキテクチャパスマッピング](ARCHITECTURE/PATH_MAPPINGS.md)** - v3.x→v4.0移行に関するパス情報

---

## セキュリティ改善

ドキュメントの複雑度を削減するだけでなく、以下のようなセキュリティ向上策も実装されています：

- `source` コマンドの使用を最小限に抑える推奨実装
- フィーチャーフラグ依存を減らすスマートなパス検出ロジック
- ラッパー戦略による安全な移行プロセス

詳細は [アーキテクチャパスマッピング](ARCHITECTURE/PATH_MAPPINGS.md) を参照してください。

---

## TDDワークフローテスト結果（2025-12-01）

**全10テスト成功（100%）**

| フェーズ | テスト数 | 結果 | 主要ワークフロー |
|---------|---------|------|-----------------|
| Phase 7 | 2/2 | ✅ PASS | tdd-multi-ai-cycle (19分), tdd-multi-ai-fast (12分) |
| Phase 11 | 5/5 | ✅ PASS | plan, red, green, refactor, review |
| Phase 12 | 3/3 | ✅ PASS | pair-multi-ai-driver, pair-multi-ai-navigator |

**修正内容**: `set -euo pipefail`早期終了問題を`set +e`追加で解決

詳細は [TDDワークフロー](workflows/TDD_WORKFLOWS.md) を参照してください。

---

## Lite Modeテスト結果（2025-12-01）

**全17テスト成功（100%）** - v4.0 `engine/`構造への移行完了

| カテゴリ | テスト数 | 結果 | 内容 |
|---------|---------|------|------|
| 構造テスト | 5/5 | ✅ PASS | engine/lite-mode/*.sh ファイル存在確認 |
| 統合テスト | 4/4 | ✅ PASS | run lite {check,mode,list,json} 動作確認 |
| 関数テスト | 3/3 | ✅ PASS | lite_check_all_ais, lite_get_available_mode, lite_get_ai_count |
| JSON出力テスト | 3/3 | ✅ PASS | mode, ai_count, available_ais フィールド確認 |
| 後方互換テスト | 2/2 | ✅ PASS | レガシースクリプト直接実行, ENABLE_LEGACY_ENGINE対応 |

### v4.0移行詳細

**移行内容**:
- `scripts/lite-mode/` → `engine/lite-mode/` への構造移行
- 統一エントリーポイント `bash run lite {command}` サポート
- 新ログディレクトリ `data/logs/lite-mode/` 対応
- レガシーパス後方互換性維持

**新構造**:
```
engine/lite-mode/
├── checker.sh      # AI可用性チェッカー（check, recommend, json, mode, list）
├── orchestrator.sh # Lite Modeオーケストレーター（lite_orchestrate関数）
└── setup-wizard.sh # インタラクティブセットアップウィザード
```

**コマンド一覧**:
```bash
bash run lite check       # AI可用性チェック
bash run lite recommend   # インストール推奨表示
bash run lite mode        # 現在のモード表示
bash run lite list        # 利用可能AI一覧
bash run lite json        # JSON形式出力
bash run lite setup       # セットアップウィザード
bash run lite orchestrate "task"  # Lite Modeで実行
```

---

**作成者**: Multi-AI Orchestrium Team
**作成日時**: 2025-12-01
**バージョン**: 1.0
