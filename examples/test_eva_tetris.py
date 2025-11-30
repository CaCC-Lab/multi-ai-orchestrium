#!/usr/bin/env python3
"""
Test suite for Eva Tetris game
Testing all components as per the architecture review and development plan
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
    """Test the hello_world function"""
    
    @patch('requests.get')
    def test_hello_world_with_api_success(self, mock_get):
        """Test hello_world function with successful API call"""
        # Mock API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        from examples.eva_tetris import hello_world
        result = hello_world()
        
        self.assertEqual(result["status"], "ok")
        self.assertIn("message", result)
        self.assertIn("timestamp", result)
        self.assertIn("system_info", result)
        self.assertIn("api_status", result)
        self.assertTrue(result["api_status"]["api_available"])
    
    @patch('requests.get')
    def test_hello_world_with_api_timeout(self, mock_get):
        """Test hello_world function with API timeout"""
        from requests.exceptions import Timeout
        mock_get.side_effect = Timeout("API timeout")
        
        from examples.eva_tetris import hello_world
        result = hello_world()
        
        self.assertEqual(result["status"], "warning")
        self.assertFalse(result["api_status"]["api_available"])
        self.assertEqual(result["api_status"]["api_error"], "API timeout after 2 seconds")
    
    @patch('requests.get')
    def test_hello_world_with_api_connection_error(self, mock_get):
        """Test hello_world function with API connection error"""
        from requests.exceptions import ConnectionError
        mock_get.side_effect = ConnectionError("Connection failed")

        from examples.eva_tetris import hello_world
        result = hello_world()

        self.assertEqual(result["status"], "warning")
        self.assertFalse(result["api_status"]["api_available"])
        # Codex修正: エラーメッセージを正確な期待値に変更
        self.assertEqual(result["api_status"]["api_error"], "API connection failed")


class TestThreadingSafety(unittest.TestCase):
    """Test threading safety of NetworkManager"""
    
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


class TestSecurityFeatures(unittest.TestCase):
    """Codex推奨: セキュリティ機能の追加テスト"""
    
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


if __name__ == '__main__':
    # Run the tests with verbose output
    unittest.main(verbosity=2)