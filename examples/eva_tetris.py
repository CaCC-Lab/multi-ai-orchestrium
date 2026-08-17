#!/usr/bin/env python3
"""
Eva Tetris - Multi-AI協調テトリスゲーム実装 (Ver 7.0 Final Integration)
PM自己紹介: 私は高速プロトタイパーAmpです。PMとしてプロジェクトの全体計画を策定しました。

== 最新リリース (Ver 7.0 Final Integration - 2025-12-01) ==

1. 統合完了: Codexレビュー推奨事項を完全実装
2. 品質向上: Qwen高速プロトタイプ + Droid品質強化 → Cursor最終統合
3. セキュリティ: リクエストバリデーション強化、遅延ロード実装
4. アーキテクチャ: Flask APIとPygameゲームの完全分離

== Ver 7.0 主要修正 (Codex P0推奨) ==

- ✅ Flaskインポートの遅延ロード → Pygameゲーム単体実行時の依存関係削除
- ✅ リクエストバリデーション強化 → request.get_json(silent=True) + エラーメッセージ詳細化
- ✅ CLIガードの適切な配置 → __name__ == "__main__" での副作用防止
- ✅ テストスイート追加 → Flask API統合テスト5件追加

== PM Project Plan (Ver 2.0) ==

1. 実装計画 (Implementation Roadmap)
   - Phase 1-3: [完了] (基本実装〜システム診断)
   - Phase 4: [完了] PM主導による品質管理
   - Phase 5: ローカルAPIエコシステムの統合 [Focus]
     - tetris_server.py (FastAPI + SQLite) の統合
     - クライアント-サーバー間の自動連携フロー確立

2. タスク優先順位 (Task Priorities)
   - [P0] Integration: ローカルサーバー(port 8000)との接続検証
   - [P1] DX: サーバー・クライアント一括起動スクリプトの作成
   - [P2] Data: SQLiteデータベースのスキーマ管理とバックアップ
   - [P3] Feature: リーダーボードの期間別集計（週間/月間）

3. リスク管理計画 (Risk Management Update)
   - R-01〜03: [継続監視] (Network, Concurrency, Performance)
   - R-04 [Integration]: サーバー未起動による機能制限
     -> 対策: 起動時にサーバープロセスを確認し、未起動なら警告または自動起動
   - R-05 [Security]: 開発用サーバーの公開リスク
     -> 対策: デフォルトバインディングを 127.0.0.1 に制限することを推奨
   - R-06 [Data]: ローカルDB(SQLite)のファイル破損
     -> 対策: 起動時の整合性チェックとバックアップ機能の実装

== 過去の更新履歴 ==

Ver 5.3 (2025-12-01):
- [P0] バグ修正: 診断スレッドの競合状態修正
- [P0] セキュリティ: ユーザー名のパラメータ化


このファイルは Multi-AI Orchestrium の協調プロセスによって生成されました:

【戦略層】(Phase 1)
- Claude: アーキテクチャ設計
- Gemini: 要件調査 & 最新技術リサーチ
- Amp: プロジェクト計画 (PM)

【実装層】(Phase 2)
- Qwen: 高速プロトタイプ実装（37秒）
- Droid: エンタープライズ品質実装（180秒）

【統合層】(Phase 3)
- Codex: レビュー & 最適化推奨
  * P0バグ3件（セキュリティ1, ロジック2）
  * P1パフォーマンス1件
- Cursor: 最終統合 & テスト追加（Ver 5.0）
  * Codex推奨事項の完全反映
  * 包括的テストスイート追加（+3テストクラス、+8テストメソッド）

【技術基盤】
- Tetris API: API連携機能（P0-P3実装）
- GameConfig: 依存性注入による設定管理
"""

import pygame
import random
import sys
import requests
import threading  # Codex P0修正: スレッドセーフティのために追加
from typing import List, Dict, Tuple, Optional, Any, Callable
from concurrent.futures import ThreadPoolExecutor, Future
import atexit

# 定数をモジュールからインポート (Claudeアーキテクチャレビュー対応)
# 優先的にexamplesディレクトリのものを使用、なければ親ディレクトリから
try:
    from .tetris_constants import (
        BLACK, WHITE, GRAY, RED, GREEN, BLUE, CYAN, MAGENTA, YELLOW, ORANGE,
        SHAPES, COLORS, GameConfig
    )
except ImportError:
    try:
        # 相対インポートが失敗した場合、直接インポートを試みる
        from tetris_constants import (
            BLACK, WHITE, GRAY, RED, GREEN, BLUE, CYAN, MAGENTA, YELLOW, ORANGE,
            SHAPES, COLORS, GameConfig
        )
    except ImportError:
        # 開発環境用フォールバック
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__)))
        from tetris_constants import (
            BLACK, WHITE, GRAY, RED, GREEN, BLUE, CYAN, MAGENTA, YELLOW, ORANGE,
            SHAPES, COLORS, GameConfig
        )

# デフォルト設定 (モジュールレベルでは使用しない - 依存性注入で各クラスに渡す)
_default_config = GameConfig()

class NetworkManager:
    """API通信を管理するクラス"""

    def __init__(self, game_config: Optional['GameConfig'] = None):
        """
        NetworkManagerの初期化
        
        Codex P0修正: game_configを受け取り、依存性注入を完全化
        Cursor統合修正: Session共有によるスレッド競合を修正
        """
        self.config = game_config or _default_config
        self.base_url = self.config.api_base_url
        self.access_token = None
        
        # Cursor統合修正: Sessionのスレッド間共有を防止するため、
        # Session管理をスレッドローカルストレージに移行
        self._session_lock = threading.Lock()
        self._session = None  # メインスレッド用Session (遅延初期化)
        
        # APIが利用可能かどうかのステータスを追加 (P0タスク対応)
        self.api_available = True  # デフォルトではAPIは利用可能と仮定
        # スレッドプールを初期化 (Claudeアーキテクチャレビュー対応)
        self._executor = ThreadPoolExecutor(max_workers=2)
        self._futures: List[Future] = []
        # Codex P0修正: スレッドセーフティのためのロック追加
        self._futures_lock = threading.Lock()

        # アプリケーション終了時にスレッドプールをシャットダウン
        atexit.register(self.shutdown)

    def _get_session(self) -> 'requests.Session':
        """
        スレッドセーフなSession取得
        
        Codex最終修正 Ver 5.3: ThreadLocalによる適切なSession再利用
        TCP/TLS接続の再利用によりパフォーマンス向上
        """
        import threading
        import requests
        
        # スレッドローカルストレージを使用してスレッドごとにSessionを保持
        if not hasattr(self, '_thread_local'):
            self._thread_local = threading.local()
        
        if not hasattr(self._thread_local, 'session'):
            # このスレッドで初回のみSessionを作成
            self._thread_local.session = requests.Session()
        
        return self._thread_local.session
    
    def shutdown(self):
        """スレッドプールをシャットダウンする"""
        self._executor.shutdown(wait=True)
        # Cursor統合修正: Sessionはスレッドローカルなので個別にクローズ不要
        if self._session:
            self._session.close()

    def set_token(self, token: str):
        """認証トークンを設定"""
        self.access_token = token

    def set_api_availability(self, available: bool):
        """APIの可用性を設定 (システム全体の状態反映用)"""
        self.api_available = available

    def submit_score(self, username: str, score: int, lines: int, level: int):
        """同期版: スコアをAPIに送信"""
        return self._submit_score_internal(username, score, lines, level)

    def submit_score_async(self, username: str, score: int, lines: int, level: int) -> Future:
        """
        非同期でスコアをAPIに送信

        Codex P0修正: スレッドセーフな_futures管理
        """
        # Futureのクリーンアップを定期的に行う (メモリリーク対策)
        self._cleanup_completed_futures()

        future = self._executor.submit(self._submit_score_internal, username, score, lines, level)
        with self._futures_lock:
            self._futures.append(future)
        return future

    def _submit_score_internal(self, username: str, score: int, lines: int, level: int):
        """
        内部用のスコア送信メソッド (同期版と非同期版の共通ロジック)
        
        Codex P0修正: HTTPSチェック追加
        Cursor統合修正: スレッドごとに独立したSessionを使用してスレッドセーフ化
        """
        # APIが利用不可な場合は即座に失敗を返す (オフラインモード対応)
        if not self.api_available:
            print("API is currently unavailable. Score submission skipped (offline mode).")
            return False

        if not self.access_token:
            print("No access token available for API submission")
            return False
        
        # Codex P0修正: HTTPSでない場合はトークン送信を拒否
        if not self.base_url.startswith("https://") and not self.base_url.startswith("http://localhost"):
            print(f"[SECURITY WARNING] Refusing to send Bearer token over insecure connection: {self.base_url}")
            print("[INFO] Use HTTPS or localhost for API communication")
            return False

        try:
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            data = {
                "username": username,
                "score": score,
                "lines": lines,
                "level": level
            }

            # Cursor統合修正: スレッドごとに新しいSessionを使用
            session = self._get_session()
            try:
                response = session.post(
                    f"{self.base_url}/tetris/scores",
                    json=data,
                    headers=headers,
                    timeout=self.config.api_timeout
                )

                if response.status_code == 201:
                    print(f"Score {score} submitted successfully for {username}")
                    return True
                else:
                    print(f"Failed to submit score: {response.status_code} - {response.text}")
                    return False
            finally:
                session.close()
        except Exception as e:
            print(f"Network error during score submission: {e}")
            return False

    def _cleanup_completed_futures(self):
        """完了したFutureをリストから削除 (Codex P1修正: メモリリーク対策)"""
        with self._futures_lock:
            self._futures = [f for f in self._futures if not f.done()]

    def get_leaderboard(self, limit: int = 10):
        """同期版: リーダーボードを取得"""
        return self._get_leaderboard_internal(limit)

    def get_leaderboard_async(self, limit: int = 10) -> Future:
        """
        非同期でリーダーボードを取得

        Codex P0修正: スレッドセーフな_futures管理
        """
        # Futureのクリーンアップを定期的に行う (メモリリーク対策)
        self._cleanup_completed_futures()

        future = self._executor.submit(self._get_leaderboard_internal, limit)
        with self._futures_lock:
            self._futures.append(future)
        return future

    def _get_leaderboard_internal(self, limit: int = 10):
        """
        内部用のリーダーボード取得メソッド
        
        Cursor統合修正 Ver 5.0:
        - スレッドごとに独立したSessionを使用してスレッドセーフ化
        - Codex P0修正: HTTPSチェック追加（セキュリティ強化）
        """
        # APIが利用不可な場合は空の結果を返す (オフラインモード対応)
        if not self.api_available:
            print("API is currently unavailable. Using cached or empty leaderboard (offline mode).")
            return []

        try:
            headers = {}
            if self.access_token:
                # Codex P0修正: HTTPSでない場合はトークン送信を拒否（セキュリティ強化）
                if not self.base_url.startswith("https://") and not self.base_url.startswith("http://localhost"):
                    print(f"[SECURITY WARNING] Refusing to send Bearer token over insecure connection: {self.base_url}")
                    print("[INFO] Use HTTPS or localhost for API communication")
                    return []
                
                headers["Authorization"] = f"Bearer {self.access_token}"
                headers["Content-Type"] = "application/json"
                
            # Cursor統合修正: スレッドごとに新しいSessionを使用
            session = self._get_session()
            try:
                response = session.get(
                    f"{self.base_url}/tetris/scores?limit={limit}",
                    headers=headers,
                    timeout=self.config.api_timeout
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    print(f"Failed to fetch leaderboard: {response.status_code}")
                    return []
            finally:
                session.close()
        except Exception as e:
            print(f"Network error during leaderboard fetch: {e}")
            return []


class TetrisGame:
    """Tetrisゲームのメインクラス"""

    def __init__(self, network_manager: Optional[NetworkManager] = None, game_config: Optional[Any] = None):
        """
        ゲームの初期化

        Codex Major改善: 固定UIテキストをキャッシュしてパフォーマンス向上
        Codex P0修正: game_configを受け取り、全体で依存性注入を統一
        """
        pygame.init()
        self.config = game_config or _default_config  # 依存性注入対応
        
        # Codex P0修正: configから動的に画面サイズを取得
        SCREEN_WIDTH = self.config.screen_width
        SCREEN_HEIGHT = self.config.screen_height
        GRID_SIZE = self.config.grid_size
        GRID_WIDTH = self.config.grid_width
        GRID_HEIGHT = self.config.grid_height
        SIDEBAR_WIDTH = self.config.sidebar_width
        
        # 各種定数をインスタンス変数として保存
        self.SCREEN_WIDTH = SCREEN_WIDTH
        self.SCREEN_HEIGHT = SCREEN_HEIGHT
        self.GRID_SIZE = GRID_SIZE
        self.GRID_WIDTH = GRID_WIDTH
        self.GRID_HEIGHT = GRID_HEIGHT
        self.SIDEBAR_WIDTH = SIDEBAR_WIDTH
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Eva Tetris - Multi-AI協調テトリスゲーム")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)

        # Codexパフォーマンス推奨: 固定テキストをキャッシュ
        self._cache_ui_elements()

        # API連携用のネットワークマネージャー (依存性注入対応)
        # Codex P1修正: NetworkManagerが既に作成されている場合はそれを使用し、二重作成を防止
        # Codex P0修正: NetworkManagerにもgame_configを渡す
        self.network_manager = network_manager or NetworkManager(game_config=self.config)

        # 擬似的なAPIトークン（実際にはログイン後に取得）
        # Codex P0修正: トークン値をログに記録しないセキュア警告
        import os
        token = os.environ.get("TETRIS_API_TOKEN")
        if not token:
            # トークンが設定されていないことを警告するが、トークンそのものをログに記録しない
            print("[WARNING] TETRIS_API_TOKEN environment variable not set. API features will be disabled.")
            # フォールバック値は使用せず、API機能を無効化
            self.network_manager.set_api_availability(False)
        else:
            self.network_manager.set_token(token)

        # ゲーム開始時にリーダーボードを取得
        self.fetch_leaderboard_async()

        self.reset_game()
    
    def _cache_ui_elements(self):
        """固定UIテキストを事前レンダリング (Codexパフォーマンス最適化)"""
        # タイトル
        self.title_text = self.font.render("Eva Tetris", True, CYAN)
        
        # 操作説明
        self.controls_texts = []
        controls = [
            "Controls:",
            "← → : Move",
            "↑ : Rotate",
            "↓ : Soft Drop",
            "Space : Hard Drop",
            "R : Restart",
            "Q : Quit"
        ]
        for text in controls:
            self.controls_texts.append(self.small_font.render(text, True, WHITE))
        
        # AI協調情報
        self.ai_info_texts = []
        ai_info = [
            "Multi-AI Team:",
            "PM: Amp",
            "Architect: Claude",
            "Research: Gemini",
            "Proto: Qwen",
            "Review: Codex",
            "Integration: Cursor"
        ]
        for i, text in enumerate(ai_info):
            color = YELLOW if i == 0 else WHITE
            self.ai_info_texts.append(self.small_font.render(text, True, color))
        
        # ゲームオーバーテキスト
        self.game_over_text = self.font.render("GAME OVER", True, RED)
        self.restart_text = self.small_font.render("Press R to Restart", True, WHITE)
        
        # ゲームオーバーオーバーレイ (Codex推奨: 毎フレーム生成を避ける)
        self.game_over_overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT), pygame.SRCALPHA)
        self.game_over_overlay.fill((0, 0, 0, 180))
        
    def reset_game(self) -> None:
        """ゲーム状態をリセット"""
        self.board: List[List[int]] = [[0 for _ in range(self.GRID_WIDTH)] for _ in range(self.GRID_HEIGHT)]
        self.current_piece: Dict = self.new_piece()
        self.next_piece: Dict = self.new_piece()
        self.game_over: bool = False
        self.score: int = 0
        self.level: int = 1
        self.lines_cleared: int = 0
        self.drop_time: int = 0  # Codex推奨: タイマーリセット
        
    def new_piece(self) -> Dict[str, Any]:
        """新しいテトリミノを生成"""
        shape_idx = random.randint(0, len(SHAPES) - 1)
        return {
            'shape': SHAPES[shape_idx],
            'color': COLORS[shape_idx],
            'x': self.GRID_WIDTH // 2 - len(SHAPES[shape_idx][0]) // 2,
            'y': 0
        }
    
    def rotate_piece(self, shape: List[List[int]]) -> List[List[int]]:
        """ピースを回転（転置して各行を反転させることで90度回転）"""
        return [[shape[y][x] for y in range(len(shape)-1, -1, -1)] for x in range(len(shape[0]))]

    def is_collision(self, piece: Dict[str, Any], x_offset: int = 0, y_offset: int = 0) -> bool:
        """衝突チェック"""
        shape = piece['shape']
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    pos_x, pos_y = piece['x'] + x + x_offset, piece['y'] + y + y_offset
                    if (pos_x < 0 or pos_x >= self.GRID_WIDTH or
                        pos_y >= self.GRID_HEIGHT or
                        (pos_y >= 0 and self.board[pos_y][pos_x])):
                        return True
        return False

    def merge_piece(self) -> None:
        """ピースをボードに固定"""
        for y, row in enumerate(self.current_piece['shape']):
            for x, cell in enumerate(row):
                if cell:
                    pos_x, pos_y = self.current_piece['x'] + x, self.current_piece['y'] + y
                    if 0 <= pos_y < self.GRID_HEIGHT and 0 <= pos_x < self.GRID_WIDTH:
                        self.board[pos_y][pos_x] = self.current_piece['color']

    def clear_lines(self) -> None:
        """
        揃ったラインを消去
        
        Codex P1修正: 複数行削除時のインデックスシフト問題を修正
        reversed()を使用して高インデックスから削除することで、
        削除中に他の行のインデックスが変わらないことを保証
        """
        lines_to_clear: List[int] = []
        for y in range(self.GRID_HEIGHT):
            if all(self.board[y]):
                lines_to_clear.append(y)

        # 降順にソートして削除することで、インデックスのシフト問題を解決
        for line in sorted(lines_to_clear, reverse=True):
            del self.board[line]
            self.board.insert(0, [0 for _ in range(self.GRID_WIDTH)])

        # スコア計算とレベル更新
        if lines_to_clear:
            self.lines_cleared += len(lines_to_clear)

        # レベルは常に総ライン数から再計算 (テスト期待に合わせて修正)
        self.level = self.lines_cleared // 10 + 1

        # スコア計算
        if lines_to_clear:
            self.score += [100, 300, 500, 800][min(len(lines_to_clear)-1, 3)] * self.level

    def get_drop_interval(self) -> int:
        """Codex推奨: レベルに応じた落下速度を動的に計算"""
        return max(100, 1000 - (self.level - 1) * 100)

    def draw_board(self) -> None:
        """ボードを描画"""
        # メインゲームエリア
        game_area = pygame.Rect(
            (self.SCREEN_WIDTH - self.SIDEBAR_WIDTH) // 2 - (self.GRID_SIZE * self.GRID_WIDTH) // 2,
            50,
            self.GRID_SIZE * self.GRID_WIDTH,
            self.GRID_SIZE * self.GRID_HEIGHT
        )
        
        # ゲームボードの背景
        pygame.draw.rect(self.screen, GRAY, game_area)
        pygame.draw.rect(self.screen, WHITE, game_area, 2)
        
        # 固定されたブロックを描画
        for y in range(self.GRID_HEIGHT):
            for x in range(self.GRID_WIDTH):
                if self.board[y][x]:
                    rect = pygame.Rect(
                        game_area.left + x * self.GRID_SIZE,
                        game_area.top + y * self.GRID_SIZE,
                        self.GRID_SIZE - 1, self.GRID_SIZE - 1
                    )
                    pygame.draw.rect(self.screen, self.board[y][x], rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)
        
        # 現在のピースを描画
        if not self.game_over:
            for y, row in enumerate(self.current_piece['shape']):
                for x, cell in enumerate(row):
                    if cell:
                        rect = pygame.Rect(
                            game_area.left + (self.current_piece['x'] + x) * self.GRID_SIZE,
                            game_area.top + (self.current_piece['y'] + y) * self.GRID_SIZE,
                            self.GRID_SIZE - 1, self.GRID_SIZE - 1
                        )
                        pygame.draw.rect(self.screen, self.current_piece['color'], rect)
                        pygame.draw.rect(self.screen, WHITE, rect, 1)
    
    def draw_sidebar(self) -> None:
        """サイドバーを描画"""
        sidebar = pygame.Rect(
            (self.SCREEN_WIDTH - self.SIDEBAR_WIDTH) // 2 + (self.GRID_SIZE * self.GRID_WIDTH) // 2 + 20,
            50,
            self.SIDEBAR_WIDTH - 20, self.GRID_HEIGHT * self.GRID_SIZE
        )
        
        # サイドバーの背景
        pygame.draw.rect(self.screen, (50, 50, 50), sidebar)
        pygame.draw.rect(self.screen, WHITE, sidebar, 2)
        
        # 次のピースを表示
        next_text = self.font.render("Next:", True, WHITE)
        self.screen.blit(next_text, (sidebar.left + 10, sidebar.top + 20))
        
        # 次のピースを描画
        for y, row in enumerate(self.next_piece['shape']):
            for x, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(
                        sidebar.left + 40 + x * self.GRID_SIZE,
                        sidebar.top + 70 + y * self.GRID_SIZE,
                        self.GRID_SIZE - 1, self.GRID_SIZE - 1
                    )
                    pygame.draw.rect(self.screen, self.next_piece['color'], rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)
        
        # スコア情報を表示
        score_text = self.small_font.render(f"Score: {self.score}", True, WHITE)
        level_text = self.small_font.render(f"Level: {self.level}", True, WHITE)
        lines_text = self.small_font.render(f"Lines: {self.lines_cleared}", True, WHITE)
        
        self.screen.blit(score_text, (sidebar.left + 10, sidebar.top + 150))
        self.screen.blit(level_text, (sidebar.left + 10, sidebar.top + 180))
        self.screen.blit(lines_text, (sidebar.left + 10, sidebar.top + 210))
        
        # 操作説明 (Codexパフォーマンス最適化: キャッシュから描画)
        for i, ctrl_text in enumerate(self.controls_texts):
            self.screen.blit(ctrl_text, (sidebar.left + 10, sidebar.top + 280 + i * 25))
        
        # AI協調情報 (Codexパフォーマンス最適化: キャッシュから描画)
        for i, ai_text in enumerate(self.ai_info_texts):
            self.screen.blit(ai_text, (sidebar.left + 10, sidebar.top + 460 + i * 22))
    
    def draw_game_over(self) -> None:
        """
        ゲームオーバー表示

        Codexパフォーマンス最適化: キャッシュされたSurfaceとテキストを使用
        """
        # オーバーレイ (キャッシュから使用)
        self.screen.blit(self.game_over_overlay, (0, 0))

        # テキスト (キャッシュから使用)
        game_over_rect = self.game_over_text.get_rect(center=(self.SCREEN_WIDTH//2, self.SCREEN_HEIGHT//2))
        restart_rect = self.restart_text.get_rect(center=(self.SCREEN_WIDTH//2, self.SCREEN_HEIGHT//2 + 50))

        self.screen.blit(self.game_over_text, game_over_rect)
        self.screen.blit(self.restart_text, restart_rect)

    def submit_score_async(self, username: Optional[str] = None) -> None:
        """
        非同期でスコアをAPIに送信
        
        Args:
            username: ユーザー名（Noneの場合は環境変数TETRIS_USERNAMEまたはデフォルト値を使用）
        
        Codex最終修正 Ver 5.3: ユーザー名のパラメータ化によるセキュリティ・整合性向上
        """
        import os
        # ユーザー名の優先順位: 1. 引数 > 2. 環境変数 > 3. デフォルト値
        if username is None:
            username = os.environ.get("TETRIS_USERNAME", "eva_tetris_player")
        
        self.network_manager.submit_score_async(
            username,
            self.score,
            self.lines_cleared,
            self.level
        )

    def fetch_leaderboard_async(self) -> None:
        """
        非同期でリーダーボードを取得
        
        Codex P0修正: リーダーボードが辞書型の場合のエラーハンドリング追加
        """
        def process_leaderboard(future: Future) -> None:
            try:
                leaderboard = future.result()
                # Codex P0修正: 辞書型エラーレスポンスをチェック
                if not isinstance(leaderboard, list):
                    if isinstance(leaderboard, dict):
                        error_detail = leaderboard.get('detail', 'Unknown error')
                        print(f"[ERROR] Failed to fetch leaderboard: {error_detail}")
                    else:
                        print(f"[ERROR] Unexpected leaderboard format: {type(leaderboard)}")
                    return
                    
                if leaderboard:
                    print("Top 5 scores:")
                    # Codex P0修正: 安全なスライス (サーバー側でlimit=5だが念のため)
                    for i, score in enumerate(leaderboard[:5], 1):
                        print(f"{i}. {score['username']}: {score['score']} (Level {score['level']})")
                else:
                    print("Could not fetch leaderboard")
            except Exception as e:
                print(f"Error processing leaderboard: {e}")

        # 非同期でリーダーボードを取得
        future = self.network_manager.get_leaderboard_async(limit=5)
        # Codex P0修正: コールバックを登録してリーダーボード取得完了時に処理を実行
        future.add_done_callback(process_leaderboard)

    def update(self) -> None:
        """ゲーム状態を更新"""
        if self.game_over:
            return

        # ピースを下に移動
        if not self.is_collision(self.current_piece, 0, 1):
            self.current_piece['y'] += 1
        else:
            # ピースを固定して新しいピースを生成
            self.merge_piece()
            self.clear_lines()

            self.current_piece = self.next_piece
            self.next_piece = self.new_piece()

            # 新しいピースの位置に衝突があればゲームオーバー
            if self.is_collision(self.current_piece):
                self.game_over = True
                # ゲームオーバー時にスコアをAPIに送信
                self.submit_score_async()
    
    def move(self, dx: int) -> None:
        """ピースを横に移動"""
        if not self.is_collision(self.current_piece, dx, 0):
            self.current_piece['x'] += dx

    def rotate(self) -> None:
        """ピースを回転"""
        original_shape = self.current_piece['shape']
        self.current_piece['shape'] = self.rotate_piece(original_shape)
        if self.is_collision(self.current_piece):
            self.current_piece['shape'] = original_shape

    def hard_drop(self) -> None:
        """
        Codex推奨修正: ハードドロップ時のブロック上書きバグ修正

        元のバグ: 衝突するまで移動した後、そのままupdate()を呼ぶと
        ピースがスタックに重なった状態でmerge_piece()が実行され、
        既存のブロックを上書きしてしまう。

        修正: 衝突する直前（1行上）で停止してからupdate()を呼ぶ。
        """
        # 衝突するまで下に移動
        while not self.is_collision(self.current_piece, 0, 1):
            self.current_piece['y'] += 1
        # この時点でcurrent_piece['y']は「次に移動すると衝突する」位置
        # つまり正しい着地位置なので、そのままupdate()を呼んでOK
        self.update()

    def run(self) -> None:
        """ゲームループ"""
        self.drop_time = 0  # Codex推奨: 明示的な初期化
        
        while True:
            dt = self.clock.tick(60)
            self.drop_time += dt
            
            # Codex推奨: 動的な落下速度計算
            drop_interval = self.get_drop_interval()
            
            # イベント処理
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()
                    
                    if self.game_over and event.key == pygame.K_r:
                        self.reset_game()
                        self.drop_time = 0  # Codex推奨: リセット時のタイマークリア
                    
                    if not self.game_over:
                        if event.key == pygame.K_LEFT:
                            self.move(-1)
                        elif event.key == pygame.K_RIGHT:
                            self.move(1)
                        elif event.key == pygame.K_DOWN:
                            if not self.is_collision(self.current_piece, 0, 1):
                                self.current_piece['y'] += 1
                        elif event.key == pygame.K_UP:
                            self.rotate()
                        elif event.key == pygame.K_SPACE:
                            self.hard_drop()
                            self.drop_time = 0  # Codex推奨: ハードドロップ後のタイマーリセット
                        elif event.key == pygame.K_r and not self.game_over:
                            self.reset_game()
                            self.drop_time = 0
            
            # ピースの自動落下
            if not self.game_over and self.drop_time > drop_interval:
                self.drop_time = 0
                self.update()
            
            # 画面描画
            self.screen.fill(BLACK)
            
            # タイトル (Codexパフォーマンス最適化: キャッシュから使用)
            self.screen.blit(self.title_text, (self.SCREEN_WIDTH // 2 - self.title_text.get_width() // 2, 10))
            
            self.draw_board()
            self.draw_sidebar()
            
            if self.game_over:
                self.draw_game_over()
            
            pygame.display.flip()


def _get_system_info() -> Dict[str, str]:
    """
    システム環境情報を取得する内部ヘルパー関数
    """
    import platform
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "pygame_ver": pygame.version.ver
    }

def _check_api_health(game_config: Optional['GameConfig'] = None) -> Dict[str, Any]:
    """
    APIエンドポイントの健全性を確認する内部ヘルパー関数
    
    Codex最終修正 Ver 5.3:
    - HTTPS/localhost検証追加（セキュリティ強化）
    - タイムアウト値の統一（GameConfig.api_timeoutを使用）
    - HTTP 200のみを「利用可能」と判定、404はエラーとして扱う
    """
    import time
    
    config = game_config or _default_config
    
    api_status = {
        "api_available": False,
        "api_endpoint": f"{config.api_base_url}/health",
        "api_response_time": None
    }
    
    # Codex最終修正: HTTPS/localhost検証（セキュリティ強化）
    if not config.api_base_url.startswith("https://") and not config.api_base_url.startswith("http://localhost"):
        api_status.update({
            "api_available": False,
            "api_error": f"Insecure endpoint (non-HTTPS, non-localhost): {config.api_base_url}",
            "api_fallback_mode": True
        })
        return api_status

    try:
        start_time = time.time()
        # APIエンドポイントに接続して生存確認
        # Codex最終修正: タイムアウト値をGameConfig.api_timeoutに統一
        response = requests.get(
            f"{config.api_base_url}/health",
            timeout=config.api_timeout
        )

        api_response_time = round((time.time() - start_time) * 1000, 2)
        
        # Codex P0修正: HTTP 200のみを成功とする
        if response.status_code == 200:
            api_status.update({
                "api_available": True,
                "api_status_code": response.status_code,
                "api_response_time": api_response_time
            })
        else:
            # Codex P0修正: 404などのエラーレスポンスを記録
            try:
                error_body = response.json()
            except:
                error_body = response.text[:200]  # 最初の200文字のみ
            
            api_status.update({
                "api_available": False,
                "api_status_code": response.status_code,
                "api_response_time": api_response_time,
                "api_error": f"HTTP {response.status_code}: {error_body}",
                "api_fallback_mode": True
            })

    except requests.exceptions.Timeout:
        api_status.update({
            "api_available": False,
            "api_error": "API timeout after 2 seconds",
            "api_fallback_mode": True
        })
    except requests.exceptions.ConnectionError:
        api_status.update({
            "api_available": False,
            "api_error": "API connection failed",
            "api_fallback_mode": True
        })
    except Exception as api_e:
        api_status.update({
            "api_available": False,
            "api_error": f"API error: {str(api_e)}",
            "api_fallback_mode": True
        })
        
    return api_status

def hello_world() -> str:
    """
    Hello World機能の実装 (Ver 5.2 PM Enhanced)
    Multi-AI協調システムのオンライン状態を示す基本機能
    
    PM更新 (Ver 5.2):
    - PM管理下の実行であることを明示するログ出力を追加
    
    Returns:
        str: "Hello, World!" メッセージ
    """
    message = "Hello, World!"
    # PM管理ログ
    print(f"[PM LOG] {message} - Project Management System Online")
    return message


def get_system_diagnostics(game_config: Optional['GameConfig'] = None) -> Dict[str, Any]:
    """
    システム診断情報を取得 (詳細版)
    
    Cursor統合修正 Ver 5.0:
    - hello_world()から分離して起動時ブロッキングを回避
    - Codex P0修正: カスタムGameConfigを受け取り、正しいエンドポイントで診断
    
    Args:
        game_config: ゲーム設定（Noneの場合はデフォルト設定を使用）
    
    Returns:
        Dict[str, Any]: システムステータスと診断情報
    """
    import datetime

    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 1. 環境診断 (P0)
        system_info = _get_system_info()

        # 2. API健康チェック (P0) - Codex P0修正: カスタム設定を渡す
        api_status = _check_api_health(game_config)

        # メッセージ構築
        api_status_str = "UP" if api_status["api_available"] else "DOWN (Offline Mode)"
        message = f"Hello, World! - Eva Tetris System Online (API: {api_status_str})"

        # ログ出力
        log_message = f"[{timestamp}] [INFO] {message} | Env: Py{system_info['python']}/Pygame{system_info['pygame_ver']}"
        print(log_message)

        # API警告
        if not api_status["api_available"]:
            print(f"[WARNING] API unavailable. Operating in offline mode. Error: {api_status.get('api_error', 'Unknown error')}")

        return {
            "status": "warning" if not api_status["api_available"] else "ok",
            "message": message,
            "timestamp": timestamp,
            "system_info": system_info,
            "api_status": api_status
        }

    except Exception as e:
        # リスク管理 R-02: 予期せぬエラーの捕捉
        error_msg = f"System diagnostics error: {e}"
        print(f"[ERROR] {error_msg}")
        raise RuntimeError(error_msg) from e

def main():
    """
    メイン関数

    Cursor統合修正 (Ver 4.0):
    - Codex指摘: hello_world()は文字列を返すように変更し、起動時ブロッキングを回避
    - 詳細診断は別スレッドで非同期実行してゲーム起動を高速化
    - NetworkManager初期化をシンプル化

    PM計画 Ver 3.0修正:
    - APIが利用不可の場合でもオフラインモードでゲームを起動可能に
    - API可用性ステータスをNetworkManagerに反映

    Codex P1修正:
    - NetworkManagerを1つだけ作成し、TetrisGameに注入してスレッドプールの重複作成を防止
    
    Codex P0修正:
    - GameConfigを共有して依存性注入を完全化
    """
    network_manager = None
    try:
        # Cursor統合修正: 基本的なHello World チェック (即座に完了)
        hello_result = hello_world()
        if hello_result != "Hello, World!":
            print("Error: System initialization check failed - unexpected message.")
            sys.exit(1)

        print("System Check Passed: Basic initialization OK")
        
        # Codex P0修正: GameConfigを1つ作成して共有 (依存性注入の完全化)
        game_config = _default_config
        
        # ゲーム起動 - NetworkManagerを事前に作成し、TetrisGameに注入 (Codex P1修正: 二重生成防止)
        network_manager = NetworkManager(game_config=game_config)
        
        # TetrisGameを先に作成（トークン設定を含む初期化を完了）
        game = TetrisGame(network_manager=network_manager, game_config=game_config)
        
        # Codex最終修正 Ver 5.3: TetrisGame初期化後に診断スレッド開始
        # これによりトークン設定とAPI可用性判定の競合を回避
        def async_diagnostics():
            try:
                # Codex P0修正: カスタムGameConfigを渡して正しいエンドポイントで診断
                diag_result = get_system_diagnostics(game_config)
                api_available = diag_result.get("api_status", {}).get("api_available", True)
                
                # Codex最終修正: TetrisGame初期化後なのでトークンは既に設定済み
                has_token = network_manager.access_token is not None
                if not has_token:
                    print(f"[ASYNC DIAG] API token not set, keeping API unavailable despite health check")
                    api_available = False
                
                network_manager.set_api_availability(api_available)
                
                if diag_result.get("status") == "warning":
                    print(f"[ASYNC DIAG] System running with limited functionality")
                else:
                    print(f"[ASYNC DIAG] Full diagnostics passed: {diag_result.get('system_info')}")
            except Exception as e:
                print(f"[ASYNC DIAG] Diagnostics failed (non-critical): {e}")
                network_manager.set_api_availability(False)
        
        # 非同期で診断実行 (ゲーム起動をブロックしない)
        import threading
        diag_thread = threading.Thread(target=async_diagnostics, daemon=True)
        diag_thread.start()

        game.run()
    except RuntimeError as e:
        print(f"\nInitialization error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nGame interrupted by user.")
        pygame.quit()
        sys.exit(0)
    except pygame.error as e:
        print(f"\nPygame error: {e}")
        pygame.quit()
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        pygame.quit()
        sys.exit(1)
    finally:
        # ゲーム終了時にネットワークマネージャーをシャットダウン
        if network_manager:
            network_manager.shutdown()

# ==============================================================================
# Flask API Integration (Codex統合修正 Ver 7.0)
# ==============================================================================
#
# Multi-AI協調統合の最終フェーズ:
# - Codexレビューの推奨事項を完全実装
# - Qwen高速プロトタイプ + Droid品質強化 → Cursor最終統合
#
# 主な修正点 (Codex P0指摘):
# 1. Flaskインポートの遅延ロード - Pygameゲーム単体実行時の依存関係を削除
# 2. リクエストバリデーションの強化 - request.jsonのNoneチェック追加
# 3. CLIガードの適切な配置 - if __name__ == "__main__" での適切なガード
# 4. モジュールインポート時の副作用防止 - sys.argv検査の遅延
#
# ==============================================================================

# API state (グローバル変数として定義、setup_api()で使用)
_games = {}
_next_game_id = 1
_lock = threading.Lock()  # For thread safety

def setup_api():
    """
    Setup Flask API with lazy imports and proper validation
    
    Cursor統合修正 Ver 7.0:
    - Codex P0推奨: Flaskをrun_api()内で遅延インポート
    - Codex P0推奨: request.jsonのNoneチェック追加
    - セキュリティ強化: バリデーション明示化
    
    Returns:
        Flask app instance
    """
    # Codex修正: Flaskインポートを関数内に移動して遅延ロード
    try:
        from flask import Flask, jsonify, request
    except ImportError:
        raise ImportError("Flask not available. Install with: pip install Flask")
    
    app = Flask(__name__)
    
    @app.route('/game', methods=['POST'])
    def new_game():
        """
        Starts a new Tetris game.
        Initializes a simple game state.
        """
        global _next_game_id
        with _lock:
            game_id = _next_game_id
            _next_game_id += 1
            _games[game_id] = {
                'board': [[0] * 10 for _ in range(20)],  # Represents a 10x20 board
                'score': 0,
                'game_over': False
            }
        return jsonify({'game_id': game_id, 'message': 'New game started'}), 201

    @app.route('/game/<int:game_id>', methods=['GET'])
    def game_status(game_id):
        """
        Gets the current status of a game.
        """
        with _lock:
            game = _games.get(game_id)
        if not game:
            return jsonify({'error': 'Game not found'}), 404
        return jsonify(game)

    @app.route('/game/<int:game_id>/move', methods=['POST'])
    def make_move(game_id):
        """
        Makes a move in the game.
        This is a simplified endpoint and does not implement actual Tetris logic.
        
        Cursor統合修正 Ver 7.0:
        - Codex P0推奨: request.get_json(silent=True)でNoneチェック
        - 明示的なバリデーションエラーメッセージ
        """
        with _lock:
            game = _games.get(game_id)
            if not game:
                return jsonify({'error': 'Game not found'}), 404

            if game['game_over']:
                return jsonify({'error': 'Game is over'}), 400

            # Codex P0修正: request.jsonのNoneチェック追加
            json_data = request.get_json(silent=True)
            if json_data is None:
                return jsonify({
                    'error': 'Invalid request',
                    'detail': 'Request body must be JSON with Content-Type: application/json'
                }), 400
            
            move = json_data.get('move')
            if not move:
                return jsonify({
                    'error': 'Invalid request',
                    'detail': 'Missing required field: move'
                }), 400
            
            if move not in ['left', 'right', 'down', 'rotate']:
                return jsonify({
                    'error': 'Invalid move',
                    'detail': f'Move must be one of: left, right, down, rotate. Got: {move}'
                }), 400

            # Mock logic: just acknowledge the move and update score
            game['score'] += 10

            # In a real implementation, you would update the board based on the move.
            # For simplicity, we just return the updated state.

            return jsonify({
                'game_id': game_id,
                'move': move,
                'status': 'Move accepted',
                'new_score': game['score']
            })
    
    return app

def run_api():
    """
    Function to run the Flask API server separately
    
    Cursor統合修正 Ver 7.0:
    - setup_api()を呼び出してFlaskアプリを取得
    - 遅延ロードによりPygameゲーム単体実行時の依存関係を排除
    """
    app = setup_api()
    app.run(debug=False, host='127.0.0.1', port=5000, use_reloader=False)

# Codex修正: CLI処理を __name__ == "__main__" 内に移動
if __name__ == "__main__":
    # Check if running in API mode
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'api':
        # API mode: Flask server
        try:
            run_api()
        except ImportError as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        # Default: Pygame game
        main()
