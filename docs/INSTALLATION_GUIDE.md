# Multi-AI Orchestrium 導入ガイド

**作成日**: 2025-12-01
**バージョン**: v4.0

このガイドでは、Multi-AI Orchestriumを自分のプロジェクトに導入する方法を説明します。

---

## 目次

1. [導入方式の選択](#導入方式の選択)
2. [Git Submodule（推奨）](#git-submodule推奨)
3. [Git Subtree](#git-subtree)
4. [直接コピー](#直接コピー)
5. [CI/CD設定](#cicd設定)
6. [トラブルシューティング](#トラブルシューティング)

---

## 導入方式の選択

| 方式 | 推奨度 | 独立性 | 更新性 | 難易度 | CI/CD |
|-----|-------|-------|-------|-------|-------|
| **Submodule** | ★★★ | ◎ | ◎ | 中 | 要設定 |
| **Subtree** | ★★☆ | △ | △ | 低 | 簡単 |
| **直接コピー** | ★☆☆ | ◎ | ✗ | 最低 | 簡単 |

**推奨: Git Submodule** - バージョン管理と独立した更新サイクルが可能

---

## Git Submodule（推奨）

### 1. 初期セットアップ

```bash
# プロジェクトルートで実行
cd your-project

# Submoduleとして追加（tools/orchestrium に配置）
git submodule add https://github.com/YOUR_ORG/multi-ai-orchestrium.git tools/orchestrium

# 特定バージョンに固定（推奨）
cd tools/orchestrium
git checkout v4.0.0  # または特定のコミットハッシュ
cd ../..

# 変更をコミット
git add .gitmodules tools/orchestrium
git commit -m "chore: Add multi-ai-orchestrium as submodule"
```

### 2. ディレクトリ構造

導入後のプロジェクト構造:

```
your-project/
├── .gitmodules              # Submodule設定
├── tools/
│   └── orchestrium/         # Multi-AI Orchestrium
│       ├── run              # 統一エントリーポイント
│       ├── engine/
│       ├── scripts/
│       ├── bin/
│       └── config/
├── src/                     # あなたのソースコード
├── tests/                   # あなたのテスト
└── .coderabbit.yaml         # CodeRabbit設定（オプション）
```

### 3. 基本的な使い方

```bash
# AI可用性チェック
bash tools/orchestrium/run lite check

# Lite Modeでオーケストレーション
bash tools/orchestrium/run lite orchestrate "機能の実装"

# フルオーケストレーション
source tools/orchestrium/scripts/orchestrate/orchestrate-multi-ai.sh
multi-ai-full-orchestrate "複雑な機能の実装"

# TDDサイクル
source tools/orchestrium/scripts/tdd/tdd-multi-ai.sh
tdd-multi-ai-cycle "新機能"

# レビュー
bash tools/orchestrium/scripts/review-dispatcher.sh
```

### 4. 便利なエイリアス設定

プロジェクトの `.bashrc` や `Makefile` に追加:

```bash
# .bashrc または プロジェクトの setup.sh
export ORCHESTRIUM_ROOT="$(git rev-parse --show-toplevel)/tools/orchestrium"

alias ai-check="bash \$ORCHESTRIUM_ROOT/run lite check"
alias ai-orchestrate="bash \$ORCHESTRIUM_ROOT/run lite orchestrate"
alias ai-review="bash \$ORCHESTRIUM_ROOT/scripts/review-dispatcher.sh"

# オーケストレーター関数のロード
ai-load() {
    source "$ORCHESTRIUM_ROOT/scripts/orchestrate/orchestrate-multi-ai.sh"
    source "$ORCHESTRIUM_ROOT/scripts/tdd/tdd-multi-ai.sh"
    echo "Multi-AI Orchestrium loaded!"
}
```

```makefile
# Makefile
ORCHESTRIUM := tools/orchestrium

.PHONY: ai-check ai-review ai-orchestrate

ai-check:
	bash $(ORCHESTRIUM)/run lite check

ai-review:
	bash $(ORCHESTRIUM)/scripts/review-dispatcher.sh

ai-orchestrate:
	@read -p "Task: " task; \
	bash $(ORCHESTRIUM)/run lite orchestrate "$$task"
```

### 5. 新しいチームメンバーのセットアップ

```bash
# 方法1: クローン時に --recursive を使用
git clone --recursive https://github.com/YOUR_ORG/your-project.git

# 方法2: クローン後に初期化
git clone https://github.com/YOUR_ORG/your-project.git
cd your-project
git submodule init
git submodule update

# 方法3: 一括コマンド
git submodule update --init --recursive
```

### 6. Submoduleの更新

```bash
# 最新版に更新
cd tools/orchestrium
git fetch origin
git checkout v4.1.0  # 新バージョン
cd ../..

# 変更をコミット
git add tools/orchestrium
git commit -m "chore: Update multi-ai-orchestrium to v4.1.0"

# または、最新のmainを追跡（開発環境向け）
git submodule update --remote tools/orchestrium
```

### 7. Submoduleのバージョン確認

```bash
# 現在のバージョン確認
cd tools/orchestrium
git describe --tags --always
git log -1 --oneline

# 利用可能なタグ一覧
git tag -l
```

---

## Git Subtree

履歴を統合したい場合の代替方式。

### 初期セットアップ

```bash
# Subtreeとして追加
git subtree add --prefix=tools/orchestrium \
    https://github.com/YOUR_ORG/multi-ai-orchestrium.git \
    v4.0.0 --squash
```

### 更新

```bash
# 最新版をプル
git subtree pull --prefix=tools/orchestrium \
    https://github.com/YOUR_ORG/multi-ai-orchestrium.git \
    v4.1.0 --squash
```

**注意**: Subtreeはシンプルですが、更新時にコンフリクトが発生しやすいです。

---

## 直接コピー

最もシンプルだが、更新管理が難しい方式。

```bash
# リポジトリをクローンしてコピー
git clone https://github.com/YOUR_ORG/multi-ai-orchestrium.git /tmp/orchestrium
cp -r /tmp/orchestrium tools/orchestrium
rm -rf tools/orchestrium/.git
rm -rf /tmp/orchestrium

# コミット
git add tools/orchestrium
git commit -m "chore: Add multi-ai-orchestrium (v4.0.0)"
```

**警告**: この方式では更新追跡ができません。バージョン情報を手動で管理してください。

---

## CI/CD設定

### GitHub Actions

```yaml
# .github/workflows/ci.yml
name: CI with Multi-AI Orchestrium

on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout with submodules
        uses: actions/checkout@v4
        with:
          submodules: recursive  # 重要！

      - name: Check AI tools
        run: bash tools/orchestrium/run lite check

      - name: Run AI-assisted review (optional)
        if: github.event_name == 'pull_request'
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
        run: |
          bash tools/orchestrium/scripts/review-dispatcher.sh --dry-run
```

### GitLab CI

```yaml
# .gitlab-ci.yml
variables:
  GIT_SUBMODULE_STRATEGY: recursive  # 重要！

stages:
  - check
  - review

check-ai-tools:
  stage: check
  script:
    - bash tools/orchestrium/run lite check

ai-review:
  stage: review
  only:
    - merge_requests
  script:
    - bash tools/orchestrium/scripts/review-dispatcher.sh --dry-run
```

### CircleCI

```yaml
# .circleci/config.yml
version: 2.1

jobs:
  build:
    docker:
      - image: cimg/base:stable
    steps:
      - checkout
      - run:
          name: Initialize submodules
          command: git submodule update --init --recursive
      - run:
          name: Check AI tools
          command: bash tools/orchestrium/run lite check
```

---

## トラブルシューティング

### Q: Submoduleが空のディレクトリになっている

```bash
# 解決策
git submodule update --init --recursive
```

### Q: Submoduleが "detached HEAD" 状態になる

これは正常な動作です。Submoduleは特定のコミットに固定されるため、常にdetached HEAD状態になります。

```bash
# 現在の状態確認
cd tools/orchestrium
git status
# "HEAD detached at v4.0.0" などと表示される

# 新しいバージョンに移動したい場合
git checkout v4.1.0
cd ../..
git add tools/orchestrium
git commit -m "chore: Update orchestrium to v4.1.0"
```

### Q: チームメンバーが submodule を初期化し忘れる

`.gitconfig` にエイリアスを追加:

```bash
git config --global alias.clone-all 'clone --recursive'
```

または、プロジェクトの `README.md` に明記:

```markdown
## セットアップ

\`\`\`bash
git clone --recursive https://github.com/YOUR_ORG/your-project.git
# または
git clone https://github.com/YOUR_ORG/your-project.git && cd your-project && git submodule update --init --recursive
\`\`\`
```

### Q: CI/CDでsubmoduleがチェックアウトされない

各CI/CDプラットフォームのsubmodule設定を確認:
- GitHub Actions: `submodules: recursive`
- GitLab CI: `GIT_SUBMODULE_STRATEGY: recursive`
- CircleCI: 手動で `git submodule update --init --recursive`

### Q: Submoduleの変更を誤ってコミットしてしまった

```bash
# 元のコミットに戻す
cd tools/orchestrium
git checkout <original-commit-hash>
cd ../..
git add tools/orchestrium
git commit -m "fix: Revert orchestrium to original version"
```

### Q: 複数のSubmoduleを一括更新したい

```bash
# 全Submoduleを最新化
git submodule update --remote --merge

# または特定のブランチを追跡
git config -f .gitmodules submodule.tools/orchestrium.branch main
git submodule update --remote
```

---

## ベストプラクティス

### 1. バージョンタグを使用

```bash
# 推奨: タグでバージョン固定
cd tools/orchestrium
git checkout v4.0.0

# 非推奨: mainブランチを直接追跡（本番環境では危険）
git checkout main
```

### 2. 更新ログを残す

```bash
# 更新時のコミットメッセージに変更内容を記載
git commit -m "chore: Update multi-ai-orchestrium v4.0.0 -> v4.1.0

Changes:
- Added AsyncThink support
- Fixed Lite Mode bug
- Improved performance by 20%

See: https://github.com/YOUR_ORG/multi-ai-orchestrium/releases/tag/v4.1.0"
```

### 3. .gitmodulesを確認

```ini
# .gitmodules
[submodule "tools/orchestrium"]
    path = tools/orchestrium
    url = https://github.com/YOUR_ORG/multi-ai-orchestrium.git
    branch = main  # オプション: 追跡ブランチ
```

### 4. セキュリティ考慮

```bash
# プライベートリポジトリの場合、SSHを使用
git submodule add git@github.com:YOUR_ORG/multi-ai-orchestrium.git tools/orchestrium
```

---

## 将来構想: npxラッパー

現在はGit Submoduleが推奨ですが、将来的にはnpm経由での導入もサポート予定です。

### 想定される使用方法

```bash
# インストール不要で即実行（将来）
npx multi-ai-orchestrium lite check
npx multi-ai-orchestrium orchestrate "タスク"

# グローバルインストール（将来）
npm install -g multi-ai-orchestrium
mai lite check  # エイリアスコマンド
```

### 技術的な実装案

```
multi-ai-orchestrium/          # npmパッケージ
├── package.json               # bin定義
├── bin/
│   └── mai.js                 # Node.jsエントリーポイント
└── lib/
    └── ... (Bashスクリプト群を同梱)
```

```javascript
// bin/mai.js (シンプルなラッパー)
#!/usr/bin/env node
const { spawn } = require('child_process');
const path = require('path');

const scriptPath = path.join(__dirname, '../lib/run');
spawn('bash', [scriptPath, ...process.argv.slice(2)], { stdio: 'inherit' });
```

### Submodule vs npxラッパー比較

| 観点 | Submodule（現在） | npxラッパー（将来） |
|-----|------------------|-------------------|
| 導入の簡単さ | 中 | ◎ 最高 |
| バージョン固定 | ◎ | ○（package.jsonで可） |
| オフライン利用 | ◎ | △ |
| CI/CD | 要設定 | 簡単 |
| 保守コスト | 低 | 中（npm公開管理） |

### 実装トリガー

以下の条件が揃った場合にnpxラッパーを実装予定:

1. **利用者増加**: 「もっと手軽に試したい」というフィードバック
2. **安定性確保**: コアAPIの安定化完了
3. **保守体制**: npm公開・更新の運用フロー確立

> **Note**: Submoduleとnpxラッパーは共存可能です。プロジェクトに組み込む場合はSubmodule、一時的な利用やお試しにはnpxという使い分けを想定しています。

---

## 次のステップ

導入後は以下のドキュメントを参照:

- **[BEST_PRACTICES.md](BEST_PRACTICES.md)** - ベストプラクティス & 機能組み合わせ
- **[LITE_MODE_GUIDE.md](LITE_MODE_GUIDE.md)** - Lite Mode詳細ガイド
- **[REVIEW_SYSTEM_GUIDE.md](REVIEW_SYSTEM_GUIDE.md)** - レビューシステム詳細

---

**作成者**: Multi-AI Orchestrium Team
**最終更新**: 2025-12-01
