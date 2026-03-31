"""Network module - handles TCP connections and client communication."""

import socket
import threading
import json
import uuid
import logging
from typing import Dict

from .game_engine import new_snake, is_valid_direction

logger = logging.getLogger(__name__)

# Shared state (managed by the network module)
clients: Dict[str, socket.socket] = {}
directions: Dict[str, str] = {}
game_state: dict = {
    "players": {},
    "food": (10, 10),
}

# Lock for thread-safe access to shared state
state_lock = threading.Lock()


def broadcast_state() -> None:
    """Send the current game state to all connected clients.

    Encodes the game state as JSON and sends it to each client.
    Disconnects clients that fail to receive the message.
    """
    msg = (json.dumps(game_state) + "\n").encode()
    disconnected = []

    for pid, conn in list(clients.items()):
        try:
            conn.sendall(msg)
        except (BrokenPipeError, ConnectionResetError, OSError) as e:
            logger.warning("Failed to send to player %s: %s", pid[:8], e)
            disconnected.append(pid)

    # Clean up disconnected clients
    for pid in disconnected:
        remove_player(pid)


def remove_player(pid: str) -> None:
    """Remove a player from all game state dictionaries.

    Args:
        pid: The player ID to remove.
    """
    with state_lock:
        clients.pop(pid, None)
        directions.pop(pid, None)
        game_state["players"].pop(pid, None)
    logger.info("Player removed: %s", pid[:8])


def handle_client(conn: socket.socket, addr: tuple) -> None:
    """Handle communication with a single connected client.

    Registers the player, sends their ID, and processes incoming
    direction change messages.

    Args:
        conn: The client socket connection.
        addr: The client address tuple (host, port).
    """
    pid = str(uuid.uuid4())
    logger.info("Player connected: %s from %s", pid[:8], addr)

    with state_lock:
        clients[pid] = conn
        directions[pid] = "RIGHT"
        game_state["players"][pid] = new_snake()

    # Send player ID
    try:
        conn.sendall((json.dumps({"your_id": pid}) + "\n").encode())
    except (BrokenPipeError, ConnectionResetError, OSError) as e:
        logger.error("Failed to send ID to player %s: %s", pid[:8], e)
        remove_player(pid)
        return

    buffer = ""

    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break

            try:
                buffer += data.decode("utf-8")
            except UnicodeDecodeError:
                logger.warning(
                    "Received non-UTF-8 data from %s, dropping connection",
                    pid[:8],
                )
                break

            while "\n" in buffer:
                msg, buffer = buffer.split("\n", 1)
                try:
                    data_json = json.loads(msg)
                    if "direction" in data_json:
                        new_dir = data_json["direction"]
                        current_dir = directions.get(pid, "RIGHT")
                        if is_valid_direction(new_dir, current_dir):
                            with state_lock:
                                directions[pid] = new_dir
                        else:
                            logger.debug(
                                "Invalid direction change for %s: %s -> %s",
                                pid[:8],
                                current_dir,
                                new_dir,
                            )
                except json.JSONDecodeError:
                    logger.warning("Invalid JSON from player %s", pid[:8])

    except (ConnectionResetError, OSError) as e:
        logger.info("Connection lost with player %s: %s", pid[:8], e)
    finally:
        logger.info("Player disconnected: %s", pid[:8])
        remove_player(pid)
        conn.close()


def start_server(host: str, port: int) -> None:
    """Start the TCP server and accept incoming connections.

    Args:
        host: The host address to bind to.
        port: The port number to listen on.
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server.bind((host, port))
        server.listen()
        logger.info("Server running on %s:%d", host, port)

        while True:
            conn, addr = server.accept()
            thread = threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True,
            )
            thread.start()
    except KeyboardInterrupt:
        logger.info("Server shutting down...")
    except OSError as e:
        logger.error("Server error: %s", e)
    finally:
        server.close()
