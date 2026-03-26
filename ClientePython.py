import socket
import json
import threading
import pygame

HOST = '192.169.20.56'  # EX: 192.168.0.10
PORT = 5000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

game_state = {}
my_id = None
current_direction = "RIGHT"

CELL = 20
WIDTH = 30
HEIGHT = 30

pygame.init()
screen = pygame.display.set_mode((WIDTH * CELL, HEIGHT * CELL))
clock = pygame.time.Clock()

def receive():
    global game_state, my_id
    buffer = ""

    while True:
        data = client.recv(4096)
        if not data:
            break

        buffer += data.decode()

        while "\n" in buffer:
            msg, buffer = buffer.split("\n", 1)
            try:
                data_json = json.loads(msg)

                if "your_id" in data_json:
                    my_id = data_json["your_id"]
                else:
                    game_state = data_json
            except:
                pass

threading.Thread(target=receive, daemon=True).start()

def draw():
    screen.fill((0, 0, 0))

    if not game_state:
        return

    # comida
    fx, fy = game_state["food"]
    pygame.draw.rect(screen, (255, 0, 0), (fx * CELL, fy * CELL, CELL, CELL))

    # jogadores
    for pid, snake in game_state["players"].items():
        for i, (x, y) in enumerate(snake):

            if pid == my_id:
                color = (0, 0, 255)  # SUA cobra (azul)
            else:
                color = (0, 255, 0)  # outros (verde)

            if i == 0:
                pygame.draw.rect(screen, (255, 255, 0), (x * CELL, y * CELL, CELL, CELL))
            else:
                pygame.draw.rect(screen, color, (x * CELL, y * CELL, CELL, CELL))

    pygame.display.flip()

running = True

while running:
    clock.tick(10)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            new_direction = None

            if event.key == pygame.K_w:
                new_direction = "UP"
            elif event.key == pygame.K_s:
                new_direction = "DOWN"
            elif event.key == pygame.K_a:
                new_direction = "LEFT"
            elif event.key == pygame.K_d:
                new_direction = "RIGHT"

            opposites = {
                "UP": "DOWN",
                "DOWN": "UP",
                "LEFT": "RIGHT",
                "RIGHT": "LEFT"
            }

            if new_direction and opposites[current_direction] != new_direction:
                current_direction = new_direction
                msg = json.dumps({"direction": new_direction}) + "\n"
                client.sendall(msg.encode())

    draw()

pygame.quit()