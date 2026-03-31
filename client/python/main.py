"""Snake Game Multiplayer - Python Client entry point.

Usage:
    python -m client.python.main [--host HOST] [--port PORT]
"""

import pygame
import logging

from .config import parse_args, FPS, OPPOSITE_DIRECTIONS
from .network import ServerConnection
from .renderer import GameRenderer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def main() -> None:
    """Client entry point - connects to server and runs the game loop."""
    args = parse_args()

    logger.info("=== Snake Game Multiplayer Client ===")
    logger.info("Connecting to %s:%d", args.host, args.port)

    renderer = GameRenderer()
    renderer.draw_connecting(args.host, args.port)

    connection = ServerConnection(args.host, args.port)

    if not connection.connect():
        logger.error("Could not connect to server. Exiting...")
        renderer.draw_disconnected()
        pygame.time.wait(3000)
        renderer.quit()
        return

    current_direction = "RIGHT"
    running = True

    try:
        while running:
            renderer.tick(FPS)

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    new_direction = None

                    if event.key == pygame.K_w or event.key == pygame.K_UP:
                        new_direction = "UP"
                    elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                        new_direction = "DOWN"
                    elif event.key == pygame.K_a or event.key == pygame.K_LEFT:
                        new_direction = "LEFT"
                    elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                        new_direction = "RIGHT"
                    elif event.key == pygame.K_ESCAPE:
                        running = False

                    if (
                        new_direction
                        and OPPOSITE_DIRECTIONS.get(current_direction) != new_direction
                    ):
                        current_direction = new_direction
                        connection.send_direction(new_direction)

            # Check connection
            if not connection.connected:
                renderer.draw_disconnected()
                pygame.time.wait(3000)
                break

            # Render
            renderer.draw_frame(connection.game_state, connection.my_id)

    except KeyboardInterrupt:
        logger.info("Client interrupted by user")
    finally:
        connection.disconnect()
        renderer.quit()
        logger.info("Client shut down")


if __name__ == "__main__":
    main()
