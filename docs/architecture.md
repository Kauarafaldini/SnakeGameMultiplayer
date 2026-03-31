# Arquitetura do Snake Game Multiplayer

## Visão Geral

O jogo utiliza uma arquitetura **cliente-servidor** com comunicação via **TCP Sockets** e protocolo **JSON**.

## Diagrama

```
  ┌──────────────────────────────────────────────────────────────────┐
  │                         SERVIDOR                                  │
  │                                                                    │
  │  ┌─────────────┐    ┌───────────────┐    ┌──────────────────┐    │
  │  │  config.py   │    │ game_engine.py│    │   network.py     │    │
  │  │             │    │               │    │                  │    │
  │  │ • HOST      │    │ • move_snake  │    │ • start_server   │    │
  │  │ • PORT      │◄──│ • collisions  │◄──│ • handle_client  │    │
  │  │ • GRID_SIZE │    │ • food gen    │    │ • broadcast      │    │
  │  │ • TICK_RATE │    │ • game state  │    │ • state lock     │    │
  │  └─────────────┘    └───────────────┘    └──────────────────┘    │
  │                            ▲                       ▲              │
  │                            │                       │              │
  │                     ┌──────┴───────────────────────┴──────┐      │
  │                     │             main.py                  │      │
  │                     │  • Parse args                        │      │
  │                     │  • Start game loop (thread)          │      │
  │                     │  • Start TCP server                  │      │
  │                     └──────────────────────────────────────┘      │
  └──────────────────────────────┬───────────────────────────────────┘
                                 │
                          TCP/JSON (porta 5000)
                                 │
  ┌──────────────────────────────┴───────────────────────────────────┐
  │                      CLIENTE PYTHON                               │
  │                                                                    │
  │  ┌─────────────┐    ┌───────────────┐    ┌──────────────────┐    │
  │  │  config.py   │    │  network.py   │    │  renderer.py     │    │
  │  │             │    │               │    │                  │    │
  │  │ • HOST      │    │ • connect     │    │ • draw_frame     │    │
  │  │ • PORT      │◄──│ • receive     │◄──│ • draw_grid      │    │
  │  │ • CELL_SIZE │    │ • send_dir    │    │ • draw_players   │    │
  │  │ • COLORS    │    │ • disconnect  │    │ • draw_score     │    │
  │  └─────────────┘    └───────────────┘    └──────────────────┘    │
  │                            ▲                       ▲              │
  │                            │                       │              │
  │                     ┌──────┴───────────────────────┴──────┐      │
  │                     │             main.py                  │      │
  │                     │  • Parse args                        │      │
  │                     │  • Game loop (events + render)       │      │
  │                     │  • Input handling (WASD/arrows)      │      │
  │                     └──────────────────────────────────────┘      │
  └──────────────────────────────────────────────────────────────────┘
```

## Protocolo de Comunicação

### Conexão Inicial
1. Cliente conecta via TCP ao servidor
2. Servidor envia `{"your_id": "<uuid>"}` + `\n`
3. Servidor gera uma cobra para o jogador

### Loop de Jogo (servidor)
A cada tick (~150ms):
1. Move todas as cobras na direção atual
2. Verifica colisões (parede, corpo, outros jogadores)
3. Se colidiu → respawn com nova cobra
4. Se comeu comida → cresce + nova comida
5. Broadcast do estado para todos: `{"players": {...}, "food": [x, y]}` + `\n`

### Comando do Cliente
Ao pressionar uma tecla de direção:
- Envia `{"direction": "UP|DOWN|LEFT|RIGHT"}` + `\n`
- Invertida (180°) é bloqueada no cliente e validada no servidor

### Formato do Estado
```json
{
  "players": {
    "uuid-1": [[10, 5], [10, 6], [10, 7]],
    "uuid-2": [[20, 15], [20, 16]]
  },
  "food": [12, 8]
}
```

## Thread Safety

O servidor usa um `threading.Lock` (`state_lock`) para proteger o acesso ao estado do jogo:
- **Game loop thread:** lê/escreve `game_state` e `directions`
- **Client handler threads:** escrevem em `directions`, leem `clients`
- **Broadcast:** lê `game_state` e `clients`

## Decisões de Design

| Decisão | Justificativa |
|---|---|
| TCP over UDP | Simplicidade e confiabilidade para projeto educacional |
| JSON protocol | Legível, fácil de debugar, suportado em qualquer linguagem |
| UUID para player IDs | Evita colisão, não requer sequencial |
| Servidor autoritativo | Previne trapaças; toda lógica roda no servidor |
| pygame para renderização | Simples, multiplataforma, bom para aprendizado |
