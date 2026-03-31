"""Server configuration and constants."""

import argparse

# Grid dimensions
WIDTH = 30
HEIGHT = 30

# Network defaults
DEFAULT_HOST = "localhost"
DEFAULT_PORT = 5000

# Game timing
TICK_RATE = 0.15  # seconds between game ticks


def parse_args():
    """Parse command-line arguments for server configuration."""
    parser = argparse.ArgumentParser(description="Snake Game Multiplayer - Server")
    parser.add_argument(
        "--host",
        type=str,
        default=DEFAULT_HOST,
        help=f"Host address to bind (default: {DEFAULT_HOST})",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Port to listen on (default: {DEFAULT_PORT})",
    )
    return parser.parse_args()
