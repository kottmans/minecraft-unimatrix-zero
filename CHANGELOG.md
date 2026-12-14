# Changelog

Releases follow the [release procedure](docs/RELEASE.md#versions).

## [1.0.0] - 2026-12-14

The existing server baseline, released as it runs. Release commit `60ae15e`.

### Baseline
- Minecraft 26.3, Fabric Loader 0.20.1, Fabric API 0.167.0+26.3, Java 25
- 81 managed entries, each pinned by SHA-512: 76 shared, 3 client-only (Iris,
  Sodium, Mod Menu) and 2 server-only (LuckPerms, Vanilla Permissions)
- Captured server configuration snapshot

### Distribution
- Prism Launcher instance package for players; mods install and update before
  each launch through the stable release selector

### Server
- Production runs exactly this release's 78 server JARs (checked 2026-12-14)
- Container image digest and Fabric launcher 1.1.2 pinned
- Nightly backups verified by an isolated restore drill

## Planned

- Character and profession progression
- RPG combat and magic
- Equipment leveling
- Village quests and family mechanics
- Terralith and Biomes O' Plenty compatibility testing
- End overhaul: BetterEnd, Nullscape and Moog's End Structures replacing
  Enderscape, after migration testing
- Expanded farming, cooking, and fishing
- Additional building and decoration content
- Alacrity resource pack integration
- Removal of Create Fly following migration testing
