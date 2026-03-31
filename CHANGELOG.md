# Changelog

Todas as mudanças notáveis deste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Unreleased]

### Added
- Reestruturação do projeto em diretórios organizados (`server/`, `client/`)
- Configuração via CLI (host, port) para servidor e cliente
- Documentação completa (README, arquitetura, contribuição)
- `.gitignore`, `.editorconfig`, `LICENSE`
- Type hints, docstrings e logging em todo o código
- Padrão de commits (Conventional Commits)

## [0.1.0] - 2026-03-30

### Added
- Servidor multiplayer em Python com sockets TCP
- Cliente em Python com pygame para renderização
- Cliente em Java com Swing (legado)
- Suporte a múltiplos jogadores simultâneos
- Geração de comida aleatória
- Detecção de colisão (paredes, corpo próprio, outros jogadores)
- Comunicação via protocolo JSON sobre TCP
