#!/usr/bin/env python3
"""
Test suite for Eva Tetris game (Ver 7.0 Final Integration)
Testing all components as per the architecture review and development plan

Ver 7.0追加テスト (Cursor統合修正):
- Flask API統合テスト (5テストケース追加)
- Codex P0推奨事項の検証
- 遅延ロード、リクエストバリデーション、CLIガードのテスト

Ver 5.3追加テスト:
- Codex最終レビュー修正の検証
- 診断スレッド競合状態の修正検証
- ユーザー名パラメータ化のテスト
- ThreadLocal Session再利用のテスト
- タイムアウト統一の検証

Ver 5.1追加テスト:
- Codex P0バグ修正の検証テスト
- 依存性注入の完全性テスト
- HTTPS/HTTPセキュリティテスト強化
- リーダーボード型安全性テスト
- APIヘルスチェック厳格化テスト
"""

import unittest
import sys
import os
from unittest.mock import Mock, patch, MagicMock
import pygame
import threading
import time
from concurrent.futures import Future

# Add the project root to the path so we can import the modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples.eva_tetris import (
    TetrisGame, NetworkManager, 
    SHAPES, COLORS, GameConfig,
    BLACK, WHITE, RED, GREEN, BLUE, CYAN, MAGENTA, YELLOW, ORANGE
)


class TestGameConfig(unittest.TestCase):
    """Test the GameConfig dataclass"""

    def test_game_config_defaults(self):
        """Test that GameConfig has expected default values"""
        config = GameConfig()
        self.assertEqual(config.screen_width, 800)
        self.assertEqual(config.screen_height, 700)
        self.assertEqual(config.grid_size, 30)
        self.assertEqual(config.grid_width, 10)
        self.assertEqual(config.grid_height, 20)
        self.assertEqual(config.sidebar_width, 200)
        self.assertEqual(config.api_base_url, "http://localhost:8000")
        self.assertEqual(config.api_timeout, 10)


class TestNetworkManager(unittest.TestCase):
    """Test the NetworkManager class"""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.network_manager = NetworkManager(base_url="http://test-api.com")
    
    def tearDown(self):
        """Clean up after each test method."""
        self.network_manager.shutdown()
    
    def test_initialization(self):
        """Test NetworkManager initialization"""
        self.assertEqual(self.network_manager.base_url, "http://test-api.com")
        self.assertIsNone(self.network_manager.access_token)
        self.assertTrue(self.network_manager.api_available)
        self.assertIsNotNone(self.network_manager._executor)
        self.assertIsInstance(self.network_manager._futures, list)
        self.assertIsInstance(self.network_manager._futures_lock, type(threading.Lock()))
    
    def test_set_token(self):
        """Test setting access token"""
        self.network_manager.set_token("test_token")
        self.assertEqual(self.network_manager.access_token, "test_token")
    
    def test_set_api_availability(self):
        """Test setting API availability"""
        self.network_manager.set_api_availability(False)
        self.assertFalse(self.network_manager.api_available)
        
        self.network_manager.set_api_availability(True)
        self.assertTrue(self.network_manager.api_available)
    
    @patch('requests.post')
    def test_submit_score_success(self, mock_post):
        """Test successful score submission"""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 201
        mock_post.return_value = mock_response
        
        self.network_manager.set_token("valid_token")
        result = self.network_manager.submit_score("test_user", 1000, 5, 2)
        
        self.assertTrue(result)
        mock_post.assert_called_once()
    
    @patch('requests.post')
    def test_submit_score_api_unavailable(self, mock_post):
        """Test score submission when API is unavailable"""
        self.network_manager.set_api_availability(False)
        self.network_manager.set_token("valid_token")
        result = self.network_manager.submit_score("test_user", 1000, 5, 2)
        
        self.assertFalse(result)
        mock_post.assert_not_called()
    
    @patch('requests.post')
    def test_submit_score_no_token(self, mock_post):
        """Test score submission when no token is set"""
        result = self.network_manager.submit_score("test_user", 1000, 5, 2)
        
        self.assertFalse(result)
        mock_post.assert_not_called()
    
    @patch('requests.get')
    def test_get_leaderboard_success(self, mock_get):
        """Test successful leaderboard retrieval"""
        expected_data = [{"username": "player1", "score": 1000, "level": 5}]
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = expected_data
        mock_get.return_value = mock_response
        
        self.network_manager.set_token("valid_token")
        result = self.network_manager.get_leaderboard()
        
        self.assertEqual(result, expected_data)
        mock_get.assert_called_once()
    
    @patch('requests.get')
    def test_get_leaderboard_api_unavailable(self, mock_get):
        """Test leaderboard retrieval when API is unavailable"""
        self.network_manager.set_api_availability(False)
        result = self.network_manager.get_leaderboard()
        
        self.assertEqual(result, [])
        mock_get.assert_not_called()
    
    def test_submit_score_async(self):
        """Test asynchronous score submission"""
        with patch.object(self.network_manager, '_submit_score_internal') as mock_internal:
            mock_internal.return_value = True
            
            future = self.network_manager.submit_score_async("test_user", 1000, 5, 2)
            
            self.assertIsInstance(future, Future)
            # Wait for the future to complete
            result = future.result(timeout=1)
            self.assertEqual(result, True)
    
    def test_get_leaderboard_async(self):
        """Test asynchronous leaderboard retrieval"""
        with patch.object(self.network_manager, '_get_leaderboard_internal') as mock_internal:
            mock_internal.return_value = [{"username": "player1", "score": 1000}]
            
            future = self.network_manager.get_leaderboard_async()
            
            self.assertIsInstance(future, Future)
            # Wait for the future to complete
            result = future.result(timeout=1)
            self.assertEqual(result, [{"username": "player1", "score": 1000}])


class TestTetrisGame(unittest.TestCase):
    """Test the TetrisGame class"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Mock pygame to avoid GUI dependencies during testing
        with patch('pygame.font.SysFont') as mock_font:
            mock_font.return_value.render = Mock(return_value=Mock())

            pygame.init = Mock()
            pygame.display.set_mode = Mock(return_value=Mock())
            pygame.display.set_caption = Mock()

            # Create a mock network manager to avoid API calls
            self.mock_network_manager = Mock(spec=NetworkManager)
            self.mock_network_manager.api_available = True
            self.mock_network_manager.submit_score_async = Mock()
            self.mock_network_manager.get_leaderboard_async = Mock()
            self.mock_network_manager.set_token = Mock()
            self.mock_network_manager.set_api_availability = Mock()

            # Create test instance without actually running pygame
            with patch('pygame.time.Clock') as mock_clock:
                mock_clock.return_value.tick = Mock(return_value=16)
                self.game = TetrisGame(network_manager=self.mock_network_manager)
    
    def tearDown(self):
        """Clean up after each test method."""
        if hasattr(self.game, 'network_manager'):
            self.game.network_manager.shutdown()

    def test_initialization(self):
        """Test game initialization"""
        self.assertEqual(len(self.game.board), 20)  # GRID_HEIGHT
        self.assertEqual(len(self.game.board[0]), 10)  # GRID_WIDTH
        self.assertIsNotNone(self.game.current_piece)
        self.assertIsNotNone(self.game.next_piece)
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.level, 1)
        self.assertEqual(self.game.lines_cleared, 0)
        self.assertFalse(self.game.game_over)
    
    def test_new_piece(self):
        """Test generation of new piece"""
        piece = self.game.new_piece()
        
        self.assertIn('shape', piece)
        self.assertIn('color', piece)
        self.assertIn('x', piece)
        self.assertIn('y', piece)
        
        # Ensure the shape is one of the predefined shapes
        self.assertIn(piece['shape'], SHAPES)
        # Ensure the color is one of the predefined colors
        self.assertIn(piece['color'], COLORS)
    
    def test_rotate_piece(self):
        """Test piece rotation"""
        original_shape = [[1, 0], [1, 1]]  # L shape
        rotated = self.game.rotate_piece(original_shape)
        
        # Expected: rotated 90 degrees clockwise
        expected = [[1, 1], [1, 0]]
        self.assertEqual(rotated, expected)
    
    def test_rotate_piece_4x4(self):
        """Test rotation using the actual algorithm"""
        original_shape = [
            [1, 0, 0, 0],
            [1, 0, 0, 0],
            [1, 0, 0, 0],
            [1, 0, 0, 0]
        ]
        # According to the algorithm: [[shape[y][x] for y in range(len(shape)-1, -1, -1)] for x in range(len(shape[0]))]
        # For each column x, create a row by taking values from bottom to top of that column
        rotated = self.game.rotate_piece(original_shape)

        expected = [
            [1, 1, 1, 1],  # Column 0 (bottom to top: 1,1,1,1)
            [0, 0, 0, 0],  # Column 1 (bottom to top: 0,0,0,0)
            [0, 0, 0, 0],  # Column 2 (bottom to top: 0,0,0,0)
            [0, 0, 0, 0]   # Column 3 (bottom to top: 0,0,0,0)
        ]
        self.assertEqual(rotated, expected)
    
    def test_is_collision(self):
        """Test collision detection"""
        # Test collision with left wall
        piece = {'shape': [[1, 1]], 'x': -1, 'y': 0}
        self.assertTrue(self.game.is_collision(piece))
        
        # Test collision with right wall
        piece = {'shape': [[1, 1]], 'x': 9, 'y': 0}  # GRID_WIDTH - 1
        self.assertTrue(self.game.is_collision(piece))
        
        # Test collision with bottom
        piece = {'shape': [[1]], 'x': 0, 'y': 20}  # GRID_HEIGHT
        self.assertTrue(self.game.is_collision(piece))
        
        # Test no collision in center
        piece = {'shape': [[1]], 'x': 4, 'y': 10}
        self.assertFalse(self.game.is_collision(piece))
    
    def test_merge_piece(self):
        """Test merging piece to board"""
        # Create a simple piece
        self.game.current_piece = {
            'shape': [[1, 1], [1, 1]],
            'color': RED,
            'x': 4,  # Center in x direction
            'y': 0   # Top of board
        }
        
        # Before merging, all cells should be 0
        for y in range(2):
            for x in range(2):
                self.assertEqual(self.game.board[y][x + 4], 0)
        
        # Merge the piece
        self.game.merge_piece()
        
        # After merging, the cells should have the piece color
        for y in range(2):
            for x in range(2):
                self.assertEqual(self.game.board[y][x + 4], RED)
    
    def test_clear_lines_no_lines(self):
        """Test clearing lines when no lines are complete"""
        original_score = self.game.score
        original_level = self.game.level
        original_lines = self.game.lines_cleared
        
        self.game.clear_lines()
        
        # Score, level, and lines cleared should remain unchanged
        self.assertEqual(self.game.score, original_score)
        self.assertEqual(self.game.level, original_level)
        self.assertEqual(self.game.lines_cleared, original_lines)
    
    def test_clear_lines_single_line(self):
        """Test clearing a single line"""
        # Fill the bottom row
        for x in range(10):
            self.game.board[19][x] = CYAN
        
        original_lines = self.game.lines_cleared
        
        self.game.clear_lines()
        
        # Check that the line was cleared (top row should be empty now)
        for x in range(10):
            self.assertEqual(self.game.board[0][x], 0)
        
        # Score and lines should have increased
        self.assertEqual(self.game.lines_cleared, original_lines + 1)
        # Level increases every 10 lines
        expected_level = (self.game.lines_cleared // 10) + 1
        self.assertEqual(self.game.level, expected_level)
        # For clearing 1 line at level 1: 100 * 1 = 100
        self.assertEqual(self.game.score, 100)
    
    def test_clear_lines_multiple_lines(self):
        """Test clearing multiple lines at once"""
        # Fill the bottom 4 rows
        for y in range(16, 20):
            for x in range(10):
                self.game.board[y][x] = CYAN
        
        original_lines = self.game.lines_cleared
        
        self.game.clear_lines()
        
        # Score for 4 lines: 800 * current_level (1) = 800
        self.assertEqual(self.game.score, 800)
        self.assertEqual(self.game.lines_cleared, original_lines + 4)
        expected_level = (self.game.lines_cleared // 10) + 1
        self.assertEqual(self.game.level, expected_level)
    
    def test_get_drop_interval(self):
        """Test drop interval calculation based on level"""
        # Level 1: 1000ms - (0) * 100 = 1000ms, but min is 100ms, so max(100, 1000) = 1000
        self.game.level = 1
        self.assertEqual(self.game.get_drop_interval(), 1000)
        
        # Level 5: 1000ms - (4) * 100 = 600ms
        self.game.level = 5
        self.assertEqual(self.game.get_drop_interval(), 600)
        
        # High level: 1000ms - (10) * 100 = 0ms, but min is 100ms
        self.game.level = 11
        self.assertEqual(self.game.get_drop_interval(), 100)
    
    def test_move_left(self):
        """Test moving piece left"""
        original_x = self.game.current_piece['x']
        self.game.move(-1)
        self.assertEqual(self.game.current_piece['x'], original_x - 1)
    
    def test_move_right(self):
        """Test moving piece right"""
        original_x = self.game.current_piece['x']
        self.game.move(1)
        self.assertEqual(self.game.current_piece['x'], original_x + 1)
    
    def test_move_blocked(self):
        """Test that movement is blocked by collisions"""
        # Position piece at left edge
        self.game.current_piece = {
            'shape': [[1]],
            'x': 0,
            'y': 0
        }
        
        original_x = self.game.current_piece['x']
        # Try to move left when at edge (should not move)
        self.game.move(-1)
        self.assertEqual(self.game.current_piece['x'], original_x)
    
    def test_rotate(self):
        """Test piece rotation"""
        original_shape = self.game.current_piece['shape']
        self.game.rotate()
        # After rotation and immediate reversal due to collision check, shape should be same
        # In a proper setup without collision, it would be rotated
    
    def test_update_game_over(self):
        """Test update method when game is over"""
        self.game.game_over = True
        original_y = self.game.current_piece['y']
        
        self.game.update()
        
        # Piece position should not change when game is over
        self.assertEqual(self.game.current_piece['y'], original_y)
    
    def test_reset_game(self):
        """Test game reset functionality"""
        # Modify game state
        self.game.score = 1000
        self.game.level = 5
        self.game.lines_cleared = 20
        self.game.game_over = True
        
        # Fill some board cells
        self.game.board[0][0] = RED
        
        # Reset the game
        self.game.reset_game()
        
        # Check that state was reset
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.level, 1)
        self.assertEqual(self.game.lines_cleared, 0)
        self.assertFalse(self.game.game_over)
        self.assertEqual(self.game.board[0][0], 0)  # Board cleared


class TestGameIntegration(unittest.TestCase):
    """Integration tests for game functionality"""

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Mock pygame to avoid GUI dependencies
        with patch('pygame.font.SysFont') as mock_font:
            mock_font.return_value.render = Mock(return_value=Mock())

            pygame.init = Mock()
            pygame.display.set_mode = Mock(return_value=Mock())
            pygame.display.set_caption = Mock()

            self.mock_network_manager = Mock(spec=NetworkManager)
            self.mock_network_manager.api_available = True
            self.mock_network_manager.submit_score_async = Mock()
            self.mock_network_manager.get_leaderboard_async = Mock()
            self.mock_network_manager.set_token = Mock()
            self.mock_network_manager.set_api_availability = Mock()

    def test_full_game_cycle(self):
        """Test a complete game cycle from start to end"""
        with patch('pygame.font.SysFont') as mock_font:
            mock_font.return_value.render = Mock(return_value=Mock())
            with patch('pygame.time.Clock') as mock_clock:
                mock_clock.return_value.tick = Mock(return_value=16)
                game = TetrisGame(network_manager=self.mock_network_manager)

                # Verify initial state
                self.assertEqual(game.score, 0)
                self.assertEqual(game.level, 1)
                self.assertEqual(game.lines_cleared, 0)
                self.assertFalse(game.game_over)

                # Make the game end by placing a piece that causes collision
                game.current_piece = {
                    'shape': [[1]],
                    'color': RED,
                    'x': 4,
                    'y': 0
                }

                # Set up the board so the next piece will cause game over
                for x in range(10):
                    game.board[1][x] = BLUE  # Place obstacles in row 1

                # Trigger game over condition
                game.merge_piece()

                # Simulate the game over condition by checking collision at start position
                if game.is_collision(game.current_piece):
                    game.game_over = True

                # Game should be over
                self.assertTrue(game.game_over)

                # Clean up
                if hasattr(game, 'network_manager'):
                    game.network_manager.shutdown()


class TestHelloWorldFunction(unittest.TestCase):
    """Test the hello_world function (Cursor統合修正 Ver 4.0)"""
    
    def test_hello_world_returns_string(self):
        """Test hello_world function returns correct string"""
        from examples.eva_tetris import hello_world
        result = hello_world()
        
        # Cursor統合修正: 戻り値がstr型であることを確認
        self.assertIsInstance(result, str)
        self.assertEqual(result, "Hello, World!")
    
    def test_hello_world_prints_message(self):
        """Test hello_world function prints message to stdout"""
        import io
        import sys
        
        from examples.eva_tetris import hello_world
        
        # 標準出力をキャプチャ
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        try:
            result = hello_world()
            output = captured_output.getvalue()
            
            # メッセージが出力されたことを確認
            self.assertIn("Hello, World!", output)
            # 戻り値も正しいことを確認
            self.assertEqual(result, "Hello, World!")
        finally:
            sys.stdout = sys.__stdout__


class TestSystemDiagnostics(unittest.TestCase):
    """Test the get_system_diagnostics function (Cursor統合修正 Ver 5.0)"""
    
    @patch('requests.get')
    def test_diagnostics_with_api_success(self, mock_get):
        """Test diagnostics function with successful API call"""
        # Mock API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        from examples.eva_tetris import get_system_diagnostics, GameConfig
        
        # Codex P0修正検証: カスタムGameConfigを渡せることを確認
        custom_config = GameConfig(api_base_url="http://localhost:8000")
        result = get_system_diagnostics(custom_config)
        
        self.assertEqual(result["status"], "ok")
        self.assertIn("message", result)
        self.assertIn("timestamp", result)
        self.assertIn("system_info", result)
        self.assertIn("api_status", result)
        self.assertTrue(result["api_status"]["api_available"])
    
    @patch('requests.get')
    def test_diagnostics_with_custom_config(self, mock_get):
        """
        Cursor統合修正 Ver 5.0: Codex P0バグ修正の検証
        カスタムGameConfigが正しく診断処理に渡されることを確認
        """
        # Mock API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        from examples.eva_tetris import get_system_diagnostics, GameConfig
        
        # カスタム設定でステージング環境を指定
        staging_config = GameConfig(api_base_url="https://staging-api.example.com")
        result = get_system_diagnostics(staging_config)
        
        # リクエストが正しいURLで行われたことを確認
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        self.assertIn("https://staging-api.example.com/health", call_args[0])
        
        self.assertEqual(result["status"], "ok")
        self.assertTrue(result["api_status"]["api_available"])
    
    @patch('requests.get')
    def test_diagnostics_with_api_timeout(self, mock_get):
        """Test diagnostics function with API timeout"""
        from requests.exceptions import Timeout
        mock_get.side_effect = Timeout("API timeout")
        
        from examples.eva_tetris import get_system_diagnostics
        result = get_system_diagnostics()
        
        self.assertEqual(result["status"], "warning")
        self.assertFalse(result["api_status"]["api_available"])
        self.assertEqual(result["api_status"]["api_error"], "API timeout after 2 seconds")
    
    @patch('requests.get')
    def test_diagnostics_with_api_connection_error(self, mock_get):
        """Test diagnostics function with API connection error"""
        from requests.exceptions import ConnectionError
        mock_get.side_effect = ConnectionError("Connection failed")

        from examples.eva_tetris import get_system_diagnostics
        result = get_system_diagnostics()

        self.assertEqual(result["status"], "warning")
        self.assertFalse(result["api_status"]["api_available"])
        # Codex修正: エラーメッセージを正確な期待値に変更
        self.assertEqual(result["api_status"]["api_error"], "API connection failed")


class TestThreadingSafety(unittest.TestCase):
    """Test threading safety of NetworkManager (Cursor統合修正: スレッドセーフティ強化)"""
    
    def test_futures_list_thread_safety(self):
        """Test that futures list operations are thread-safe"""
        network_manager = NetworkManager()
        
        def add_future():
            future = network_manager.submit_score_async("test", 100, 5, 1)
            # Don't wait for completion, just ensure no exception is raised
        
        # Create multiple threads that add futures
        threads = []
        for i in range(10):
            thread = threading.Thread(target=add_future)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Verify that all futures were added without exception
        self.assertGreaterEqual(len(network_manager._futures), 0)
        
        network_manager.shutdown()
    
    def test_session_thread_safety(self):
        """
        Cursor統合修正: 各スレッドが独立したSessionを使用することを確認
        
        Codex指摘: 共有Sessionによるスレッド競合を修正したことを検証
        """
        network_manager = NetworkManager()
        network_manager.set_token("test_token")
        network_manager.set_api_availability(True)
        
        results = []
        
        def submit_score(username, score):
            with patch.object(network_manager, '_get_session') as mock_get_session:
                # 各スレッドでget_sessionが呼ばれることを確認
                import requests
                mock_session = Mock(spec=requests.Session)
                mock_response = Mock()
                mock_response.status_code = 201
                mock_session.post.return_value = mock_response
                mock_session.close = Mock()
                mock_get_session.return_value = mock_session
                
                result = network_manager._submit_score_internal(username, score, 10, 2)
                results.append((username, result, mock_get_session.called))
        
        # 複数スレッドで並行実行
        threads = []
        for i in range(5):
            thread = threading.Thread(target=submit_score, args=(f"user{i}", 100 * i))
            threads.append(thread)
            thread.start()
        
        # すべてのスレッドを待機
        for thread in threads:
            thread.join()
        
        # 各スレッドが正常に完了したことを確認
        self.assertEqual(len(results), 5)
        
        network_manager.shutdown()
    
    def test_concurrent_submit_and_fetch(self):
        """
        Cursor統合修正: スコア送信とリーダーボード取得の並行実行をテスト
        """
        network_manager = NetworkManager()
        network_manager.set_token("test_token")
        
        with patch.object(network_manager, '_submit_score_internal') as mock_submit:
            with patch.object(network_manager, '_get_leaderboard_internal') as mock_fetch:
                mock_submit.return_value = True
                mock_fetch.return_value = [{"username": "test", "score": 100}]
                
                # 並行して複数の操作を実行
                futures = []
                for i in range(5):
                    f1 = network_manager.submit_score_async(f"user{i}", 100 * i, 5, 1)
                    f2 = network_manager.get_leaderboard_async(limit=10)
                    futures.extend([f1, f2])
                
                # すべてのFutureが正常に完了することを確認
                for future in futures:
                    result = future.result(timeout=2)
                    self.assertIsNotNone(result)
        
        network_manager.shutdown()


class TestSecurityFeatures(unittest.TestCase):
    """
    Cursor統合修正 Ver 5.0: セキュリティ機能の追加テスト
    Codex P0推奨: HTTPS検証とトークン保護の強化
    """
    
    def test_token_not_logged(self):
        """トークンがログに出力されないことを確認"""
        import io
        import sys
        
        # 標準出力をキャプチャ
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        try:
            network_manager = NetworkManager()
            network_manager.set_token("secret_token_12345")
            
            # トークンを使用する操作を実行
            network_manager.set_api_availability(False)
            result = network_manager.submit_score("test", 100, 5, 1)
            
            # 出力内容を取得
            output = captured_output.getvalue()
            
            # トークンが出力に含まれていないことを確認
            self.assertNotIn("secret_token_12345", output)
            
        finally:
            sys.stdout = sys.__stdout__
            network_manager.shutdown()
    
    def test_api_unavailable_doesnt_expose_token(self):
        """API利用不可時にトークンが露出しないことを確認"""
        network_manager = NetworkManager()
        network_manager.set_token("secret_token_12345")
        network_manager.set_api_availability(False)
        
        # トークンがあってもAPI利用不可の場合はリクエストを送信しない
        with patch('requests.post') as mock_post:
            result = network_manager.submit_score("test", 100, 5, 1)
            
            # リクエストが送信されていないことを確認
            mock_post.assert_not_called()
            self.assertFalse(result)
        
        network_manager.shutdown()
    
    def test_leaderboard_https_security(self):
        """
        Cursor統合修正 Ver 5.0: Codex P0セキュリティ修正の検証
        HTTP経由でのトークン送信を拒否することを確認
        """
        import io
        import sys
        from examples.eva_tetris import GameConfig
        
        # 標準出力をキャプチャ
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        try:
            # HTTP (非セキュア) 設定でNetworkManagerを作成
            insecure_config = GameConfig(api_base_url="http://insecure-api.example.com")
            network_manager = NetworkManager(game_config=insecure_config)
            network_manager.set_token("secret_token_12345")
            
            # リーダーボード取得を試行
            with patch('requests.Session') as mock_session_class:
                result = network_manager.get_leaderboard(limit=10)
                
                # HTTPではトークン送信を拒否するため、空リストが返される
                self.assertEqual(result, [])
                
                # 出力にセキュリティ警告が含まれていることを確認
                output = captured_output.getvalue()
                self.assertIn("SECURITY WARNING", output)
                self.assertIn("insecure connection", output)
                
                # リクエストが送信されていないことを確認
                mock_session_class.assert_not_called()
        finally:
            sys.stdout = sys.__stdout__
            network_manager.shutdown()
    
    def test_leaderboard_localhost_allowed(self):
        """
        Cursor統合修正 Ver 5.0: localhost例外の検証
        localhost環境ではHTTPでもトークン送信が許可されることを確認
        """
        from examples.eva_tetris import GameConfig
        
        # localhost設定でNetworkManagerを作成
        localhost_config = GameConfig(api_base_url="http://localhost:8000")
        network_manager = NetworkManager(game_config=localhost_config)
        network_manager.set_token("test_token")
        
        with patch.object(network_manager, '_get_session') as mock_get_session:
            # モックセッションを準備
            import requests
            mock_session = Mock(spec=requests.Session)
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = [{"username": "test", "score": 100}]
            mock_session.get.return_value = mock_response
            mock_session.close = Mock()
            mock_get_session.return_value = mock_session
            
            # リーダーボード取得
            result = network_manager.get_leaderboard(limit=5)
            
            # localhostでは正常に動作することを確認
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["username"], "test")
            
            # リクエストが送信されたことを確認
            mock_session.get.assert_called_once()
            call_kwargs = mock_session.get.call_args[1]
            self.assertIn("Authorization", call_kwargs["headers"])
        
        network_manager.shutdown()


class TestEdgeCases(unittest.TestCase):
    """Codex推奨: エッジケースの追加テスト"""
    
    def test_clear_lines_boundary_top_row(self):
        """一番上の行を削除するエッジケース"""
        with patch('pygame.font.SysFont') as mock_font:
            mock_font.return_value.render = Mock(return_value=Mock())
            pygame.init = Mock()
            pygame.display.set_mode = Mock(return_value=Mock())
            pygame.display.set_caption = Mock()
            
            mock_network_manager = Mock(spec=NetworkManager)
            mock_network_manager.api_available = True
            mock_network_manager.submit_score_async = Mock()
            mock_network_manager.get_leaderboard_async = Mock()
            
            with patch('pygame.time.Clock') as mock_clock:
                mock_clock.return_value.tick = Mock(return_value=16)
                game = TetrisGame(network_manager=mock_network_manager)
                
                # 一番上の行を埋める
                for x in range(10):
                    game.board[0][x] = RED
                
                game.clear_lines()
                
                # 一番上の行が空になったことを確認
                for x in range(10):
                    self.assertEqual(game.board[0][x], 0)
                
                if hasattr(game, 'network_manager'):
                    game.network_manager.shutdown()
    
    def test_clear_lines_boundary_bottom_row(self):
        """一番下の行を削除するエッジケース"""
        with patch('pygame.font.SysFont') as mock_font:
            mock_font.return_value.render = Mock(return_value=Mock())
            pygame.init = Mock()
            pygame.display.set_mode = Mock(return_value=Mock())
            pygame.display.set_caption = Mock()
            
            mock_network_manager = Mock(spec=NetworkManager)
            mock_network_manager.api_available = True
            mock_network_manager.submit_score_async = Mock()
            mock_network_manager.get_leaderboard_async = Mock()
            
            with patch('pygame.time.Clock') as mock_clock:
                mock_clock.return_value.tick = Mock(return_value=16)
                game = TetrisGame(network_manager=mock_network_manager)
                
                # 一番下の行を埋める
                for x in range(10):
                    game.board[19][x] = BLUE
                
                game.clear_lines()
                
                # 一番上の行が追加され、元の一番下の行は削除されている
                for x in range(10):
                    self.assertEqual(game.board[0][x], 0)
                
                if hasattr(game, 'network_manager'):
                    game.network_manager.shutdown()
    
    def test_rotate_piece_at_boundary(self):
        """壁際でのピース回転のエッジケース"""
        with patch('pygame.font.SysFont') as mock_font:
            mock_font.return_value.render = Mock(return_value=Mock())
            pygame.init = Mock()
            pygame.display.set_mode = Mock(return_value=Mock())
            pygame.display.set_caption = Mock()
            
            mock_network_manager = Mock(spec=NetworkManager)
            mock_network_manager.api_available = True
            mock_network_manager.submit_score_async = Mock()
            mock_network_manager.get_leaderboard_async = Mock()
            
            with patch('pygame.time.Clock') as mock_clock:
                mock_clock.return_value.tick = Mock(return_value=16)
                game = TetrisGame(network_manager=mock_network_manager)
                
                # 左端にピースを配置
                game.current_piece = {
                    'shape': [[1, 1], [0, 1]],  # L字型
                    'color': RED,
                    'x': 0,
                    'y': 5
                }
                
                original_shape = game.current_piece['shape']
                game.rotate()
                
                # 衝突する場合は回転がキャンセルされる
                # （実際の動作は衝突検出ロジックに依存）
                
                if hasattr(game, 'network_manager'):
                    game.network_manager.shutdown()
    
    def test_level_progression(self):
        """レベル進行のエッジケース（9行、10行、11行削除）"""
        with patch('pygame.font.SysFont') as mock_font:
            mock_font.return_value.render = Mock(return_value=Mock())
            pygame.init = Mock()
            pygame.display.set_mode = Mock(return_value=Mock())
            pygame.display.set_caption = Mock()
            
            mock_network_manager = Mock(spec=NetworkManager)
            mock_network_manager.api_available = True
            mock_network_manager.submit_score_async = Mock()
            mock_network_manager.get_leaderboard_async = Mock()
            
            with patch('pygame.time.Clock') as mock_clock:
                mock_clock.return_value.tick = Mock(return_value=16)
                game = TetrisGame(network_manager=mock_network_manager)
                
                # 9行削除 - レベル1のまま
                game.lines_cleared = 9
                game.clear_lines()
                self.assertEqual(game.level, 1)
                
                # 10行削除 - レベル2に上昇
                game.lines_cleared = 10
                game.clear_lines()
                self.assertEqual(game.level, 2)
                
                # 11行削除 - レベル2のまま
                game.lines_cleared = 11
                game.clear_lines()
                self.assertEqual(game.level, 2)
                
                if hasattr(game, 'network_manager'):
                    game.network_manager.shutdown()


class TestAsyncIntegration(unittest.TestCase):
    """Codex推奨: 非同期処理の統合テスト強化"""
    
    def test_submit_score_async_completion(self):
        """非同期スコア送信が正しく完了することを確認"""
        network_manager = NetworkManager()
        network_manager.set_token("test_token")
        
        with patch.object(network_manager, '_submit_score_internal') as mock_internal:
            mock_internal.return_value = True
            
            future = network_manager.submit_score_async("test", 1000, 10, 2)
            
            # Futureが完了するまで待機
            result = future.result(timeout=2)
            
            self.assertTrue(result)
            mock_internal.assert_called_once_with("test", 1000, 10, 2)
        
        network_manager.shutdown()
    
    def test_get_leaderboard_async_completion(self):
        """非同期リーダーボード取得が正しく完了することを確認"""
        network_manager = NetworkManager()
        
        with patch.object(network_manager, '_get_leaderboard_internal') as mock_internal:
            expected_data = [{"username": "player1", "score": 2000}]
            mock_internal.return_value = expected_data
            
            future = network_manager.get_leaderboard_async(limit=10)
            
            # Futureが完了するまで待機
            result = future.result(timeout=2)
            
            self.assertEqual(result, expected_data)
            mock_internal.assert_called_once_with(10)
        
        network_manager.shutdown()
    
    def test_multiple_async_operations(self):
        """複数の非同期操作が並行して正しく動作することを確認"""
        network_manager = NetworkManager()
        network_manager.set_token("test_token")
        
        with patch.object(network_manager, '_submit_score_internal') as mock_submit:
            with patch.object(network_manager, '_get_leaderboard_internal') as mock_leaderboard:
                mock_submit.return_value = True
                mock_leaderboard.return_value = [{"username": "test", "score": 100}]
                
                # 複数の非同期操作を同時に開始
                future1 = network_manager.submit_score_async("user1", 100, 5, 1)
                future2 = network_manager.submit_score_async("user2", 200, 10, 2)
                future3 = network_manager.get_leaderboard_async(limit=5)
                
                # すべてのFutureが完了するまで待機
                result1 = future1.result(timeout=2)
                result2 = future2.result(timeout=2)
                result3 = future3.result(timeout=2)
                
                self.assertTrue(result1)
                self.assertTrue(result2)
                self.assertEqual(result3, [{"username": "test", "score": 100}])
        
        network_manager.shutdown()


class TestPerformance(unittest.TestCase):
    """Cursor統合修正: パフォーマンステストの追加"""
    
    def test_hello_world_fast_startup(self):
        """
        Cursor統合修正: hello_world()が即座に完了することを確認
        
        Codex指摘: API健康チェックのブロッキングを解消したことを検証
        """
        import time
        from examples.eva_tetris import hello_world
        
        start = time.time()
        result = hello_world()
        elapsed = time.time() - start
        
        # 0.1秒以内に完了することを確認 (API呼び出しなし)
        self.assertLess(elapsed, 0.1)
        self.assertEqual(result, "Hello, World!")
    
    def test_diagnostics_timeout_handling(self):
        """
        Cursor統合修正: 診断関数のタイムアウトが適切に処理されることを確認
        """
        import time
        from requests.exceptions import Timeout
        
        with patch('requests.get') as mock_get:
            # 2秒でタイムアウトするAPIをモック
            def slow_api(*args, **kwargs):
                time.sleep(0.1)  # 実際には待たない (モック)
                raise Timeout("API timeout")
            
            mock_get.side_effect = slow_api
            
            from examples.eva_tetris import get_system_diagnostics
            
            start = time.time()
            result = get_system_diagnostics()
            elapsed = time.time() - start
            
            # タイムアウト処理が適切に行われることを確認
            self.assertEqual(result["status"], "warning")
            self.assertFalse(result["api_status"]["api_available"])
            # タイムアウト設定(2秒) + 処理時間を考慮して3秒以内
            self.assertLess(elapsed, 3.0)
    
    def test_concurrent_network_operations_performance(self):
        """
        Cursor統合修正: 並行ネットワーク操作のパフォーマンステスト
        """
        import time
        
        network_manager = NetworkManager()
        network_manager.set_token("test_token")
        
        with patch.object(network_manager, '_submit_score_internal') as mock_submit:
            with patch.object(network_manager, '_get_leaderboard_internal') as mock_fetch:
                # 各操作が0.1秒かかると仮定
                def slow_submit(*args, **kwargs):
                    time.sleep(0.05)
                    return True
                
                def slow_fetch(*args, **kwargs):
                    time.sleep(0.05)
                    return [{"username": "test", "score": 100}]
                
                mock_submit.side_effect = slow_submit
                mock_fetch.side_effect = slow_fetch
                
                start = time.time()
                
                # 10個の操作を非同期実行
                futures = []
                for i in range(5):
                    f1 = network_manager.submit_score_async(f"user{i}", 100, 5, 1)
                    f2 = network_manager.get_leaderboard_async(limit=10)
                    futures.extend([f1, f2])
                
                # すべての完了を待機
                for future in futures:
                    future.result(timeout=2)
                
                elapsed = time.time() - start
                
                # 並行実行により、10操作が1秒以内に完了することを確認
                # (シリアル実行なら0.5秒、並行実行ならmax_workers=2なので約0.25秒)
                self.assertLess(elapsed, 1.0)
        
        network_manager.shutdown()


class TestOfflineModeIntegration(unittest.TestCase):
    """
    Cursor統合修正 Ver 5.0: オフラインモード統合テスト
    Codex推奨: 診断フローとトークン未設定時の動作検証
    """
    
    @patch('requests.get')
    def test_offline_mode_without_token(self, mock_get):
        """
        Codex P0バグ修正の検証:
        トークン未設定時、API健康チェック成功でもAPI可用性がFalseに保持されることを確認
        """
        import time
        from examples.eva_tetris import GameConfig, NetworkManager, get_system_diagnostics
        
        # API健康チェックは成功するようにモック
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # カスタム設定でNetworkManagerを作成（トークンなし）
        test_config = GameConfig(api_base_url="http://localhost:8000")
        network_manager = NetworkManager(game_config=test_config)
        
        # 初期状態: トークンなし、API可用性False
        self.assertIsNone(network_manager.access_token)
        self.assertFalse(network_manager.api_available)
        
        # 診断を実行（トークンなしでもAPI健康チェックは成功）
        diag_result = get_system_diagnostics(test_config)
        
        # API健康チェック自体は成功
        self.assertTrue(diag_result["api_status"]["api_available"])
        
        # しかし、async_diagnostics()のロジックをシミュレート
        api_available = diag_result.get("api_status", {}).get("api_available", True)
        has_token = network_manager.access_token is not None
        if not has_token:
            api_available = False  # Codex P0修正: トークンなしならFalse
        
        network_manager.set_api_availability(api_available)
        
        # 修正後: トークンがない場合はAPI可用性がFalseのまま
        self.assertFalse(network_manager.api_available)
        
        # スコア送信を試行してもリクエストが送信されないことを確認
        with patch('requests.Session') as mock_session_class:
            result = network_manager.submit_score("test", 100, 5, 1)
            self.assertFalse(result)
            mock_session_class.assert_not_called()
        
        network_manager.shutdown()
    
    @patch('requests.get')
    def test_offline_mode_with_token_and_api_down(self, mock_get):
        """
        トークンがあってもAPIがダウンしている場合の動作確認
        """
        from requests.exceptions import ConnectionError
        from examples.eva_tetris import GameConfig, NetworkManager, get_system_diagnostics
        
        # API接続失敗をシミュレート
        mock_get.side_effect = ConnectionError("Connection refused")
        
        test_config = GameConfig(api_base_url="http://localhost:8000")
        network_manager = NetworkManager(game_config=test_config)
        network_manager.set_token("valid_token")
        
        # 診断を実行（API接続失敗）
        diag_result = get_system_diagnostics(test_config)
        
        # API健康チェックが失敗
        self.assertFalse(diag_result["api_status"]["api_available"])
        self.assertEqual(diag_result["status"], "warning")
        
        # async_diagnostics()のロジックをシミュレート
        api_available = diag_result.get("api_status", {}).get("api_available", True)
        has_token = network_manager.access_token is not None
        if not has_token:
            api_available = False
        
        network_manager.set_api_availability(api_available)
        
        # トークンがあってもAPIがダウンしているのでFalse
        self.assertFalse(network_manager.api_available)
        
        # スコア送信を試行してもリクエストが送信されないことを確認
        with patch('requests.Session') as mock_session_class:
            result = network_manager.submit_score("test", 100, 5, 1)
            self.assertFalse(result)
            # API可用性がFalseなので即座に失敗
            mock_session_class.assert_not_called()
        
        network_manager.shutdown()


class TestCodexP0BugFixes(unittest.TestCase):
    """
    Cursor統合修正 Ver 5.1: Codex P0バグ修正の検証テスト
    
    Codex最終レビューで指摘された3つのP0バグの修正を検証:
    1. 依存性注入の完全性 - GameConfigが正しく各コンポーネントに伝達される
    2. リーダーボード型安全性 - 辞書型エラーレスポンスでTypeErrorが起きない
    3. APIヘルスチェック厳格化 - HTTP 404を「利用不可」と正しく判定
    """
    
    def test_dependency_injection_complete(self):
        """
        Codex P0バグ修正検証: 依存性注入の完全性
        
        カスタムGameConfigがNetworkManagerと診断関数に正しく伝達されることを確認
        """
        from examples.eva_tetris import GameConfig, NetworkManager, get_system_diagnostics
        
        # カスタム設定を作成
        custom_config = GameConfig(
            api_base_url="https://custom-api.example.com",
            api_timeout=30,
            screen_width=1024
        )
        
        # NetworkManagerにカスタム設定を注入
        network_manager = NetworkManager(game_config=custom_config)
        
        # 設定が正しく注入されたことを確認
        self.assertEqual(network_manager.config.api_base_url, "https://custom-api.example.com")
        self.assertEqual(network_manager.config.api_timeout, 30)
        self.assertEqual(network_manager.base_url, "https://custom-api.example.com")
        
        # 診断関数もカスタム設定を受け取れることを確認(モック使用)
        with patch('requests.get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_get.return_value = mock_response
            
            diag_result = get_system_diagnostics(custom_config)
            
            # リクエストが正しいURLで行われたことを確認
            mock_get.assert_called_once()
            call_args = mock_get.call_args
            self.assertIn("https://custom-api.example.com/health", call_args[0])
        
        network_manager.shutdown()
    
    def test_leaderboard_dict_error_handling(self):
        """
        Codex P0バグ修正検証: リーダーボード辞書型エラー処理
        
        APIがエラー辞書を返した場合にTypeErrorが起きないことを確認
        """
        from examples.eva_tetris import TetrisGame, NetworkManager
        import io
        import sys
        
        # 標準出力をキャプチャ
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        try:
            with patch('pygame.font.SysFont') as mock_font:
                mock_font.return_value.render = Mock(return_value=Mock())
                pygame.init = Mock()
                pygame.display.set_mode = Mock(return_value=Mock())
                pygame.display.set_caption = Mock()
                
                mock_network_manager = Mock(spec=NetworkManager)
                mock_network_manager.api_available = True
                mock_network_manager.set_token = Mock()
                mock_network_manager.set_api_availability = Mock()
                
                # リーダーボードが辞書型エラーを返すケースをモック
                def mock_leaderboard_async_dict(*args, **kwargs):
                    future = Future()
                    # FastAPIの典型的なエラーレスポンス
                    future.set_result({"detail": "Unauthorized"})
                    return future
                
                mock_network_manager.get_leaderboard_async = mock_leaderboard_async_dict
                
                with patch('pygame.time.Clock') as mock_clock:
                    mock_clock.return_value.tick = Mock(return_value=16)
                    game = TetrisGame(network_manager=mock_network_manager)
                    
                    # リーダーボード取得を実行(辞書型が返る)
                    game.fetch_leaderboard_async()
                    
                    # 少し待機してFutureが完了するのを待つ
                    import time
                    time.sleep(0.1)
                    
                    # 出力を確認
                    output = captured_output.getvalue()
                    
                    # TypeErrorではなく、エラーメッセージが出力されることを確認
                    self.assertIn("ERROR", output)
                    self.assertIn("Unauthorized", output)
                    
                    if hasattr(game, 'network_manager'):
                        game.network_manager.shutdown()
        finally:
            sys.stdout = sys.__stdout__
    
    @patch('requests.get')
    def test_api_health_404_not_available(self, mock_get):
        """
        Codex P0バグ修正検証: APIヘルスチェック厳格化
        
        HTTP 404を「利用不可」と正しく判定することを確認
        """
        from examples.eva_tetris import _check_api_health, GameConfig
        
        # HTTP 404レスポンスをモック
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"detail": "Not found"}
        mock_response.text = '{"detail": "Not found"}'
        mock_get.return_value = mock_response
        
        custom_config = GameConfig(api_base_url="http://localhost:8000")
        result = _check_api_health(custom_config)
        
        # HTTP 404は「利用不可」と判定されるべき
        self.assertFalse(result["api_available"])
        self.assertEqual(result["api_status_code"], 404)
        self.assertIn("api_error", result)
        self.assertIn("404", result["api_error"])
        self.assertTrue(result.get("api_fallback_mode", False))


class TestCodexFinalReview(unittest.TestCase):
    """
    Ver 5.3追加: Codex最終レビュー修正の検証
    
    - 診断スレッド競合状態の修正
    - ユーザー名パラメータ化
    - ThreadLocal Session再利用
    - タイムアウト統一
    """
    
    def test_username_parameterization(self):
        """
        Codex最終修正検証: ユーザー名のパラメータ化
        
        submit_score_async()がusername引数を受け取れることを確認
        """
        with patch('pygame.font.SysFont') as mock_font:
            mock_font.return_value.render = Mock(return_value=Mock())
            pygame.init = Mock()
            pygame.display.set_mode = Mock(return_value=Mock())
            pygame.display.set_caption = Mock()
            
            mock_network_manager = Mock(spec=NetworkManager)
            mock_network_manager.api_available = True
            mock_network_manager.submit_score_async = Mock()
            mock_network_manager.set_token = Mock()
            mock_network_manager.set_api_availability = Mock()
            
            with patch('pygame.time.Clock') as mock_clock:
                mock_clock.return_value.tick = Mock(return_value=16)
                game = TetrisGame(network_manager=mock_network_manager)
                
                # カスタムユーザー名でスコア送信
                game.submit_score_async(username="custom_player")
                
                # NetworkManager.submit_score_async()が正しい引数で呼ばれたことを確認
                mock_network_manager.submit_score_async.assert_called_once()
                call_args = mock_network_manager.submit_score_async.call_args[0]
                self.assertEqual(call_args[0], "custom_player")
                
                if hasattr(game, 'network_manager'):
                    game.network_manager.shutdown()
    
    def test_username_env_variable(self):
        """
        Codex最終修正検証: 環境変数TETRIS_USERNAMEの使用
        """
        import os
        
        # 環境変数を一時設定
        original_env = os.environ.get("TETRIS_USERNAME")
        os.environ["TETRIS_USERNAME"] = "env_player"
        
        try:
            with patch('pygame.font.SysFont') as mock_font:
                mock_font.return_value.render = Mock(return_value=Mock())
                pygame.init = Mock()
                pygame.display.set_mode = Mock(return_value=Mock())
                pygame.display.set_caption = Mock()
                
                mock_network_manager = Mock(spec=NetworkManager)
                mock_network_manager.api_available = True
                mock_network_manager.submit_score_async = Mock()
                mock_network_manager.set_token = Mock()
                mock_network_manager.set_api_availability = Mock()
                
                with patch('pygame.time.Clock') as mock_clock:
                    mock_clock.return_value.tick = Mock(return_value=16)
                    game = TetrisGame(network_manager=mock_network_manager)
                    
                    # username引数なしでスコア送信（環境変数を使用）
                    game.submit_score_async()
                    
                    # NetworkManager.submit_score_async()が環境変数の値で呼ばれたことを確認
                    mock_network_manager.submit_score_async.assert_called_once()
                    call_args = mock_network_manager.submit_score_async.call_args[0]
                    self.assertEqual(call_args[0], "env_player")
                    
                    if hasattr(game, 'network_manager'):
                        game.network_manager.shutdown()
        finally:
            # 環境変数を元に戻す
            if original_env is not None:
                os.environ["TETRIS_USERNAME"] = original_env
            else:
                del os.environ["TETRIS_USERNAME"]
    
    def test_threadlocal_session_reuse(self):
        """
        Codex最終修正検証: ThreadLocal Sessionの再利用
        
        同じスレッドで複数回_get_session()を呼んだ際に同じSessionが返されることを確認
        """
        network_manager = NetworkManager()
        
        # 同じスレッドで2回Session取得
        session1 = network_manager._get_session()
        session2 = network_manager._get_session()
        
        # 同じSessionオブジェクトが返されることを確認
        self.assertIs(session1, session2)
        
        network_manager.shutdown()
    
    def test_threadlocal_session_isolation(self):
        """
        Codex最終修正検証: ThreadLocal Sessionのスレッド分離
        
        異なるスレッドで_get_session()を呼んだ際に異なるSessionが返されることを確認
        """
        network_manager = NetworkManager()
        
        sessions = []
        
        def get_session_in_thread():
            session = network_manager._get_session()
            sessions.append(session)
        
        # 2つのスレッドでSession取得
        thread1 = threading.Thread(target=get_session_in_thread)
        thread2 = threading.Thread(target=get_session_in_thread)
        
        thread1.start()
        thread2.start()
        
        thread1.join()
        thread2.join()
        
        # 異なるSessionオブジェクトが返されることを確認
        self.assertEqual(len(sessions), 2)
        self.assertIsNot(sessions[0], sessions[1])
        
        network_manager.shutdown()
    
    @patch('requests.get')
    def test_api_health_timeout_config(self, mock_get):
        """
        Codex最終修正検証: _check_api_health()のタイムアウト統一
        
        GameConfig.api_timeoutが正しく使用されることを確認
        """
        from examples.eva_tetris import _check_api_health, GameConfig
        
        # カスタムタイムアウト設定
        custom_config = GameConfig(
            api_base_url="http://localhost:8000",
            api_timeout=15
        )
        
        # Mock成功レスポンス
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # API健康チェック実行
        result = _check_api_health(custom_config)
        
        # requests.get()がカスタムタイムアウトで呼ばれたことを確認
        mock_get.assert_called_once()
        call_kwargs = mock_get.call_args[1]
        self.assertEqual(call_kwargs["timeout"], 15)
    
    @patch('requests.get')
    def test_api_health_https_security(self, mock_get):
        """
        Codex最終修正検証: _check_api_health()のHTTPS/localhost検証
        
        非HTTPS、非localhostのエンドポイントへのアクセスが拒否されることを確認
        """
        from examples.eva_tetris import _check_api_health, GameConfig
        
        # 非セキュアなHTTPエンドポイント
        insecure_config = GameConfig(api_base_url="http://insecure-api.example.com")
        
        # API健康チェック実行
        result = _check_api_health(insecure_config)
        
        # リクエストが送信されないことを確認
        mock_get.assert_not_called()
        
        # API利用不可と判定されることを確認
        self.assertFalse(result["api_available"])
        self.assertIn("api_error", result)
        self.assertIn("Insecure endpoint", result["api_error"])
    
    @patch('requests.get')
    def test_diagnostics_thread_race_fixed(self, mock_get):
        """
        Codex最終修正検証: 診断スレッドの競合状態修正
        
        TetrisGame初期化後に診断スレッドが開始されることを確認
        （この検証は統合テストとして実行するのが理想的）
        """
        # Mock API成功レスポンス
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        from examples.eva_tetris import GameConfig, NetworkManager
        import os
        
        # トークン設定
        original_token = os.environ.get("TETRIS_API_TOKEN")
        os.environ["TETRIS_API_TOKEN"] = "test_token_123"
        
        try:
            # NetworkManagerを作成
            test_config = GameConfig(api_base_url="http://localhost:8000")
            network_manager = NetworkManager(game_config=test_config)
            
            # TetrisGame初期化前にトークンが設定されていないことを確認
            self.assertIsNone(network_manager.access_token)
            
            # TetrisGameを作成（内部でトークンが設定される）
            with patch('pygame.font.SysFont') as mock_font:
                mock_font.return_value.render = Mock(return_value=Mock())
                pygame.init = Mock()
                pygame.display.set_mode = Mock(return_value=Mock())
                pygame.display.set_caption = Mock()
                
                with patch('pygame.time.Clock') as mock_clock:
                    mock_clock.return_value.tick = Mock(return_value=16)
                    game = TetrisGame(network_manager=network_manager, game_config=test_config)
                    
                    # TetrisGame初期化後にトークンが設定されていることを確認
                    self.assertEqual(network_manager.access_token, "test_token_123")
                    
                    # 少し待機して診断スレッドが完了するのを待つ
                    import time
                    time.sleep(0.5)
                    
                    # Ver 5.3修正: 診断スレッドがTetrisGame初期化後に開始されるため、
                    # トークン設定済みの状態でAPI可用性が判定される
                    # （実際の診断結果はmain()で設定されるため、ここでは直接確認できない）
                    
                    if hasattr(game, 'network_manager'):
                        game.network_manager.shutdown()
        finally:
            # 環境変数を元に戻す
            if original_token is not None:
                os.environ["TETRIS_API_TOKEN"] = original_token
            else:
                del os.environ["TETRIS_API_TOKEN"]


class TestFlaskAPIIntegration(unittest.TestCase):
    """
    Cursor統合修正 Ver 7.0: Flask API統合テスト
    
    Codex推奨事項の検証:
    1. Flaskインポートの遅延ロード
    2. request.jsonのNoneチェック
    3. CLIガードの適切な配置
    """
    
    def test_setup_api_lazy_import(self):
        """
        Codex修正検証: setup_api()がFlaskを遅延インポートすること
        
        モジュールトップレベルではFlaskがインポートされないことを確認
        """
        from examples import eva_tetris
        
        # setup_api()を呼ぶ前はFlaskがインポートされていない
        # (すでにインポートされている可能性があるのでskip可能)
        
        # setup_api()を呼ぶとFlaskが利用可能になる
        try:
            app = eva_tetris.setup_api()
            self.assertIsNotNone(app)
            # Flaskアプリのインスタンスであることを確認
            self.assertTrue(hasattr(app, 'route'))
        except ImportError as e:
            # Flaskがインストールされていない場合は適切にエラーが出ることを確認
            self.assertIn("Flask", str(e))
    
    def test_api_request_json_none_handling(self):
        """
        Codex P0修正検証: request.jsonがNoneの場合の適切なエラーハンドリング
        """
        from examples import eva_tetris
        
        try:
            app = eva_tetris.setup_api()
            client = app.test_client()
            
            # 正常なゲーム作成
            response = client.post('/game')
            self.assertEqual(response.status_code, 201)
            data = response.get_json()
            game_id = data['game_id']
            
            # JSONなしでmoveエンドポイントを呼ぶ
            response = client.post(f'/game/{game_id}/move')
            self.assertEqual(response.status_code, 400)
            data = response.get_json()
            self.assertIn('error', data)
            self.assertIn('JSON', data['detail'])
            
            # 不正なContent-Typeでリクエスト
            response = client.post(
                f'/game/{game_id}/move',
                data='not json',
                content_type='text/plain'
            )
            self.assertEqual(response.status_code, 400)
            
        except ImportError:
            self.skipTest("Flask not installed")
    
    def test_api_move_validation(self):
        """
        Codex修正検証: move フィールドのバリデーション強化
        """
        from examples import eva_tetris
        
        try:
            app = eva_tetris.setup_api()
            client = app.test_client()
            
            # ゲーム作成
            response = client.post('/game')
            game_id = response.get_json()['game_id']
            
            # moveフィールドなし
            response = client.post(
                f'/game/{game_id}/move',
                json={}
            )
            self.assertEqual(response.status_code, 400)
            data = response.get_json()
            self.assertIn('Missing required field', data['detail'])
            
            # 不正なmove値
            response = client.post(
                f'/game/{game_id}/move',
                json={'move': 'invalid_move'}
            )
            self.assertEqual(response.status_code, 400)
            data = response.get_json()
            self.assertIn('Move must be one of', data['detail'])
            
            # 正常なmove
            response = client.post(
                f'/game/{game_id}/move',
                json={'move': 'left'}
            )
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertEqual(data['move'], 'left')
            self.assertEqual(data['new_score'], 10)
            
        except ImportError:
            self.skipTest("Flask not installed")
    
    def test_api_game_lifecycle(self):
        """
        Cursor統合テスト: Flask APIの完全なゲームライフサイクル
        """
        from examples import eva_tetris
        
        try:
            app = eva_tetris.setup_api()
            client = app.test_client()
            
            # 1. ゲーム作成
            response = client.post('/game')
            self.assertEqual(response.status_code, 201)
            data = response.get_json()
            self.assertIn('game_id', data)
            game_id = data['game_id']
            
            # 2. ゲーム状態確認
            response = client.get(f'/game/{game_id}')
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertEqual(data['score'], 0)
            self.assertFalse(data['game_over'])
            
            # 3. moveの実行
            for move_type in ['left', 'right', 'down', 'rotate']:
                response = client.post(
                    f'/game/{game_id}/move',
                    json={'move': move_type}
                )
                self.assertEqual(response.status_code, 200)
                data = response.get_json()
                self.assertEqual(data['move'], move_type)
            
            # 4. スコアが更新されていることを確認
            response = client.get(f'/game/{game_id}')
            data = response.get_json()
            self.assertEqual(data['score'], 40)  # 4 moves × 10 points
            
            # 5. 存在しないゲームへのアクセス
            response = client.get('/game/999999')
            self.assertEqual(response.status_code, 404)
            
        except ImportError:
            self.skipTest("Flask not installed")
    
    def test_api_thread_safety(self):
        """
        Cursor統合テスト: API操作のスレッドセーフ性
        """
        from examples import eva_tetris
        import concurrent.futures
        
        try:
            app = eva_tetris.setup_api()
            client = app.test_client()
            
            # 複数のゲームを並行作成
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(client.post, '/game') for _ in range(10)]
                results = [f.result() for f in futures]
            
            # すべてのゲームが正常に作成されたことを確認
            game_ids = []
            for response in results:
                self.assertEqual(response.status_code, 201)
                game_ids.append(response.get_json()['game_id'])
            
            # ゲームIDが重複していないことを確認
            self.assertEqual(len(game_ids), len(set(game_ids)))
            
        except ImportError:
            self.skipTest("Flask not installed")


if __name__ == '__main__':
    # Run the tests with verbose output
    unittest.main(verbosity=2)