# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-006 — Resolve pack hostname HTTPS

Status: Blocked (external DNS validation at last check) | Priority: Medium | Risk: Medium

Scope: [OPERATIONS](docs/OPERATIONS.md#44-pack-https-troubleshooting). Retest GitHub health and certificate, resolve NXDOMAIN diagnostic without disrupting game delegation; require successful TLS verification and enforce HTTPS, or retire the hostname. Does not gate T-009 or stable cutover ([DEC-008](PROJECT.md#dec-008--release-gating-and-fabric-launcher-pin)). No insecure bypass.

## T-011 — Release the expanded pack on a fresh world

Status: In progress (approved 2026-12-14) | Priority: High | Risk: High | Depends on: T-009

Scope: [DEC-010](PROJECT.md#dec-010--fresh-world-for-the-expansion), [expansion scope](PROJECT.md#expansion-scope). One release, v2.0.0, on a new world: add every approved candidate with a 26.3 Fabric build and its dependencies, update Distant Horizons to 3.4.1, remove Create Fly and Enderscape (with Enderscape's captured configuration), and add BetterEnd (BCLib), Nullscape and Moog's End Structures. Resolve exact versions, sides, licenses and dependencies; check duplicate skill trees, which mod shapes End terrain, and overlapping features. Stage and boot-test on a fresh world, then play-test with the development instance on Spock. Deploy after a backup, renaming the old world folder so the server generates a new one; then move the stable selector and tag v2.0.0 ([RELEASE](docs/RELEASE.md)). Configuration tuning beyond what is needed to start is separate. Keep unapproved candidates excluded.

Progress (2026-12-14): `932aac4` adds 56 projects (the expansion candidates, TerraBlender, which Biomes O' Plenty needs but does not declare, and libraries), removes Create Fly and Enderscape and updates Distant Horizons to 3.4.1; Chisels & Bits has no 26.3 build. Static staging checks pass for its 131 server JARs. With the maintainer as the only player, production is the test server: the development selector points at `932aac4`, production runs its 131 JARs (clean v1.0.0 JARs for rollback in `/mnt/user/appdata/unimatrix-releases/60ae15eeae72/mods/`), the old world is kept as `world-v1.0.0`, and `LEVEL_TYPE=wover:normal`. The first start loaded 226 mods with no ERROR lines; `locate` found Terralith and Biomes O' Plenty Overworld biomes, Incendium and Biomes O' Plenty Nether biomes and BetterEnd End biomes. The first client launch failed: the RPG class mods need Structure Pool API on the client (Modrinth lists it server-only), and Distant Horizons 3.4.1 breaks Iris below 1.11.99. Fixed by putting Structure Pool API on both sides and updating Iris to 1.12.3 with Sodium 0.9.3; a static client check (dependencies, ranges, breaks), which reproduces both failures on `932aac4`, passes. Production configuration changes (maintainer decisions, 2026-12-14): Go Fish telemetry off; MCA `allowDestinyTeleportation` false, so every player starts at the shared spawn. Client defaults shipped as `preserve` files (installed only when missing): Distant Horizons update check off, Go Fish telemetry off, WorldWeaver welcome screen completed with its update check off. Distant Horizons 3.4.1 keeps its database in SQLite WAL mode, which Unraid's FUSE path corrupted within two minutes of play; the container now maps the `applications` pool directly and the database was rebuilt. A `docker restart` with the default 10 s timeout cut a world save short; clean stops take about 7 s with this pack. Unraid's `DOCKER_TIMEOUT` was raised from 10 to 60 seconds for nightly backups. Pending: play-testing and fixes, the first nightly backup on the new path, whether Nullscape still shapes the End, a permanent client-side check in the staging tooling, stable selector, v2.0.0 tag and changelog.

## T-012 — Design profession skill trees

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: peaceful profession progression using Pufferfish; validate XP triggers, caps, overlaps, multiplayer persistence and balance. Document design and test evidence; no mandatory classes.

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.
