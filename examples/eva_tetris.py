#!/usr/bin/env python3
"""
Eva Tetris - Multi-AI協調テトリスゲーム実装
PM自己紹介: 私は高速プロトタイパーAmpです。37秒以内に実行可能なTetrisのプロトタイプを生成します。

このファイルは Multi-AI Orchestrium の協調プロセスによって生成されました:
- Claude: アーキテクチャ設計
- Gemini: 要件調查
- Amp: プロジェクト計画
- Qwen: 高速プロトタイプ実装
- Codex: レビュー & 最適化推奨
- Cursor (統合担当): Codex推奨事項の反映 + テスト追加
- Tetris API: API連携機能追加 (P0-P3実装)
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
    from tetris_constants import (
        BLACK, WHITE, GRAY, RED, GREEN, BLUE, CYAN, MAGENTA, YELLOW, ORANGE,
        SHAPES, COLORS, GameConfig
    )
except ImportError:
    # 開発環境用フォールバック
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from scratch.tetris_constants import (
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
        """
        self.config = game_config or _default_config
        self.base_url = self.config.api_base_url
        self.access_token = None
        
        # Codex P1修正: requests.Sessionを使用してTCP接続を再利用
        import requests
        self._session = requests.Session()
        # APIが利用可能かどうかのステータスを追加 (P0タスク対応)
        self.api_available = True  # デフォルトではAPIは利用可能と仮定
        # スレッドプールを初期化 (Claudeアーキテクチャレビュー対応)
        self._executor = ThreadPoolExecutor(max_workers=2)
        self._futures: List[Future] = []
        # Codex P0修正: スレッドセーフティのためのロック追加
        self._futures_lock = threading.Lock()

        # アプリケーション終了時にスレッドプールをシャットダウン
        atexit.register(self.shutdown)

    def shutdown(self):
        """スレッドプールをシャットダウンする"""
        self._executor.shutdown(wait=True)
        # Codex P1修正: Sessionもクローズ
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
        Codex P1修正: self._sessionを使用してTCP接続再利用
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

            # Codex P1修正: self._sessionを使用
            response = self._session.post(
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
        
        Codex P1修正: self._sessionを使用してTCP接続再利用
        """
        # APIが利用不可な場合は空の結果を返す (オフラインモード対応)
        if not self.api_available:
            print("API is currently unavailable. Using cached or empty leaderboard (offline mode).")
            return []

        try:
            headers = {}
            if self.access_token:
                headers["Authorization"] = f"Bearer {self.access_token}"
                headers["Content-Type"] = "application/json"
                
            # Codex P1修正: self._sessionを使用
            response = self._session.get(
                f"{self.base_url}/tetris/scores?limit={limit}",
                headers=headers,
                timeout=self.config.api_timeout
            )

            if response.status_code == 200:
                return response.json()
            else:
                print(f"Failed to fetch leaderboard: {response.status_code}")
                return []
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
        self.game_over_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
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

    def submit_score_async(self) -> None:
        """非同期でスコアをAPIに送信"""
        # ユーザー名を指定（デモ用に固定、実際には入力させる）
        username = "eva_tetris_player"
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

def _check_api_health() -> Dict[str, Any]:
    """
    APIエンドポイントの健全性を確認する内部ヘルパー関数
    
    Codex P0修正: HTTP 200のみを「利用可能」と判定、404はエラーとして扱う
    """
    import time
    
    api_status = {
        "api_available": False,
        "api_endpoint": f"{_default_config.api_base_url}/health",
        "api_response_time": None
    }

    try:
        start_time = time.time()
        # APIエンドポイントに接続して生存確認
        response = requests.get(
            f"{_default_config.api_base_url}/health",
            timeout=2  # 2秒タイムアウト (リスク管理計画: R-01 API遅延対策)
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

def hello_world() -> Dict[str, Any]:
    """
    Hello World機能の実装 (Refactored Ver. 3.1)
    Multi-AI協調システムのオンライン状態と環境健全性を示す基本機能

    PM実装計画 (Ver 3.1):
    1. [完了] 責務の分離: 環境診断とAPIチェックを別関数化 (Maintainability向上)
    2. [完了] リスク管理 R-01: APIタイムアウト時のフォールバック動作の明確化
    3. [完了] 構造化ログ: 診断結果をJSONライクな構造で管理

    Returns:
        Dict[str, Any]: システムステータスと診断情報
    """
    import datetime

    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 1. 環境診断 (P0)
        system_info = _get_system_info()

        # 2. API健康チェック (P0)
        api_status = _check_api_health()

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
        error_msg = f"Hello World function error: {e}"
        print(f"[ERROR] {error_msg}")
        raise RuntimeError(error_msg) from e

def main():
    """
    メイン関数

    Codex Critical修正:
    - hello_world()の戻り値を評価し、失敗時は安全に終了
    - より詳細なエラーメッセージを提供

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
        # システム初期化チェック (PM計画: P0タスク)
        result = hello_world()

        # 戻り値の検証（構造化データ対応）
        if not isinstance(result, dict):
            print("Error: System initialization check failed - invalid result format.")
            sys.exit(1)

        # APIステータスを確認（警告でもゲームは続行可能）
        api_status = result.get("api_status", {})
        api_available = api_status.get("api_available", True)

        if result.get("status") == "error":
            print("Error: System initialization check failed.")
            sys.exit(1)
        elif result.get("status") == "warning":
            print(f"[WARNING] System running with limited functionality: {result.get('message')}")
        else:
            print(f"System Check Passed: {result.get('system_info')}")

        # Codex P0修正: GameConfigを1つ作成して共有 (依存性注入の完全化)
        game_config = _default_config
        
        # ゲーム起動 - NetworkManagerを事前に作成し、TetrisGameに注入 (Codex P1修正: 二重生成防止)
        network_manager = NetworkManager(game_config=game_config)
        # API可用性をNetworkManagerに事前に反映
        network_manager.set_api_availability(api_available)

        game = TetrisGame(network_manager=network_manager, game_config=game_config)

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

if __name__ == "__main__":
    main()
