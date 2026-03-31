# Guia de Contribuição

Obrigado por considerar contribuir com o Snake Game Multiplayer! 🐍

## Pré-requisitos

- Python 3.8+
- pygame 2.5+
- Git

## Setup do Ambiente

```bash
# 1. Fork e clone o repositório
git clone https://github.com/SEU_USUARIO/SnakeGameMultiplayer.git
cd SnakeGameMultiplayer

# 2. Crie um ambiente virtual
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt
```

## Fluxo de Desenvolvimento

1. **Crie uma branch** a partir de `main`:
   ```bash
   git checkout -b feat/nome-da-feature
   ```

2. **Faça suas alterações** seguindo as convenções do projeto

3. **Teste localmente**:
   ```bash
   # Terminal 1 - Servidor
   python -m server.main

   # Terminal 2 - Cliente
   python -m client.python.main
   ```

4. **Commit** seguindo o [Padrão de Commits](COMMIT_CONVENTION.md):
   ```bash
   git commit -m "feat: add new feature description"
   ```

5. **Push** e abra um Pull Request:
   ```bash
   git push origin feat/nome-da-feature
   ```

## Convenções de Código

### Python
- **Style guide:** PEP 8
- **Docstrings:** Google style
- **Type hints:** obrigatórios em todas as funções
- **Logging:** usar `logging` em vez de `print()`
- **Imports:** ordenados (stdlib → third-party → local)

### Nomenclatura
- **Funções e variáveis:** `snake_case`
- **Classes:** `PascalCase`
- **Constantes:** `UPPER_SNAKE_CASE`
- **Arquivos:** `snake_case.py`

### Estrutura de Módulos
- Cada módulo tem uma responsabilidade clara
- Docstring de módulo no topo do arquivo
- Imports organizados por categoria

## Estrutura do Projeto

```
server/          → Lógica do servidor
  config.py      → Constantes e argumentos CLI
  game_engine.py → Lógica do jogo
  network.py     → Gerenciamento de conexões
  main.py        → Entry point

client/python/   → Cliente Python
  config.py      → Constantes e argumentos CLI
  network.py     → Comunicação com servidor
  renderer.py    → Renderização pygame
  main.py        → Entry point
```

## Relatando Bugs

Ao reportar um bug, inclua:
1. Passos para reproduzir
2. Comportamento esperado
3. Comportamento observado
4. Versão do Python e pygame
5. Sistema operacional
