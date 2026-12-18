# Unimatrix Zero — Project

Maintainer: repository owner. Scope: modpack, persistent multiplayer service and supporting tooling.

## Current status

Version 4.0.0, released on 2026-12-16, runs on Minecraft 1.21.1 with NeoForge ([DEC-015](#dec-015--minecraft-1211-on-neoforge), [T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)). Production runs version 4.4.0 since 2026-12-17 ([T-037](COMPLETED_TASKS.md#t-037--jewelry-and-more-food)). Open work is in [TASKS](TASKS.md) and [known issues](docs/KNOWN_ISSUES.md). The paragraph below records the earlier 26.3 line.

As of 2026-12-14, the existing Minecraft 26.3 Fabric baseline is operational at last test. Exact baseline inventory and client synchronization are implementation-verified; see [completed work](COMPLETED_TASKS.md). Stable and development clients are separate. Version 2.0.0, the RPG expansion on a fresh world, is released and deployed ([T-011](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world)). Versions 2.1.0 (building and performance mods, [T-017](COMPLETED_TASKS.md#t-017--release-v210-remaining-macaws-mods-and-performance-mods)) and 2.2.0 (Xaero's maps, [T-019](COMPLETED_TASKS.md#t-019--release-v220-xaeros-maps)) followed on the same world; production runs their server mods and stable clients follow 2.2.0. Current phase: follow-ups and play-testing ([T-016](TASKS.md#t-016--follow-up-the-v200-release)). Baseline server artifacts are staged from an exact commit and boot-tested in isolation on Spock ([T-007](COMPLETED_TASKS.md#t-007--stage-server-releases-and-validate-artifacts)); production's JARs, restored from a nightly backup, match them. Nightly production backups are verified by an isolated restore drill and now stop the server cleanly ([T-008](COMPLETED_TASKS.md#t-008--verify-backup-and-restore)); production pins its image digest and Fabric launcher ([T-014](COMPLETED_TASKS.md#t-014--pin-the-fabric-launcher-in-production)). Version 1.0.0 is released: tag `v1.0.0` on `60ae15e`, with a Prism instance package for players, and the stable client follows the stable selector ([T-009](COMPLETED_TASKS.md#t-009--release-reproducible-baseline)). Permanent API selectors are published and verified; the development Prism hook works. See [T-005](COMPLETED_TASKS.md#t-005--consistent-release-distribution) for bounded verification evidence. The legacy custom distribution hostname serves valid, enforced HTTPS since 2026-12-14 ([T-006](COMPLETED_TASKS.md#t-006--resolve-pack-hostname-https)); it does not gate releases ([DEC-008](#dec-008--release-gating-and-fabric-launcher-pin)). No expansion mods have been deployed as part of this work.

## Requirements

- REQ-001: Provide a persistent, whitelisted Java Edition survival experience for friends; preserve existing worlds, dimensions, inventories, player progress and permissions.
- REQ-002: Routine client updates should happen at launch, preserving unmanaged personal files, settings, resource packs, shaders and saves. Runtime upgrades require separate verification.
- REQ-003: Keep exact compatible client/server versions and side assignments; stage and validate before production. Prevent clients receiving an incompatible release before the server is ready.
- REQ-004: Build a cohesive fantasy RPG survival experience with combat/magic, equipment progression, exploration, village quests, marriage/family, farming, cooking and building. No mandatory classes or level-based equipment locks. Reward peaceful professions as well as combat. Prefer geographic difficulty scaling rather than server-age scaling; balance settings remain subject to testing.
- REQ-005: Retain ordinary survival travel and existing permission boundaries. No default command teleportation, including future home/warp/spawn/back/request commands. Keep online authentication and whitelist.
- REQ-006: The normal Minecraft look is the standard ([DEC-016](#dec-016--the-normal-minecraft-look-is-the-standard)). Do not redistribute assets without permission.
- NFR-001: Reproducible pinned releases, integrity checks, safe backups and verified recovery; no routine boot-time remote mod downloads. Measure performance before limiting Distant Horizons or other features.
- NFR-002: Public-ready metadata and documentation without credentials, player identities or private world data. No direct CI administration of the production server.

Initial infrastructure milestone: a reproducible baseline release with working client install/update, controlled deployment and recovery. Expansion follows that milestone. Out of scope: world reset, forced Minecraft downgrade, wholesale unrelated mod updates, unapproved mod substitutions, public server administration, and automatic deployment directly from a Git push.

## Architecture

- Git stores Packwiz manifests and exact provider metadata, selected sanitized server configuration, documentation and development tooling. Third-party JARs and live data are not tracked. `develop` integrates proposed work; `main` publishes approved stable content through GitHub Pages. A branch push is not proof of server deployment.
- Prism invokes Packwiz before game launch. Release Selector v2 discovers one approved SHA via the public GitHub Contents REST API, then invokes Packwiz against the immutable raw commit URL. Players of 4.0.0 and later use the stable selector `launcher/stable-1.21.1.txt` on `main`; the one for 26.3 is frozen and the development selector is retired (DEC-015). The helper is verified on Linux. GitHub Pages is a separate legacy distribution surface, not required for API discovery or immutable downloads.
- Production is an Unraid Docker-hosted NeoForge service with persistent `/data`. Playit provides public game access via `mc.unimatrixzero.world`; Squarespace is registrar, Cloudflare authoritative DNS, Playit delegated subdomain DNS. Exact operational settings and diagnostic commands live in [OPERATIONS](docs/OPERATIONS.md). Access and secret policy live in [SECURITY](SECURITY.md).
- Server releases are staged on Spock, never on Picard. `scripts/server/staging.py` resolves the server-side JARs of one commit, verifies them against pinned hashes, adds its `trees/` and data packs, and boot-tests them in a disposable rootless Podman container using the production image family. `scripts/server/deploy.sh` goes into the package and installs it on Picard, started by the maintainer. Artifacts and test data stay outside Git. See [DEC-007](#dec-007--server-staging-artifacts).
- Production world and per-player data, permission database, secrets and private config are operator-owned, outside Git. Unraid's Appdata Backup plugin backs them up nightly on Picard; restores are drilled on Spock (DEC-009). Client personal files are client-owned. Packwiz metadata defines only the approved managed files. Never assume a repository copy is deployed.

## Decisions

Dated records below are rationale; current requirements/architecture above remain authoritative. New decisions preserve previous records and identify superseded choices.

### DEC-001 — Pinned baseline and controlled deployment

Accepted, 2026-12-13 to 14. Reproduce the existing mod inventory instead of upgrading everything. Use Packwiz/Git/Prism; stage releases outside production, keep boot independent of remote mod downloads, and preserve the world. Remote provider failure previously blocked startup with `MODS_FILE`; it was removed. A fresh world or automatic latest updates would lose reproducibility or risk progress. Evidence: [T-001](COMPLETED_TASKS.md#t-001--capture-baseline).

### DEC-002 — Separate integration and production

Accepted, 2026-12-14. Serial `develop` integration and `main` publication, with isolated test branches for risky experiments. No per-task branch ceremony by default. Stable clients must only receive a release compatible with deployed production. GitHub Actions may publish files but not administer the live server.

### DEC-003 — DNS and distribution consistency

Accepted, 2026-12-14. Keep Squarespace registration and Cloudflare DNS; delegate the game hostname to Playit. Keep pack hostname DNS-only until valid HTTPS. Raw branch caching produced mismatched manifest freshness; use full commit URLs for reproducible tests. A stable selector for immutable release files is proposed; design and verification belong to T-005, not a completed feature.

### DEC-004 — Gameplay boundaries

Accepted, 2026-12-13 to 14. Preserve Enchanting Infuser and Enchants Plus; remove Create Fly only after dependency/content audit and backup/copy test. Exclude Copycats+ CreateFly Port. Village Quest remains primary village/quest system with MCA Reborn marriage/family subject to actual compatibility. Incendium remains primary Nether overhaul. No forced substitutions or downgrade for RPG Enchanting. See expansion scope below. Amended 2026-12-14: BetterEnd with Nullscape and Moog's End Structures is to replace Enderscape as the End overhaul, only after a content audit and copied-world test (T-015). Superseded in part by DEC-010: on a fresh world, Create Fly and Enderscape are removed without audits. Amended 2026-12-14: custom profession skill trees are not pursued for now; the shipped Default Skill Trees and Skill Tree (RPG Series) are used, and how far they reward peaceful professions (REQ-004) has not been assessed.

### DEC-005 — Documentation convention adoption

Approved direction, 2026-12-14; adoption verification tracked in T-004.

- Source: https://github.com/kottmans/project-standards (private canonical source).
- Revision: `2026-09-08.5`; source commit: `fbc46867bcb80a047e02fd3b5d8dea7bfec86131`.
- Convention: https://github.com/kottmans/project-standards/blob/fbc46867bcb80a047e02fd3b5d8dea7bfec86131/CONVENTION.md
- Profiles: Lean + Operational/service; no Web companion. Delivery: installed modpack and self-hosted service. Serial, integration `develop`, production `main`.
- Root Lean coordination documents; operational runbook and development guidance under `docs/`. Release and formal review files created only when their procedures/records exist. No duplicated standards copy or private source dependency in routine work.
- No relaxation of independent review or safety gates approved. Historical implementation checks predate adoption; record them as such, without inventing approval. The maintainer must verify exact source revision and fresh-session routing before closing T-004.

#### DEC-005 amendment — Simplified verification

Accepted, 2026-12-14. Independent reviews are optional for
Unimatrix Zero. Routine work requires implementation checks
and maintainer acceptance, not formal review cycles.
The separate cold-start acceptance test is deferred.

Production safety, backup and recovery, compatibility,
integrity verification and documentation requirements remain
in effect. Never claim verification that was not performed.

### DEC-006 — Immutable release channels via GitHub API

Accepted design, 2026-12-14. Use `launcher/stable-commit.txt` on `main` and
`launcher/development-commit.txt` on `develop`; each contains one full commit
SHA. A Java helper retrieves the selector with the GitHub Contents API's raw
media type and passes the immutable commit URL to Packwiz. This implements the
selector proposed in DEC-003; it does not replace its DNS decisions.

Raw selector responses advertised 300-second caching. Timestamp queries and
`Cache-Control: no-cache` both returned a stale SHA immediately after a push
(`62218ca`). The API returned the new SHA while raw remained stale; its observed
cache lifetime was 60 seconds and unauthenticated limit 60 requests/hour/IP.
This improves observed freshness, not a guarantee of immediate propagation.
Never fall back silently to a stale selector; discovery failure blocks launch.
Retain prior release commits, verify all indexed files, and change the stable
selector only after server readiness and maintainer approval. Account for cache
lag during maintenance. No CI server administration or production cutover in
this test. See [development procedures](docs/DEVELOPMENT.md#release-selector).

### DEC-007 — Server staging artifacts

Accepted, 2026-12-14. Stage server releases on Spock, not Picard, with
`scripts/server/staging.py`: Python standard library, Git and rootless Podman,
no new dependencies. An artifact is built from one exact commit and holds only
the server-side JARs (`both` and `server`), a manifest and `SHA512SUMS`. Staging
fails closed on hash mismatches, unindexed or unsupported metadata, download
hosts other than `cdn.modrinth.com` and unsafe filenames. Captured server
configuration is applied only to disposable staging data; production and
private configuration are never part of an artifact, and configuration changes
need their own migration step. Boot tests run the production image family by
digest, with no published ports or mod-download settings. Production is compared
read-only through a `sha512sum` listing. Deployment execution belongs to T-009;
no tool or CI job writes to production. See
[server staging](docs/DEVELOPMENT.md#server-staging). Amended 2026-12-15 by
DEC-012: packwiz's CurseForge entries are also accepted, fetched from
`mediafilez.forgecdn.net` by their pinned file ID and checked against their
SHA-1; URL entries still must come from `cdn.modrinth.com` with SHA-256 or
SHA-512. Amended 2026-12-17 (T-035): an artifact also holds the commit's `trees/`
and data packs. A package for production (`--previous`) adds the changed files of
`server/config/` and `deploy.sh`, which replaces the update scripts written by hand
for each release. The maintainer starts it on Picard; it never deletes a world.

### DEC-008 — Release gating and Fabric launcher pin

Accepted, 2026-12-14.

- Custom-domain HTTPS (T-006) no longer gates the baseline release (T-009) or
  stable client cutover. Clients use the API selector and immutable commit URLs
  (DEC-006); GitHub Pages and `pack.unimatrixzero.world` are a legacy surface.
  T-006 stays open to fix or retire that hostname, with no insecure bypass. This
  supersedes HTTPS as a release gate in DEC-003 and the earlier T-006 scope.
- Pin `FABRIC_LAUNCHER_VERSION=1.1.2` in the production container template so
  restarts do not depend on `meta.fabricmc.net` (T-007 finding). Production
  resolves `LATEST` to 1.1.2 today. Staging passed with the pin on production's
  image digest, including a restart without network. Apply it in an announced
  maintenance window after a verified backup (T-014). Change the pin only
  deliberately, after a staging test.

### DEC-009 — Production backups and graceful stop

Accepted, 2026-12-14.

- Production backups use Unraid's existing Appdata Backup plugin. It stops the
  container nightly, archives the whole data directory, verifies the archive
  and keeps a week of archives on a different disk from appdata. The repository
  ships no backup script; one written during T-008 was dropped before commit.
- A backup counts as verified only after it passes the restore drill on Spock
  (`staging.py boot-test --restore-archive`).
- Remove `STOP_SERVER_ANNOUNCE_DELAY` from the production template. Its
  30-second delay is longer than the 10-second timeout Unraid's Docker manager
  passes to Docker, so the plugin and the web interface killed the server
  before it saved. Without it, staging stops in about 2 seconds. Apply it with
  T-014 and confirm from the plugin and server logs.
- No off-host copy on Spock; backups stay on Picard. Losing the host (hardware
  failure, fire, theft, ransomware) would also lose the backups.

### DEC-010 — Fresh world for the expansion

Accepted, 2026-12-14.

- The expanded pack (T-011) starts a new production world. The current world is
  retired, not deleted: its folder is renamed (`world-v1.0.0`) so the server
  generates a new `world`; the old folder stays in the data directory and in
  backups, and can be restored or exported later. Player data is per world, so builds and
  inventories do not carry over; whitelist, ops and LuckPerms permissions do.
- Create Fly and Enderscape are removed, and BetterEnd (with BCLib), Nullscape
  and Moog's End Structures added, in the same release. With no world to
  migrate, the content audits (T-010, T-015) are not needed. This supersedes the
  audit conditions in DEC-004.
- All approved candidates with 26.3 Fabric builds are added together rather than
  in batches, then staged and play-tested on Spock before production. The
  release is v2.0.0, since it changes the world (RELEASE.md).
- New worlds are created with `level-type=wover:normal` (template variable
  `LEVEL_TYPE`), WorldWeaver's preset, so BetterEnd's End and its Nether and End
  biome layout apply; a world keeps the preset it was created with.
- Amended 2026-12-17: the maintainer had `world-v1.0.0` deleted, since the pack is
  still being tested; only the current world is kept.

### DEC-011 — Larger biomes and more End structures on a fresh world

Accepted, 2026-12-14 (maintainer).

- Biomes felt crammed and the End sparse. World-generation settings change only
  newly generated chunks, so v3.0.0 starts a new world. Amended the same day:
  the maintainer had the v2 world deleted, not retired, since it held only test
  play; `world-v1.0.0` (DEC-010) is kept. Whitelist, ops and LuckPerms
  permissions carry over; builds and inventories do not.
- Overworld biomes 1.75 times as wide: a server datapack stretches the five
  density functions that sample the climate noises (vanilla `continents`,
  `temperature` and `vegetation`; Terralith's `base_erosion` and
  `cliff_cringe/modified_continents`), dividing their `xz_scale` by 1.75.
  The first test world used 2× (each noise one octave lower, the mechanism
  Large Biomes uses at two) and felt too big; octaves allow only doublings.
  TerraBlender's `overworld_region_size` goes from 3 to 4, the closest whole
  step. Large Biomes (four times as wide) was rejected as too large.
- The End: a world preset `unimatrix:spaced`, WorldWeaver's `wover:normal` with
  land, void and barrens biome sizes 448 instead of 256 (1.75×; 512 in the
  first test). The Nether is unchanged.
- End structures: Moog's End Structures three times as frequent (its library's
  `per_mod` multiplier), and End cities at spacing 15 and separation 8 instead of
  Nullscape's 26 and 18 (vanilla 20 and 11), about three times as many as now
  (confirmed by the maintainer).
- The datapack lives in `server/datapacks/`, outside the player pack, and goes
  into the new world's `datapacks/` folder before its first start. Settings are
  recorded in the [mod list](docs/MODS.md#settings-we-change).
- A world reset is a major release (RELEASE.md): v3.0.0.
- Amended 2026-12-15 (T-022): Wet Sand replaces the whole Overworld noise
  settings file (`minecraft:overworld`) with a vanilla-based copy, as Terralith
  does with its own; whichever loads last wins, and Wet Sand's would drop
  Terralith's terrain shaping. The datapack carries Terralith 2.6.5's file
  unchanged, so Terralith's terrain wins whatever the mod order. Wet Sand's
  pre-soaked beaches in new chunks are given up (maintainer's choice); its
  other features do not depend on the file. The copy must be refreshed when
  Terralith is updated.

### DEC-012 — CurseForge-only mods

Accepted, 2026-12-15 (maintainer).

- Mods published only on CurseForge may be added when they have a build for
  the pack's Minecraft and Fabric versions; Modrinth stays the first choice
  when a mod is on both. They use packwiz's `metadata:curseforge` entries:
  project and file IDs and the SHA-1 CurseForge publishes, with no URL.
- Players' launcher (packwiz-installer) resolves each file through
  CurseForge's API and checks the SHA-1. It can do so only when the author
  allows third-party downloads; check that with a headless install before
  adding a mod, since otherwise every player would have to download it by hand.
- Server staging (DEC-007) builds the CDN address from the pinned file ID and
  file name, on `mediafilez.forgecdn.net` only (`edge.forgecdn.net` redirects
  there), and accepts only SHA-1 for these entries. SHA-1 is weaker than the
  SHA-512 used for Modrinth files; the staged artifact still records each
  file's SHA-512, which production is compared against.
- First used for Weather Glass, Cinematic Interactions, ImmersiveVFX,
  Swinging Hanging Signs and Living Wind (T-022).

### DEC-013 — Players install only what their game needs

Accepted, 2026-12-15 (maintainer).

- A mod goes on players' games (`both` or `client`) only when their game needs
  it or works noticeably better with it: it adds blocks, items, entities or
  other registry content the server syncs; it draws something (textures,
  models, sounds, shaders, particles, screens); it has client code that
  players benefit from; or a mod players need requires it. Mods that run better
  with both sides installed stay on both.
- Everything else is `server`: world generation, structures, data-only mods
  (enchantments, skill trees, loot) and server libraries, whatever their
  Modrinth page allows. Text a server-only mod needs on players' screens must
  come from a client resource (such as Sparkles for Stardust Labs biome names).
- Check before choosing: the author's client setting, the JAR's assets,
  entrypoints, client mixins and `environment`, and which client mods depend on
  it. When a mod moves off players' games, test a join from a game without it
  before publishing. Procedure: [choosing a side](docs/DEVELOPMENT.md#choosing-a-side).
- First applied in T-025: 13 mods moved to server only.

### DEC-014 — Players choose the players-only extras

Accepted, 2026-12-16 (maintainer). It replaces the version of 2026-12-15, in
which only eight visual and map mods were optional.

- Players can switch off every mod on their own game, libraries included. All
  are on by default, and the launcher remembers the choice.
- Each mod's description says whether the server needs it and which mods depend
  on it. When a needed mod is off, the launcher says so before the game starts;
  the game still starts.
- Procedure: [choosing a side](docs/DEVELOPMENT.md#choosing-a-side).

### DEC-015 — Minecraft 1.21.1 on NeoForge

Accepted, 2026-12-15 (maintainer).

- Version 4.0.0 moves the pack from Minecraft 26.3 on Fabric to 1.21.1 on
  NeoForge, on a new world. Reasons: a player prefers it, better performance is
  expected (to be measured), and many more mods support it. This supersedes
  "no forced Minecraft downgrade" in the initial scope and in DEC-004.
- The 26.3 set carries over wherever a 1.21.1 NeoForge build exists. Vanilla
  Backport restores most newer Minecraft content. MCA: Quests replaces Village
  Quest. Mods without a build are dropped, not run through a compatibility layer.
- Nothing from 26.3 is migrated: no world, player data or old instances. The
  26.3 selector `launcher/stable-commit.txt` is frozen so old instances never
  receive NeoForge mods; players of 4.0.0 use `launcher/stable-1.21.1.txt` from a
  newly imported instance. This amends DEC-006; the development selector is
  retired with its instance.
- LuckPerms keeps its data in `config/luckperms/` on NeoForge, not
  `mods/luckperms/`. Vanilla Permissions has no NeoForge build, so Minecraft's own
  commands follow operator levels only; ordinary players still cannot teleport.
- DEC-008's Fabric launcher pin no longer applies. Production pins
  `NEOFORGE_VERSION` and the image digest.

### DEC-016 — The normal Minecraft look is the standard

Accepted, 2026-12-16 (maintainer). It replaces Alacrity as the preferred style.

- The pack is made and tested for Minecraft's own look, which most mods follow;
  shaders are each player's choice.
- Alacrity is a personal extra. It covers Minecraft's own blocks and only Terrain
  Slabs among about 40 of our mods with blocks of their own. Problems that only
  appear with it are not ours to solve, unless the fix costs the pack nothing.

## Expansion scope

Superseded for 4.0.0 by DEC-015 and the [mod list](docs/MODS.md); the table below records the 26.3 scope.

Approved for installation in T-011 where a 26.3 Fabric build exists (DEC-010); each still needs compatibility testing. Versions and required/incompatible dependencies must be resolved against actual 26.3 Fabric metadata before staging.

| Area | Approved candidates / intent |
|---|---|
| Progression and combat | Pufferfish's Skills and Attributes with 12 trees of our own (T-029, replacing Default Skill Trees); RPG Series Skill Tree; Spell Engine; Spell Power Attributes; Wizards; Archers; Paladins & Priests; Rogues & Warriors; Armory, Arsenal and Relics (RPG Series); Better Combat; Combat Roll; DragonLoot; The Leveling; RpgDifficulty; Nameplate |
| Exploration and survival | Terralith (approved after baseline audit), Biomes O' Plenty, My Nether's Delight Refabricated, Moog's Nether Structures, Go Fish Rehooked, remaining compatible Animal Garden species, Lootr, Sparkles (resource pack); Moog's Voyager Structures (T-020) |
| End | BetterEnd (requires BCLib), Nullscape and Moog's End Structures, replacing Enderscape (T-011) |
| Villages | Village Quest and MCA Reborn; retain Epic Villages and Chef's Delight |
| Building | Rechiseled, Beautify: Refabricated, Macaw's Paths and Pavings, Doors and Trapdoors, Chisels & Bits for Fabric, Countered's Terrain Slabs; Macaw's Holidays and Macaw's Biomes O' Plenty (T-017) |
| Maps | T-019: Xaero's Minimap and Xaero's World Map (client only); waypoint teleport stays behind `/tp` permissions (REQ-005) |
| Performance | T-017: Lithium (server only; measure tick times before and after), FerriteCore (both sides), ImmediatelyFast and Entity Culling (client only). T-028: ModernFix-mVUS, More Culling, BadOptimizations, Better Block Entities, Ixeris, Async Logger, Sodium Extra, Reese's Sodium Options and spark (client only); Dynamic FPS removed |
| Ambience and additions | T-022: Wet Sand, Mielon's The Sift, Stormie's Spiders, 3D Maps, Chimes, Living Wind, Rustling Leaves and Cinematic Interactions (both sides); Interactive Foliage, Falling Leaves Plus, Weather Glass, ImmersiveVFX, Particle Interactions, Ripple, Swinging Hanging Signs and AFK Cinematics (client only), with GeckoLib and SWAY API as their libraries. T-023: Dungeons and Taverns, Better Nether Portals, Elytra Trims, Icy's Better Horses, Subtle Effects, Slabbed and Do a Barrel Roll (both sides); Grim Kingdoms: Lost Structures & Ruins and Moog's Soaring Structures (server only); Particle Rain, Pulse Trims and World Alive (client only); with Fabric Language Kotlin, Fzzy Config, Modonomicon and CICADA. T-024: Grassier Grass (client only). T-028 removed AFK Cinematics, Grassier Grass, ImmersiveVFX, Slabbed, Falling Leaves Plus and Particle Interactions |
| Deferred/blocked | RPG Enchanting: compatibility and overlap not verified; retain existing enchanting. Create Fly is removed with the fresh world (DEC-010); Copycats+ excluded. Chisels & Bits for Fabric had no 26.3 Fabric build on Modrinth on 2026-12-14. Requested 2026-12-14 but without any 26.x build (newest 1.21.1 to 1.21.11): When Dungeons Arise and its Seven Seas add-on, Sky Whale Ship, Sunken Spires, and Luki's Grand Capitals, Strongholds, Ancient Cities and Crazy Chambers; Luki's Strongholds would also overlap Biome Strongholds. Requested 2026-12-15: Hoarfrost: Snow & Blizzards has builds only for NeoForge 1.21.1 and Forge 1.20.1; Dynamic Surroundings (5.3.0 has a 26.3 Fabric build) was withdrawn by the maintainer for now; Better Smoke was set aside in favour of ImmersiveVFX. Catalogued for later at the maintainer's request: Living Horizons (client only, CurseForge project 1770037, file 10020663 = 1.14.3 for 26.3; checked in T-023). Other previously discussed optional candidates are not approved by default. |

Compatibility gates: test fresh and copied worlds with Terralith/Biomes O' Plenty/Wilder Wild/Incendium; check dimension and chunk seams, structures/loot, recipes, animal spawning, duplicate skill trees, equipment XP and enchanting/repair interactions, spells and multiplayer sync, enemy difficulty/accessibility and village conversion/quests/marriage/children/persistence. MCA configuration proposals are not verified settings; check actual version before changing. Test Alacrity rendering and Distant Horizons, permissions, inventory persistence and tick performance. If custom profession trees are reopened (T-012), they may include mining, woodcutting, farming, cooking, fishing, smithing, enchanting, alchemy, husbandry, exploration, construction and trading; actual triggers/bonuses need design and tests. Create a separate game design document only when detail justifies it.

## Implementation plan

1. Baseline capture, Git, hosting and client sync — implementation-verified.
2. Documentation retrofit and consistent release selector — T-004/T-005 complete; pack hostname HTTPS resolved (T-006).
3. Controlled server staging, backup and restore, and baseline deployment/release — T-007, T-008, T-014 and T-009 complete.
4. Expansion on a fresh world, including Create Fly and Enderscape removal — T-011 complete (v2.0.0); v2.1.0 and v2.2.0 added building, performance and map mods (T-017, T-019); follow-ups in T-016. Each batch must satisfy relevant compatibility gates.
5. Balance after testing. Alacrity compatibility is not pursued (DEC-016). Custom skill trees, closed as not pursued in T-012, were reopened by the maintainer on 2026-12-15 and replace Default Skill Trees (T-029); Skill Tree (RPG Series) stays.

## Testing and review policy

Formal independent reviews are optional.
Verify each task against its acceptance criteria, record actual
results and limitations, and update the relevant documentation.
The maintainer authorizes production changes and releases.

When an independent review is performed, preserve its actual
findings and provenance. Create review records only when needed.

Checks: `git diff --check`; verify links and task IDs/placement; inspect staged files for secrets; run `packwiz refresh` and inspect exact index/manifest changes when managed files change (documentation-only changes must leave pack unchanged). Validate SHA hashes, duplicate project IDs, side, exact game/loader dependencies and licensing. Use isolated Prism smoke/update checks, server staging (`stage`, `boot-test`) and copied server/world compatibility tests as relevant. Production releases require verified backup/restore, staged health and join, permissions, data persistence, coordinated release activation and rollback plan; no destructive live verification. See [DEVELOPMENT](docs/DEVELOPMENT.md) and [OPERATIONS](docs/OPERATIONS.md).
