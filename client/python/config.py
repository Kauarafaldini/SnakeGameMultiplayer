"""Client configuration and constants."""

import argparse

# Grid dimensions (must match server)
GRID_WIDTH = 30
GRID_HEIGHT = 30

# Rendering
CELL_SIZE = 20
WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE
WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE
FPS = 10

# Network defaults
DEFAULT_HOST = "localhost"
DEFAULT_PORT = 7777

# Colors (RGB)
COLOR_BACKGROUND = (15, 15, 25)
COLOR_FOOD = (255, 50, 50)
COLOR_SELF = (50, 100, 255)
COLOR_OTHER = (50, 220, 80)
COLOR_HEAD = (255, 220, 50)
COLOR_TEXT = (200, 200, 200)

# Direction mappings
OPPOSITE_DIRECTIONS = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT",
}


def parse_args():
    """Parse command-line arguments for client configuration."""
    parser = argparse.ArgumentParser(description="Snake Game Multiplayer - Client")
    parser.add_argument(
        "--host",
        type=str,
        default=DEFAULT_HOST,
        help=f"Server host address (default: {DEFAULT_HOST})",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Server port (default: {DEFAULT_PORT})",
    )
    return parser.parse_args()
