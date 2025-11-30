  テストスイート一覧: tests/test-workflow-execution-actual.sh

  実行コマンド:
  WRAPPER_NON_INTERACTIVE=1 TDD_NON_INTERACTIVE=1 bash tests/test-workflow-execution-actual.sh all 1.0

  全12フェーズ・29テスト

  | Phase | テスト    | ワークフロー関数                         |
  |-------|--------|----------------------------------|
  | 1     | Test 1 | multi-ai-speed-prototype         |
  | 1     | Test 2 | multi-ai-discuss-before          |
  | 2     | Test 1 | multi-ai-full-orchestrate        |
  | 3     | Test 1 | multi-ai-quad-review             |
  | 4     | Test 1 | multi-ai-enterprise-quality      |
  | 4     | Test 2 | multi-ai-review-after            |
  | 4     | Test 3 | multi-ai-consensus-review        |
  | 5     | Test 1 | multi-ai-hybrid-development      |
  | 5     | Test 2 | multi-ai-chatdev-develop         |
  | 5     | Test 3 | multi-ai-coa-analyze             |
  | 6     | Test 1 | multi-ai-collaborative-planning  |
  | 6     | Test 2 | multi-ai-collaborative-testing   |
  | 7     | Test 1 | tdd-multi-ai-cycle               |
  | 7     | Test 2 | tdd-multi-ai-fast                |
  | 8     | Test 1 | multi-ai-code-review             |
  | 8     | Test 2 | multi-ai-coderabbit-review       |
  | 8     | Test 3 | multi-ai-dual-review             |
  | 8     | Test 4 | multi-ai-quad-review             |
  | 9     | Test 1 | multi-ai-speed-prototype (retry) |
  | 9     | Test 2 | multi-ai-discuss-before (retry)  |
  | 10    | Test 1 | multi-ai-full-review             |
  | 11    | Test 1 | tdd-multi-ai-plan                |
  | 11    | Test 2 | tdd-multi-ai-red                 |
  | 11    | Test 3 | tdd-multi-ai-green               |
  | 11    | Test 4 | tdd-multi-ai-refactor            |
  | 11    | Test 5 | tdd-multi-ai-review              |
  | 12    | Test 1 | pair-multi-ai-driver             |
  | 12    | Test 2 | pair-multi-ai-navigator          |
  | 12    | Test 3 | multi-ai-simple-fork-join        |

  ---
  個別フェーズ実行

  # 特定フェーズのみ実行
  bash tests/test-workflow-execution-actual.sh phase1 1.0
  bash tests/test-workflow-execution-actual.sh phase7 1.0  # TDD系
  bash tests/test-workflow-execution-actual.sh phase12 1.0 # ペアプログラミング系

---
## 最新実行結果 (2025-11-30)

| 指標 | 値 |
|------|-----|
| **成功率** | 93.1% (27/29) |
| **総実行時間** | 約5.5時間 |
| **失敗テスト** | speed-prototype (Phase 1, 9) |

### 詳細結果

| Phase | 結果 | 備考 |
|:-----:|:----:|------|
| 1 | 1/2 | speed-prototype FAIL |
| 2 | 1/1 | ✅ |
| 3 | 1/1 | ✅ |
| 4 | 3/3 | ✅ |
| 5 | 3/3 | ✅ |
| 6 | 2/2 | ✅ |
| 7 | 2/2 | ✅ |
| 8 | 4/4 | ✅ |
| 9 | 1/2 | speed-prototype (retry) FAIL |
| 10 | 1/1 | ✅ |
| 11 | 5/5 | ✅ |
| 12 | 3/3 | ✅ |

詳細は `TEST_FAILURE_ANALYSIS_REPORT.md` を参照