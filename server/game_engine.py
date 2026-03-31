"""Game engine - handles snake movement, collisions, and food generation."""

import random
import logging
from typing import Dict, List, Tuple

from .config import WIDTH, HEIGHT

logger = logging.getLogger(__name__)

# Type aliases
Position = Tuple[int, int]
Snake = List[Position]

# Valid directions
VALID_DIRECTIONS = {"UP", "DOWN", "LEFT", "RIGHT"}
OPPOSITE_DIRECTIONS = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT",
}


def new_snake() -> Snake:
    """Create a new snake at a random position on the grid.

    Returns:
        A list containing a single position tuple (the snake head).
    """
    x = random.randint(5, WIDTH - 5)
    y = random.randint(5, HEIGHT - 5)
    logger.debug("New snake spawned at (%d, %d)", x, y)
    return [(x, y)]


def generate_food() -> Position:
    """Generate a random food position on the grid.

    Returns:
        A tuple (x, y) representing the food position.
    """
    return (random.randint(0, WIDTH - 1), random.randint(0, HEIGHT - 1))


def move_snake(snake: Snake, direction: str) -> Position:
    """Calculate the new head position based on current direction.

    Args:
        snake: The snake body as a list of positions.
        direction: The movement direction ("UP", "DOWN", "LEFT", "RIGHT").

    Returns:
        The new head position as a tuple (x, y).
    """
    x, y = snake[0]

    if direction == "UP":
        y -= 1
    elif direction == "DOWN":
        y += 1
    elif direction == "LEFT":
        x -= 1
    elif direction == "RIGHT":
        x += 1

    return (x, y)


def check_wall_collision(position: Position) -> bool:
    """Check if a position is outside the grid boundaries.

    Args:
        position: The (x, y) position to check.

    Returns:
        True if the position collides with a wall.
    """
    x, y = position
    return x < 0 or y < 0 or x >= WIDTH or y >= HEIGHT


def check_self_collision(position: Position, snake: Snake) -> bool:
    """Check if a position collides with the snake's own body.

    Args:
        position: The (x, y) position to check.
        snake: The snake body as a list of positions.

    Returns:
        True if the position is inside the snake body.
    """
    return position in snake


def check_other_collision(
    position: Position, pid: str, players: Dict[str, Snake]
) -> bool:
    """Check if a position collides with another player's snake.

    Args:
        position: The (x, y) position to check.
        pid: The player ID to exclude from the check.
        players: Dictionary mapping player IDs to their snake bodies.

    Returns:
        True if the position collides with another player's snake.
    """
    for other_id, other_snake in players.items():
        if other_id != pid and position in other_snake:
            return True
    return False


def is_valid_direction(new_direction: str, current_direction: str) -> bool:
    """Check if a direction change is valid (not a 180° reversal).

    Args:
        new_direction: The requested new direction.
        current_direction: The current movement direction.

    Returns:
        True if the direction change is allowed.
    """
    if new_direction not in VALID_DIRECTIONS:
        return False
    return OPPOSITE_DIRECTIONS.get(current_direction) != new_direction


def update_game_state(game_state: dict, directions: Dict[str, str]) -> dict:
    """Process one tick of the game loop.

    Moves all snakes, checks collisions, handles food consumption,
    and respawns dead snakes.

    Args:
        game_state: The current game state dictionary.
        directions: Dictionary mapping player IDs to their current direction.

    Returns:
        The updated game state.
    """
    for pid, snake in list(game_state["players"].items()):
        direction = directions.get(pid, "RIGHT")
        new_head = move_snake(snake, direction)

        # Check wall collision
        if check_wall_collision(new_head):
            logger.info("Player %s hit a wall", pid[:8])
            game_state["players"][pid] = new_snake()
            continue

        # Check self collision
        if check_self_collision(new_head, snake):
            logger.info("Player %s hit itself", pid[:8])
            game_state["players"][pid] = new_snake()
            continue

        # Check collision with other players
        if check_other_collision(new_head, pid, game_state["players"]):
            logger.info("Player %s hit another player", pid[:8])
            game_state["players"][pid] = new_snake()
            continue

        # Move the snake
        snake.insert(0, new_head)

        # Check food consumption
        if new_head == tuple(game_state["food"]):
            logger.debug("Player %s ate food", pid[:8])
            game_state["food"] = generate_food()
        else:
            snake.pop()

    return game_state
