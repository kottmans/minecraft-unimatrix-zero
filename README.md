# Unimatrix Zero

A curated Minecraft Fabric modpack focused on immersive
fantasy RPG survival, exploration, character progression,
multiplayer cooperation, and creative building.

## Current Platform

| Component | Version |
|---|---|
| Modpack | 1.0.0 |
| Minecraft | 26.3 |
| Fabric Loader | 0.20.1 |
| Fabric API | 0.167.0+26.3 |
| Java | 25 |

## Project Goals

- Meaningful character and equipment progression
- Diverse magic and combat playstyles
- Immersive exploration and world generation
- Village quests, relationships, and settlement development
- Farming, cooking, and peaceful profession progression
- Medieval fantasy building and decoration
- Reliable client and server synchronization
- Reproducible releases and controlled server updates

## Repository Structure

| Path | Purpose |
|---|---|
| mods/ | Versioned Packwiz mod metadata |
| server/config/ | Managed server configurations |
| server/templates/ | Reusable server configuration templates |
| pack.toml | Modpack definition |
| index.toml | Packwiz file index |

## Modpack Management

Unimatrix Zero uses Packwiz to manage mod versions,
download sources, checksums, and client/server assignments.

Third-party mod binaries are downloaded from their
original distribution sources rather than stored here.

## Development Principles

- Preserve existing worlds and player progression.
- Test changes before deploying to production.
- Keep Minecraft, Fabric, and mod versions compatible.
- Maintain reproducible releases.
- Preserve personal client settings.
- Keep server credentials and private player data
  outside version control.

## Project Status

The initial baseline is under development.
Client synchronization and server deployment automation
will be implemented before the expanded RPG release.

## Project documentation

| Document | Purpose |
| --- | --- |
| [Project](PROJECT.md) | Requirements, architecture, decisions, roadmap and testing policy |
| [Active tasks](TASKS.md) | Unfinished work and acceptance criteria |
| [Completed tasks](COMPLETED_TASKS.md) | Historical implementation evidence |
| [Operations](docs/OPERATIONS.md) | Server setup, networking, administration and recovery |
| [Development](docs/DEVELOPMENT.md) | Exact mod updates and client synchronization checks |
| [Security](SECURITY.md) | Access, secrets and vulnerability reporting |
| [Repository instructions](AGENTS.md) | Contributor scope and verification rules |

The current baseline is operational at last verification. The API-backed release selector prototype is tested on Linux; permanent endpoints, stable client cutover and verified server recovery remain pending.
