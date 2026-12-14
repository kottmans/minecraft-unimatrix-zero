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
| pack.toml | Modpack definition |
| index.toml | Packwiz file index |
| launcher/ | Release channel selectors and launcher helper |
| scripts/server/ | Server artifact staging and verification tooling |
| server/config/ | Captured server configuration snapshot (reference, not deployed automatically) |
| server/templates/ | Sanitized server configuration templates |
| docs/ | Operations runbook and development guide |
| .github/workflows/ | GitHub Pages publication |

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

The baseline server is operational at last verification.
Client synchronization and the API-backed release selector
are verified on Linux, and server releases can be staged
and boot-tested in isolation. Nightly server backups have
passed an isolated restore test. A production deployment
procedure and stable client cutover remain before the first
formal release and the RPG expansion.

## Project documentation

| Document | Purpose |
| --- | --- |
| [Project](PROJECT.md) | Requirements, architecture, decisions, roadmap and testing policy |
| [Active tasks](TASKS.md) | Unfinished work and acceptance criteria |
| [Completed tasks](COMPLETED_TASKS.md) | Historical implementation evidence |
| [Operations](docs/OPERATIONS.md) | Server setup, networking, administration and recovery |
| [Development](docs/DEVELOPMENT.md) | Exact mod updates, client synchronization and server staging |
| [Security](SECURITY.md) | Access, secrets and vulnerability reporting |
| [Repository instructions](AGENTS.md) | Contributor scope and verification rules |
