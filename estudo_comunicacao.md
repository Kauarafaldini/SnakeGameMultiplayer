# Guia de Estudo: Arquitetura de Comunicação (CobraMultiplayer)

Este guia apresenta um resumo detalhado de como a comunicação entre o cliente e o servidor funciona neste projeto. O projeto utiliza **Sockets TCP brutos** com mensagens codificadas em **JSON Delimitado por Quebra de Linha (NDJSON)**.

## 1. Visão Geral da Arquitetura

O modelo de comunicação do CobraMultiplayer segue um padrão **Cliente-Servidor Autorizado**:
- **Servidor:** O servidor possui a autoridade sobre o estado real do jogo (Game State). Ele roda um loop principal que atualiza a posição das cobras, comida, etc., e periodicamente envia o estado completo para todos os clientes conectados (processo conhecido como *Broadcast*).
- **Cliente:** O cliente é primariamente um visualizador (Renderer). Sua função na comunicação é dupla:
  1. Receber as atualizações do estado do jogo (Game State) do servidor e renderizá-las.
  2. Enviar ações do jogador (mudanças de direção) para o servidor.

## 2. Protocolo Utilizado: Sockets TCP + JSON

A aplicação não utiliza bibliotecas de alto nível como WebSockets, HTTP ou Socket.IO. A comunicação ocorre em um nível mais baixo:
- **Transporte:** `socket.socket(socket.AF_INET, socket.SOCK_STREAM)` - Sockets TCP normais para garantir a entrega das mensagens em ordem.
- **Formatação (Payload):** O conteúdo da mensagem é serializado em JSON (`json.dumps` / `json.loads`).
- **Delimitação de Mensagens:** Como a rede envia dados em fluxo contínuo de bytes (stream), um cliente pode receber múltiplas mensagens aglutinadas num único `.recv()`. Para resolver isso, o projeto usa **Delimitação por Quebra de Linha (`\n`)**.
  - O emissor sempre envia uma quebra de linha após o JSON: `json_string + "\n"`.
  - O receptor acumula bytes em um `buffer` e corta as mensagens através do caractere `\n`.

## 3. Fluxo de Conexão e Handshake

O processo de entrada de um novo player no servidor ocorre da seguinte forma:

1. **Conexão:** O cliente requisita conexão no host e porta definidos ([client/python/network.py](file:///c:/Users/mateu/CobraMultiplayer/client/python/network.py) -> `.connect()`).
2. **Handshake do Servidor:** Assim que aceita a conexão, o servidor gera um UUID (Unique ID) para aquele jogador. Isso ajuda a evitar bots/scanners espúrios poluindo as sessões. O servidor envia imediatamente a mensagem:
   ```json
   {"your_id": "123e4567-e89b-12d3..."}
   ```
3. **Registro do Cliente:** O cliente intercepta essa mensagem específica e salva seu ID em `self.my_id`. Isso oficializa a entrada do jogador.

## 4. Comunicação Cíclica (Durante o Jogo)

Após o handshake, a comunicação entra no ciclo real do jogo:

### Do Cliente para o Servidor (Input)
- O jogador aperta uma seta no teclado.
- O jogo chama a função `.send_direction(dir)`.
- O cliente formata a string e envia na rede:
  ```json
  {"direction": "UP"}\n
  ```
- No servidor ([server/network.py](file:///c:/Users/mateu/CobraMultiplayer/server/network.py)), o JSON é decodificado e a direção validada e guardada no dicionário global `directions` para o respectivo jogador.

### Do Servidor para o Cliente (Game State)
- O servidor roda o [game_loop](file:///c:/Users/mateu/CobraMultiplayer/server/main.py#30-43) num intervalo constante (o `TICK_RATE`), definindo a velocidade do jogo.
- A cada tick (ex: a cada 0.1s), após atualizar as regras (a cobra andou, comeu maçã, etc), o servidor empacota o estado completo:
  ```json
  {
    "players": {
      "id-jogador-1": [[10, 10], [9, 10], ...],
      "id-jogador-2": [[5, 5], ...]
    },
    "food": [15, 20]
  }
  ```
- Usa o método [broadcast_state()](file:///c:/Users/mateu/CobraMultiplayer/server/network.py#26-45) para enviar esse JSON gigantesco (com `\n` no final) para o *socket* de todos os clientes registrados.
- O cliente, na sua thread separada de escuta ([_receive_loop](file:///c:/Users/mateu/CobraMultiplayer/client/python/network.py#59-80)), capta o JSON, repassa para a variável `self.game_state` e o renderer cuida de desenhar a nova tela.

## 5. Lidando com Concorrência

Como ocorrem vários recebimentos e processamentos ao mesmo tempo? O Pygame/Game Loop roda em uma Thread e as leituras de conexão rodam em outra, para não congelar o jogo quando o socket espera por rede.

- **Servidor:** Cada jogador conectado dispara uma *Thread* nova rodando a função [handle_client()](file:///c:/Users/mateu/CobraMultiplayer/server/network.py#60-124). Essa Thread entra em um `while True` para receber inputs do cliente infinitamente. Há também um `threading.Lock()` (em `state_lock`) que previne que o loop principal e as threads individuais alterem os dados (como a posição da cobra) no exato mesmo nanossegundo.
- **Cliente:** Roda uma *Background Thread* chamada [_receive_loop()](file:///c:/Users/mateu/CobraMultiplayer/client/python/network.py#59-80). O Pygame renderiza quadros livresmente usando o valor mais recente que foi salvo em `self.game_state` por esta thread concorrente.

## 6. Pontos que podem ser estudados / Melhorados futuramente

Se estiver usando o projeto para estudos profundos de rede, note o seguinte:
- **Lag e Interpolação:** O cliente atualmente aguarda receber o estado do servidor para desenhar a posição da cobra na tela. Isso significa que, se houver lag, os controles parecerão pesados. Jogos avançados usam *Client-Side Prediction* (o cliente estima o movimento antes de ser confirmado e conserta em caso de erro).
- **Tráfego de Rede Otimizado:** O estado inteiro (cada bloco da cobra de todos os jogadores) trafega repetidas vezes. Para dezenas de jogadores com cobras gigantescas, o JSON fica enorme de ser enviado a cada ~100ms. Uma evolução natural é enviar apenas o que mudou (Deltas de Estado).

--- 
*Bons estudos no código e arquitetura de comunicação!*
