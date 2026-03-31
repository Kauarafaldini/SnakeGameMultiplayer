# Padrão de Commits

Este projeto segue o padrão [Conventional Commits](https://www.conventionalcommits.org/) para manter um histórico claro e automatizável.

## Formato

```
<tipo>[escopo opcional]: <descrição>

[corpo opcional]

[rodapé opcional]
```

## Tipos

| Tipo | Descrição | Exemplo |
|---|---|---|
| `feat` | Nova funcionalidade | `feat: add score display to client` |
| `fix` | Correção de bug | `fix: prevent snake from moving through walls` |
| `docs` | Alteração na documentação | `docs: update README with new CLI options` |
| `refactor` | Refatoração sem alterar comportamento | `refactor: extract collision logic to separate function` |
| `style` | Formatação, ponto e vírgula, etc. | `style: fix indentation in game_engine.py` |
| `test` | Adição ou correção de testes | `test: add unit tests for collision detection` |
| `chore` | Manutenção, CI, deps | `chore: update pygame to 2.6.0` |
| `perf` | Melhoria de performance | `perf: optimize broadcast loop for many clients` |

## Regras

1. **Tipo é obrigatório** e deve ser minúsculo
2. **Descrição** deve ser no imperativo, em inglês: "add feature", não "added feature"
3. **Escopo** é opcional mas recomendado: `feat(server):`, `fix(client):`
4. **Corpo** deve explicar o "porquê" quando a mudança não for óbvia
5. **BREAKING CHANGE:** deve ser indicado no rodapé ou com `!` após o tipo

## Exemplos

### Simples
```
feat: add player name display
```

### Com escopo
```
fix(server): handle client disconnect during game loop
```

### Com corpo e rodapé
```
refactor(client): extract rendering logic into renderer module

The rendering code was mixed with game loop logic,
making it hard to test and modify independently.

BREAKING CHANGE: GameClient no longer handles rendering directly
```

### Breaking change
```
feat!: change network protocol from text to JSON

BREAKING CHANGE: Java client is no longer compatible with the server
```
