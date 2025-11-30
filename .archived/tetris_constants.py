"""
Constants module for Eva Tetris game
Structured as suggested in Claude's architecture review
"""
from dataclasses import dataclass
from typing import Tuple

# 色の定義
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

# テトリミノの形状
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1, 1], [0, 1, 0]],  # T
    [[1, 1, 1], [1, 0, 0]],  # L
    [[1, 1, 1], [0, 0, 1]],  # J
    [[1, 1], [1, 1]],  # O
    [[0, 1, 1], [1, 1, 0]],  # S
    [[1, 1, 0], [0, 1, 1]]   # Z
]

# 色のリスト
COLORS = [CYAN, MAGENTA, ORANGE, BLUE, YELLOW, GREEN, RED]


@dataclass(frozen=True)
class GameConfig:
    """ゲーム設定用のデータクラス (Claudeアーキテクチャレビュー対応)"""
    screen_width: int = 800
    screen_height: int = 700
    grid_size: int = 30
    grid_width: int = 10
    grid_height: int = 20
    sidebar_width: int = 200
    api_timeout: int = 10
    api_base_url: str = "http://localhost:8000"
    fallback_token: str = "dummy_token_for_demo"