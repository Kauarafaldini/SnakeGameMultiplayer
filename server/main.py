"""Snake Game Multiplayer - Server entry point.

Usage:
    python -m server.main [--host HOST] [--port PORT]
"""

import time
import logging
import threading

from .config import parse_args, TICK_RATE
from .game_engine import update_game_state
from .network import (
    game_state,
    directions,
    state_lock,
    broadcast_state,
    start_server,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def game_loop() -> None:
    """Main game loop - updates game state and broadcasts to clients.

    Runs continuously at the configured tick rate, processing
    game logic and sending state updates to all connected players.
    """
    logger.info("Game loop started (tick rate: %.2fs)", TICK_RATE)

    while True:
        with state_lock:
            update_game_state(game_state, directions)
        broadcast_state()
        time.sleep(TICK_RATE)


def main() -> None:
    """Server entry point - parses args, starts game loop and server."""
    args = parse_args()

    logger.info("=== Snake Game Multiplayer Server ===")
    logger.info("Starting on %s:%d", args.host, args.port)

    # Start game loop in background thread
    game_thread = threading.Thread(target=game_loop, daemon=True)
    game_thread.start()

    # Start server (blocks main thread)
    start_server(args.host, args.port)


if __name__ == "__main__":
    main()
