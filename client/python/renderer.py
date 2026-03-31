"""Renderer module - handles pygame display and drawing."""

import pygame
import logging
from typing import Dict, List, Tuple, Optional

from .config import (
    CELL_SIZE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    COLOR_BACKGROUND,
    COLOR_FOOD,
    COLOR_SELF,
    COLOR_OTHER,
    COLOR_HEAD,
    COLOR_TEXT,
)

logger = logging.getLogger(__name__)


class GameRenderer:
    """Handles all pygame rendering for the Snake game.

    Attributes:
        screen: The pygame display surface.
        clock: The pygame clock for frame rate control.
        font: The font used for text rendering.
    """

    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Snake Game Multiplayer")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24)
        self.small_font = pygame.font.SysFont("Arial", 16)
        logger.info("Renderer initialized (%dx%d)", WINDOW_WIDTH, WINDOW_HEIGHT)

    def draw_frame(
        self,
        game_state: dict,
        my_id: Optional[str],
    ) -> None:
        """Render a complete game frame.

        Args:
            game_state: The current game state from the server.
            my_id: The local player's ID for color differentiation.
        """
        self.screen.fill(COLOR_BACKGROUND)
        self._draw_grid()

        if not game_state:
            self._draw_text("Aguardando dados do servidor...", center=True)
            pygame.display.flip()
            return

        self._draw_food(game_state.get("food", (0, 0)))
        self._draw_players(game_state.get("players", {}), my_id)
        self._draw_score(game_state.get("players", {}), my_id)

        pygame.display.flip()

    def draw_connecting(self, host: str, port: int) -> None:
        """Draw the connecting screen.

        Args:
            host: The server host being connected to.
            port: The server port being connected to.
        """
        self.screen.fill(COLOR_BACKGROUND)
        self._draw_text("Conectando...", center=True)
        self._draw_text(
            f"{host}:{port}",
            center=True,
            y_offset=40,
            font=self.small_font,
        )
        pygame.display.flip()

    def draw_disconnected(self) -> None:
        """Draw the disconnected screen."""
        self.screen.fill(COLOR_BACKGROUND)
        self._draw_text("Desconectado", center=True)
        self._draw_text(
            "Servidor encerrou a conexão",
            center=True,
            y_offset=40,
            font=self.small_font,
        )
        pygame.display.flip()

    def _draw_grid(self) -> None:
        """Draw a subtle grid overlay."""
        grid_color = (30, 30, 45)
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, grid_color, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, grid_color, (0, y), (WINDOW_WIDTH, y))

    def _draw_food(self, food: Tuple[int, int]) -> None:
        """Draw the food item.

        Args:
            food: The food position as (x, y) grid coordinates.
        """
        fx, fy = food
        rect = pygame.Rect(fx * CELL_SIZE, fy * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, COLOR_FOOD, rect)
        # Add a slight inner highlight
        inner = rect.inflate(-4, -4)
        pygame.draw.rect(self.screen, (255, 120, 100), inner)

    def _draw_players(
        self,
        players: Dict[str, List[List[int]]],
        my_id: Optional[str],
    ) -> None:
        """Draw all player snakes.

        Args:
            players: Dictionary mapping player IDs to their snake bodies.
            my_id: The local player's ID for color differentiation.
        """
        for pid, snake in players.items():
            is_self = pid == my_id
            body_color = COLOR_SELF if is_self else COLOR_OTHER

            for i, segment in enumerate(snake):
                x, y = segment
                rect = pygame.Rect(
                    x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE
                )

                if i == 0:
                    # Head - use distinct color
                    pygame.draw.rect(self.screen, COLOR_HEAD, rect)
                else:
                    pygame.draw.rect(self.screen, body_color, rect)
                    # Subtle border between segments
                    pygame.draw.rect(self.screen, COLOR_BACKGROUND, rect, 1)

    def _draw_score(
        self,
        players: Dict[str, List[List[int]]],
        my_id: Optional[str],
    ) -> None:
        """Draw the player's score (snake length).

        Args:
            players: Dictionary mapping player IDs to their snake bodies.
            my_id: The local player's ID.
        """
        if my_id and my_id in players:
            score = len(players[my_id]) - 1  # Score = segments beyond head
            text = self.small_font.render(f"Score: {score}", True, COLOR_TEXT)
            self.screen.blit(text, (10, 10))

        # Player count
        count = len(players)
        text = self.small_font.render(f"Players: {count}", True, COLOR_TEXT)
        self.screen.blit(text, (WINDOW_WIDTH - 110, 10))

    def _draw_text(
        self,
        text: str,
        center: bool = False,
        y_offset: int = 0,
        font: Optional[pygame.font.Font] = None,
    ) -> None:
        """Draw text on screen.

        Args:
            text: The text string to render.
            center: Whether to center the text on screen.
            y_offset: Vertical offset from center (if centered).
            font: The font to use (defaults to self.font).
        """
        if font is None:
            font = self.font
        surface = font.render(text, True, COLOR_TEXT)
        if center:
            rect = surface.get_rect(
                center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + y_offset)
            )
        else:
            rect = surface.get_rect(topleft=(10, 10 + y_offset))
        self.screen.blit(surface, rect)

    def tick(self, fps: int) -> None:
        """Control frame rate.

        Args:
            fps: Target frames per second.
        """
        self.clock.tick(fps)

    @staticmethod
    def quit() -> None:
        """Shut down pygame."""
        pygame.quit()
