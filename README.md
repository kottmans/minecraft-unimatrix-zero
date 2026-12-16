# Unimatrix Zero

A curated Minecraft NeoForge modpack focused on immersive
fantasy RPG survival, exploration, character progression,
multiplayer cooperation, and creative building.

## Current Platform

| Component | Version |
|---|---|
| Modpack | 4.0.0 (in testing) |
| Minecraft | 1.21.1 |
| NeoForge | 21.1.268 |
| Java | 21 |

Versions up to 3.0.0 were for Minecraft 26.3 with Fabric. Version 4.0.0 is a new
start on a new world; the server moves to it when it is released.

See the [mod list](docs/MODS.md) for every mod in the pack and what it does.

## Joining the Server

1. Install [Prism Launcher](https://prismlauncher.org/) and sign in with your
   Microsoft account.
2. Download `unimatrix-zero-4.0.0-prism.zip` from the
   [latest release](https://github.com/kottmans/minecraft-unimatrix-zero/releases/latest).
3. In Prism, choose **Add Instance → Import** and select the zip. Players of an
   older version need this new instance too: the old one cannot be updated.
4. Launch the instance. Before each start it downloads and checks the approved
   mods, so it needs an internet connection. If Prism asks for Java, let it
   download Java 21.
5. Ask the server owner to add your Minecraft username to the whitelist. Then
   choose **Multiplayer** and join **Unimatrix Zero**, which is already in the list.
   (In an instance you made earlier, add `mc.unimatrixzero.world` yourself.)
6. On your first join, Minecraft Comes Alive asks who you are (name, gender
   and look) for its villager relationships. Choose freely; everyone starts at
   the same spawn.

Your options, keybindings, resource packs, shaders and worlds stay yours; the
pack does not replace them. To switch a mod off, untick it under **Optional
mods...** in the window that opens before each start; the launcher puts back
files you delete by hand. The first time, and after an update that adds mods, the
list opens by itself: choose **OK** to keep everything on. If you switch off a
mod the server needs, the launcher tells you. If a mod offers to update itself, choose **Don't
show again**: the pack chooses mod versions to match the server, and a
self-update leaves two copies that stop the game from starting. The package is
tested on Linux; Windows and macOS are not yet tested.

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
| launcher/ | Release channel selectors, launcher helper and Prism instance template |
| scripts/server/ | Server artifact staging and verification tooling |
| scripts/client/ | Player instance package builder |
| server/config/ | Server settings we change (not deployed automatically) |
| server/datapacks/ | World generation, skill tree and fix data packs for the server's world |
| scripts/skills/ | Generator for the skill trees |
| docs/ | Operations runbook and development guide |
| .github/workflows/ | GitHub Pages publication |

## Modpack Management

Unimatrix Zero uses Packwiz to manage mod versions,
download sources, checksums, and client/server assignments.

Third-party mod binaries are downloaded from their
original distribution sources rather than stored here.

## Development Principles

- Retire a world only by deliberate decision, and keep it intact.
- Test changes before deploying to production.
- Keep Minecraft, NeoForge, and mod versions compatible.
- Maintain reproducible releases.
- Preserve personal client settings.
- Keep server credentials and private player data
  outside version control.

## Project Status

The baseline server is operational at last verification.
Client synchronization and the API-backed release selector
are verified on Linux, and server releases can be staged
and boot-tested in isolation. Nightly server backups have
passed an isolated restore test. Version 2.0.0 adds the RPG
expansion (classes, spells, skill trees, new biomes, the End
overhaul, villages and building blocks) on a fresh world.
Version 2.1.0 adds more Macaw's building blocks and
performance mods, and 2.2.0 adds Xaero's minimap and
world map. Version 4.0.0 moves the pack to Minecraft 1.21.1
on NeoForge and is being tested.

## License

This repository's own files (scripts, launcher helper, documentation and pack
metadata) are under the [MIT License](LICENSE). Minecraft, the mods and other
third-party software keep their own licenses; mods are downloaded from their
original sources, not stored here.

## Project documentation

| Document | Purpose |
| --- | --- |
| [Mod list](docs/MODS.md) | Every mod in the pack and what it does |
| [Key bindings](docs/KEYBINDINGS.md) | The keys you start with and which ones we changed |
| [Known issues](docs/KNOWN_ISSUES.md) | Problems we know about and what to do |
| [Project](PROJECT.md) | Requirements, architecture, decisions, roadmap and testing policy |
| [Active tasks](TASKS.md) | Unfinished work and acceptance criteria |
| [Completed tasks](COMPLETED_TASKS.md) | Historical implementation evidence |
| [Operations](docs/OPERATIONS.md) | Server setup, networking, administration and recovery |
| [Development](docs/DEVELOPMENT.md) | Exact mod updates, client synchronization and server staging |
| [Release](docs/RELEASE.md) | Versions, release steps, rollback and the player package |
| [Security](SECURITY.md) | Access, secrets and vulnerability reporting |
| [Repository instructions](AGENTS.md) | Contributor scope and verification rules |
