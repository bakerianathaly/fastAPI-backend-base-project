# AGENTS.md

This file provides guidance to Claude Code (and any agent) working on this project.

> **Before writing any code**: ask about anything not covered in these docs. Align first, implement second.

## Project Overview

FastAPI + SQLModel backend. PostgreSQL (async) in production, SQLite in-memory for tests. Python 3.12, managed with uv, containerized with Docker multi-stage builds.

## Documentation

| File | Contents |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Layer flow, service pattern, models, response wrapper, DI, repository query patterns, file structure |
| [RULES.md](RULES.md) | Language rule, HTTP codes, exception ownership, validation rule, when to ask |
| [CONVENTIONS.md](CONVENTIONS.md) | Query params standard, code style, tests, dev commands, new entity checklist |

## Quick reference

**Language**: everything in English — classes, functions, variables, files, and DB field names. Only response messages and comments may be in Spanish (when the project is in Spanish). Non-negotiable. See [RULES.md](RULES.md).

**Layer flow**: `Endpoint → Service → Repository → DB`. Each layer has one responsibility. See [ARCHITECTURE.md](ARCHITECTURE.md).

**Response**: all endpoints return `APIResponse[T]` · not found → `204` · any error → `400`. See [RULES.md](RULES.md).
