"""Network module - handles communication with the game server."""

import socket
import json
import threading
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class ServerConnection:
    """Manages the TCP connection to the game server.

    Handles connecting, receiving game state updates, and sending
    direction change commands.

    Attributes:
        host: The server host address.
        port: The server port number.
        my_id: The player's unique ID assigned by the server.
        game_state: The latest game state received from the server.
        connected: Whether the client is currently connected.
    """

    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port
        self.my_id: Optional[str] = None
        self.game_state: Dict[str, Any] = {}
        self.connected = False
        self._socket: Optional[socket.socket] = None
        self._receive_thread: Optional[threading.Thread] = None

    def connect(self) -> bool:
        """Establish connection to the game server.

        Returns:
            True if connection was successful, False otherwise.
        """
        try:
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._socket.connect((self.host, self.port))
            self.connected = True
            logger.info("Connected to server at %s:%d", self.host, self.port)

            # Start receiving in background
            self._receive_thread = threading.Thread(
                target=self._receive_loop, daemon=True
            )
            self._receive_thread.start()
            return True

        except (ConnectionRefusedError, OSError) as e:
            logger.error("Failed to connect to %s:%d - %s", self.host, self.port, e)
            self.connected = False
            return False

    def _receive_loop(self) -> None:
        """Continuously receive and process messages from the server."""
        buffer = ""

        try:
            while self.connected:
                data = self._socket.recv(4096)
                if not data:
                    logger.info("Server closed the connection")
                    break

                buffer += data.decode()

                while "\n" in buffer:
                    msg, buffer = buffer.split("\n", 1)
                    self._process_message(msg)

        except (ConnectionResetError, OSError) as e:
            logger.error("Connection lost: %s", e)
        finally:
            self.connected = False

    def _process_message(self, msg: str) -> None:
        """Parse and process a single JSON message from the server.

        Args:
            msg: The raw JSON string received.
        """
        try:
            data = json.loads(msg)

            if "your_id" in data:
                self.my_id = data["your_id"]
                logger.info("Received player ID: %s", self.my_id[:8])
            else:
                self.game_state = data
        except json.JSONDecodeError:
            logger.warning("Received invalid JSON: %s", msg[:50])

    def send_direction(self, direction: str) -> None:
        """Send a direction change command to the server.

        Args:
            direction: The new direction ("UP", "DOWN", "LEFT", "RIGHT").
        """
        if not self.connected or not self._socket:
            return

        try:
            msg = json.dumps({"direction": direction}) + "\n"
            self._socket.sendall(msg.encode())
        except (BrokenPipeError, ConnectionResetError, OSError) as e:
            logger.error("Failed to send direction: %s", e)
            self.connected = False

    def disconnect(self) -> None:
        """Close the connection to the server."""
        self.connected = False
        if self._socket:
            try:
                self._socket.close()
            except OSError:
                pass
            logger.info("Disconnected from server")
