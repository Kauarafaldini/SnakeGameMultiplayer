import socket
import threading
import json
import random
import time
import uuid

HOST = '192.169.20.56'
PORT = 5000

clients = {}
directions = {}

WIDTH = 30
HEIGHT = 30

def new_snake():
    return [(random.randint(5, WIDTH-5), random.randint(5, HEIGHT-5))]

game_state = {
    "players": {},
    "food": (10, 10)
}

def generate_food():
    return (random.randint(0, WIDTH-1), random.randint(0, HEIGHT-1))

def move_snake(snake, direction):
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

def game_loop():
    global game_state

    while True:
        for pid, snake in list(game_state["players"].items()):
            direction = directions.get(pid, "RIGHT")

            new_head = move_snake(snake, direction)
            x, y = new_head

            # parede
            if x < 0 or y < 0 or x >= WIDTH or y >= HEIGHT:
                game_state["players"][pid] = new_snake()
                continue

            # corpo próprio
            if new_head in snake:
                game_state["players"][pid] = new_snake()
                continue

            # outros jogadores
            for other_id, other_snake in game_state["players"].items():
                if other_id != pid and new_head in other_snake:
                    game_state["players"][pid] = new_snake()
                    break

            snake.insert(0, new_head)

            if new_head == tuple(game_state["food"]):
                game_state["food"] = generate_food()
            else:
                snake.pop()

        # envia estado com delimitador
        msg = (json.dumps(game_state) + "\n").encode()

        for c in list(clients.values()):
            try:
                c.sendall(msg)
            except:
                pass

        time.sleep(0.15)

def handle_client(conn, addr):
    pid = str(uuid.uuid4())
    print("Jogador conectado:", pid)

    clients[pid] = conn
    directions[pid] = "RIGHT"
    game_state["players"][pid] = new_snake()

    # envia o ID pro cliente
    conn.sendall((json.dumps({"your_id": pid}) + "\n").encode())

    buffer = ""

    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break

            buffer += data.decode()

            while "\n" in buffer:
                msg, buffer = buffer.split("\n", 1)
                try:
                    data_json = json.loads(msg)
                    if "direction" in data_json:
                        directions[pid] = data_json["direction"]
                except:
                    pass

    finally:
        print("Jogador saiu:", pid)
        clients.pop(pid, None)
        directions.pop(pid, None)
        game_state["players"].pop(pid, None)
        conn.close()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

print("Servidor rodando...")

threading.Thread(target=game_loop, daemon=True).start()

while True:
    conn, addr = server.accept()
    threading.Thread(target=handle_client, args=(conn, addr)).start()