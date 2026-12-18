# Completed tasks

Historical implementation evidence, recorded retrospectively on 2026-12-14. These tasks predate formal adoption and no independent review or unperformed check is claimed. New tasks use the closure rules in PROJECT.md.

## T-001 — Capture baseline

Status: Complete (implementation-verified) | Completed: 2026-12-14 | Owner: Maintainer

Reproduced the existing 26.3 Fabric 0.20.1 pack without upgrading it. Captured 78 server JARs, 79 client JARs, 76 shared and 81 union; exact provider matches for all 81. Git baseline `c7a9c22324318252cf6e30952e9579c71b126b8a` contains pinned metadata. Fresh client verified all 79 expected SHA-512 hashes, no missing/unexpected/mismatched JARs, and joined production. Captured 54 server configurations with matching aggregate checksum; private Distant Horizons original kept separately and sanitized template recorded. No server deployment or full restore tested. Runtime upgrade prompt initially launched vanilla; restart loaded Fabric. See [operations](docs/OPERATIONS.md).

## T-002 — Establish repository and distribution infrastructure

Status: Complete (initial infrastructure; implementation-verified) | Completed: 2026-12-14 | Owner: Maintainer

Established `main`/`develop`, GitHub Pages publishing workflow `9bc7b8e`, successful Actions run `49212921682` and manifest fetch. Moved DNS to Cloudflare while keeping Squarespace registration; delegated game subdomain to Playit and joined with `mc.unimatrixzero.world` without explicit port. Custom pack domain served HTTP 200; HTTPS failed hostname verification and GitHub health returned `InvalidDNSError` / `Dnsruby::NXDomain` despite correct public DNS. Remaining HTTPS work T-006; consistent release selector T-005. Initial documentation merged PR #1 at `60ae15e`. No independent review asserted.

## T-003 — Verify client synchronization

Status: Complete (bounded implementation tests) | Completed: 2026-12-14 | Owner: Maintainer

Isolated branch `test/packwiz-sync` and development Prism instance. Evidence from maintainer-executed terminal checks, installer v0.5.14:

| Check | Observed result |
|---|---|
| Removal `857c94c` and `a36fd99` | Only stable instance retained Mod Menu JAR; development removed it |
| Reinstall `217fe5d` | Both instances regained Mod Menu after branch cache refreshed |
| Independent caching | Branch raw response initially omitted restored entry; later matched commit; max-age=300. On second removal pack.toml matched local while index.toml did not |
| Unmanaged files | Four marker files in root/resourcepacks/shaderpacks/saves retained SHA-256 after update |
| Options isolation `40a68c416b411f7ec53b45d69c7f5cf9b63ae4ad` | Direct installer downloaded Mod Menu, skipped two server-only mods; options.txt unchanged by cmp. Launch then added only `key_key.modmenu.open_menu:key.keyboard.unknown` |
| Upgrade `ed69fcad811668a0959de7f14d30ed3c40625e4f` | Mod Menu 21.0.3 only; 79 JARs; expected SHA-512 passed |
| Rollback `dd902ab` | Mod Menu 21.0.1 only; 79 JARs; original SHA-512 passed; git diff develop HEAD -- mods/ pack.toml index.toml empty |

The installer-only settings comparison establishes preservation for this tested change, not all future configs. Marker files are not actual worlds/resource packs/shaders. Upgrade and rollback verified at JAR level; no assertion of full world migration or independent approval. Production never changed during these tests. Test branch retained as evidence. See [development workflow](docs/DEVELOPMENT.md) for commands and duplicate metadata prevention. Stable release distribution remains open in T-005.

## T-004 — Adopt project convention

Status: Complete | Completed: 2026-12-14 | Owner: Maintainer

Adopted revision 2026-09-08.5 using the Lean and Operational/service
profiles. Verified the canonical source commit and applied the
documentation retrofit. Preserved the server runbook, established
project requirements, decisions, active tasks and completed records,
and verified unchanged Packwiz manifests during installation.

Independent review waived by the maintainer. Formal cold-start
testing deferred. See the DEC-005 amendment in PROJECT.md.
No production server changes performed.

## T-005 — Consistent release distribution

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: [DEC-003](PROJECT.md#dec-003--dns-and-distribution-consistency), workflow, launcher and pack artifacts. Design a stable selector that fetches one immutable revision per launch, preserves previous release availability, rejects invalid manifests, handles failure safely and supports rollback. Verify all indexed files are published or resolvable, mixed-cache cases, clean install/update/rollback and that stable selection changes only with approval after server readiness. No automatic production deployment. Design recorded in [DEC-006](PROJECT.md#dec-006--immutable-release-channels-via-github-api).

Implementation `460fde6`; release channels published to main and develop.
The stable selector points to `60ae15eeae72145bf32093654d78dd437d4f1868` and development to
`9b0c5b501dad89481e04a31f977a78ed921c9758`. Both have identical managed baseline content.
The index hash and all 81 indexed Git files were verified for both revisions.

Evidence: raw selector upgrade `a6b398e` and API rollback `62218ca` restored
expected Mod Menu versions with 79 client JARs, correct SHA-512 and no old
version left. Raw cache advertised 300 seconds; cache-busting and no-cache
requests returned stale data. API returned the rollback SHA while raw was
stale; observed cache lifetime 60 seconds and unauthenticated rate limit
60/hour/IP. Linux Prism launched with the valid experimental selector and
blocked launch with an unreachable hostname. Maintainer confirmed the
permanent development hook launches. Final checks queried both permanent
API selectors, ran both through the helper against the development instance,
and verified every installed client JAR against the selected metadata.

Limits: no stable instance cutover or production server change. Windows,
interrupted/partial Packwiz recovery, missing-selector launch behavior,
and clean player-package installation remain unverified. No claim that
API updates are instantaneous or that full world rollback was tested.
Custom-domain HTTPS remains T-006; server staging/recovery and coordinated
release activation remain T-007 through T-009. Independent review not
required under the DEC-005 amendment. See [development](docs/DEVELOPMENT.md#release-selector).

## T-007 — Stage server releases and validate artifacts

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: server staging tooling and isolated validation; no live deployment.
Design in [DEC-007](PROJECT.md#dec-007--server-staging-artifacts); usage in
[server staging](docs/DEVELOPMENT.md#server-staging); pins and rollback plan in
[operations](docs/OPERATIONS.md#95-server-artifact-pins-and-rollback-plan).

Implementation: `scripts/server/staging.py` (`stage`, `verify`, `boot-test`)
with 15 offline unit tests, all passing. The artifact for stable selector commit
`60ae15eeae72145bf32093654d78dd437d4f1868` holds 78 server JARs (76 both, 2
server-only), each verified against its pinned SHA-512. Iris, Sodium and Mod Menu
were excluded. Static checks found no missing required mod IDs (22 required, 146
provided including nested JARs), no duplicate Fabric IDs and no client-environment
JARs. Re-staging gave a byte-identical manifest, and `develop` `71e4efe` gave the
same file set. Guards refused output inside the repository, an existing output
directory and a boot test without EULA acceptance. `verify` reported a removed,
an added and an altered JAR, and matched a runbook-style `sha512sum` listing.

Tested pins: Minecraft 26.3, Fabric Loader 0.20.1, Fabric launcher 1.1.2, Fabric
API 0.167.0+26.3 and OpenJDK 25.0.5.1. Two `itzg/minecraft-server` images were
tested: production's digest
`sha256:024db339c6352f0949bc176fe918bf422bdfbf7e408b93014ca5432071574ff5`
(built 2026-12-13, read on Picard by the maintainer) and the newer `java25` build
`sha256:e02611ec1fb3d5e7b96fb3ff80f4ee741d5f145e7e6fd868d0edd4de2e322669`
(2026-12-14). Fabric loaded 137 mods, counting nested and built-in ones,
including every staged mod ID.

Boot tests used a fresh world, the 54 captured configurations (snapshot-checked)
and the sanitized Distant Horizons template. Online mode and an empty enforced
whitelist were on, no ports were published, and the heap was 3G. On the newer
image with production's unpinned launcher setting, the first boot and a restart
each passed ready, `mc-health`, `rcon-cli`, unchanged mods and a clean stop with
world save; the logs had no ERROR lines. With `FABRIC_LAUNCHER_VERSION=1.1.2`, both
images also passed a `--network=none` restart. Offline, the only ERROR was the
Distant Horizons update check.

Findings:

- Unpinned, the image asks `meta.fabricmc.net` for the Fabric launcher at every
  start; offline, it failed before Minecraft started. Production has
  `FABRIC_LAUNCHER_VERSION=` (empty). The image script treats that as `LATEST`,
  which was 1.1.2 on this date. A metadata outage may therefore block a production
  restart (inferred, not tested on production). Pinning is a separate production
  template decision.
- LuckPerms H2 storage keeps its database and downloaded libraries in
  `mods/luckperms/`. Staging created that directory at first boot, and the
  maintainer confirmed production uses `storage-method = "h2"` with
  `luckperms-h2-v2.mv.db` there. Deployments must replace top-level JARs only.
- Distant Horizons 3.3.4 checks Modrinth at boot and reports 3.4.1. It installs
  nothing on a dedicated server, and offline the check fails without blocking.
- The first run's save check failed because 26.3 logs `Saving worlds` rather than
  the older message. Exit codes were 0; the check was corrected and re-run.

Limits: rootless Podman on Spock, not Docker on Picard; 3G heap against production's
8G; fresh world only, with no copied production world (needs T-008); no player
join; Linux only. Production JARs have not yet been compared with the manifest.
Fabric version ranges are checked only by the loader at boot. No production change
and no selector change. Independent review not required under the DEC-005
amendment.

## T-008 — Verify backup and restore

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: production backup coverage and retention, and an isolated restore with
join and inventory checks; no production overwrite. Decision in
[DEC-009](PROJECT.md#dec-009--production-backups-and-graceful-stop); procedure in
[operations](docs/OPERATIONS.md#92-backups-picard) and the
[restore drill](docs/DEVELOPMENT.md#restore-drill).

Mechanism: production was already backed up nightly by Unraid's Appdata Backup
plugin (configuration and logs read on Picard by the maintainer). It stops the
container, archives the whole data directory including `mods/luckperms/` as a
zstd tar, verifies the archive against the data, starts the container again and
keeps seven days. Each run also saves the Unraid container templates, with a
flash-drive backup beside it. Archives are on an array disk separate from the
pool holding appdata; paths and schedule are recorded privately. The plugin does
not update containers. A repository backup script with hot and cold modes was
written and tested on Spock, then dropped before commit as redundant.

Finding: the plugin stopped the server without saving. The template set
`STOP_SERVER_ANNOUNCE_DELAY=30`, and Unraid's Docker manager passes Docker an
explicit 10-second stop timeout (`DOCKER_TIMEOUT` default), which overrides a
container's own `--stop-timeout`. On 2026-12-14 the image announced the shutdown
at 03:00:02 and the container was running again by 03:00:23; neither the console
nor the log file had `Stopping server` or `Saving worlds`. Archives therefore held
the world as of its last autosave. A manual stop with a 120-second timeout showed
the save itself takes under 2 seconds.

Restore drill: the 2026-12-14 03:00 archive (2.09 GB) was copied to Spock and
matched the SHA-256 computed on Picard. Its members were stored under
`mnt/user/appdata/minecraft/`. It held `level.dat`, 321 region files and the
LuckPerms H2 database, and its 78 top-level JARs matched the `60ae15e` manifest,
the first comparison of production with a release. On production's image digest
with the launcher pinned to 1.1.2, the first boot (ready in 26.2 s), a restart
(31.0 s) and a `--network=none` restart (26.6 s) each passed health, console,
unchanged-mods and clean-stop checks, and Fabric loaded every restored mod ID.
The maintainer joined the restored copy and found the world and inventory as
expected. The only ERROR was the Distant Horizons update check while offline. The
drill first counted 0 joins because 26.3 logs `System Chat: NAME joined the
game`; the pattern was corrected and counts the join. The drill now reads zstd
archives and nested data directories; 22 offline unit tests pass.

Fix: with T-014 the maintainer removed `STOP_SERVER_ANNOUNCE_DELAY` from the
template. Afterwards `docker stop -t 10`, the timeout the plugin uses, took 2.6 s
with exit 0 and `Saving worlds` logged.

Limits: the first nightly backup after the fix was not yet observed (due
2026-12-15 03:00). The drilled archive was taken after a kill, not a clean stop.
No off-host copy, by maintainer decision: losing Picard loses the backups. The
drill checked one player's inventory, not every chunk or player file.
`DOCKER_TIMEOUT` is unchanged. Independent review not required under the DEC-005
amendment.

## T-014 — Pin the Fabric launcher in production

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: the [DEC-008](PROJECT.md#dec-008--release-gating-and-fabric-launcher-pin)
launcher pin in the production template, after a verified backup (T-008's
restore-drilled 03:00 archive).

On 2026-12-14 the maintainer stopped production cleanly (`save-all flush`,
`docker stop -t 120`; `Saving worlds` logged, exit 0) and edited the Unraid
template: Repository `itzg/minecraft-server@sha256:024db339…`, the digest already
running, so Apply did not pull the newer `java25` build;
`FABRIC_LAUNCHER_VERSION=1.1.2`; and, for T-008, removal of
`STOP_SERVER_ANNOUNCE_DELAY`. After Apply the container ran the pinned digest
with the launcher variable set and the delay variable gone. The log reported
`Fabric launcher for minecraft 26.3 loader 0.20.1 is already available` and
reached `Done (2.193s)` with no ERROR lines in its last 400, and `mc-health`
reported 26.3. The maintainer joined through the normal connection path and
found the world as expected. After the 12:48 restart, LuckPerms 5.5.85 loaded
its H2 storage and enabled in 224 ms.
Rollback: each nightly backup set and the flash
backup hold the previous template.

Limits: the offline restart was tested in staging, not on production. Image
updates are now deliberate: change the digest after a staging boot test.
Independent review not required under the DEC-005 amendment.

## T-009 — Release reproducible baseline

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: a versioned release of the existing baseline, a player installation
package, and release and rollback procedures; no expansion mods. Procedure in
[RELEASE](docs/RELEASE.md).

Release: annotated tag `v1.0.0` on `60ae15e`, the commit the stable selector
already served, and the GitHub release
<https://github.com/kottmans/minecraft-unimatrix-zero/releases/tag/v1.0.0> with
`unimatrix-zero-1.0.0-prism.zip` (SHA-256
`d474ae0ed4d092c2875a8796a923cf9e84ccc963075b723e4214aa040788ea74`) and its
checksum file. The public latest-release download served the same bytes. Managed
files are identical in `c7a9c22`, `60ae15e` and `develop`, so neither the
selector nor any client or server file changed.

Server: no deployment was needed. Production's live `mods/` (`sha512sum` listing
read on Picard by the maintainer) matched the `60ae15e` staging manifest: 78 of
78 JARs, none missing or extra. Image digest and launcher pin are from T-014.

Package: built by `scripts/client/package_instance.py` from `3f54c38`. It holds a
Prism `instance.cfg` whose only override is the stable-selector pre-launch
command, `mmc-pack.json` (Minecraft 26.3, Fabric Loader 0.20.1) copied from the
tested instance, the Packwiz bootstrap v0.0.3 and installer v0.5.14 (MIT,
identical to the copies in use, pinned by SHA-256, licenses in
`THIRD-PARTY-NOTICES.txt`), and the release selector compiled with
`javac --release 21`. Two working-tree builds and the build from the commit gave
identical bytes. Unpacked into an empty directory, its pre-launch command
selected `60ae15e` and installed 79 client JARs matching their SHA-512 pins,
none missing or extra, in 7.7 seconds. The maintainer imported it into Prism,
launched, joined and deleted the test instance. 8 offline tests pass.

Client cutover: the stable Prism instance's pre-launch command was switched
from the fixed `c7a9c22` Packwiz URL to the stable selector, with
`release-selector.jar` added; its settings were backed up and only that line
changed. It launched with its 79 JARs unchanged and joined through
`mc.unimatrixzero.world`.

Limits: Linux only; Windows and macOS untested. The LAN join was reported by the
maintainer but is not in the stable instance's log. Prism's Java download was not
exercised, since Spock already had Java 25. Release steps 5 and 6 (server
deployment, selector move) were not exercised because v1.0.0 changed neither.
The bootstrap installs the newest Packwiz installer release at each launch
(v0.5.14, unchanged since 2024-04). Distant Horizons offers its own update to
3.4.1 in game; players are told to decline it. The repository has no license
file, so the release selector ships without one. Independent review not required
under the DEC-005 amendment.

## T-010 — Audit Create Fly removal

Status: Superseded (not executed) | Closed: 2026-12-14 | Owner: Maintainer

Scope was an audit of Create Fly dependencies and world content on a copied
world before removal. The maintainer chose a fresh world for the expansion
([DEC-010](PROJECT.md#dec-010--fresh-world-for-the-expansion)), so Create Fly is
removed in T-011 with no world to migrate. No audit was performed.

## T-015 — Replace Enderscape in the End

Status: Superseded (not executed) | Closed: 2026-12-14 | Owner: Maintainer

Scope was an audit of Enderscape content and a keep-or-regenerate decision for
the End before replacing Enderscape with BetterEnd, Nullscape and Moog's End
Structures. With the fresh world (DEC-010), the replacement moves into T-011 and
no audit is needed. No audit was performed.

## T-011 — Release the expanded pack on a fresh world

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: [DEC-010](PROJECT.md#dec-010--fresh-world-for-the-expansion): every
approved expansion candidate with a 26.3 Fabric build, released as v2.0.0 on a
new world, with Create Fly and Enderscape removed and the End overhaul added.

Release: tag `v2.0.0` on `da4d214` and GitHub release
<https://github.com/kottmans/minecraft-unimatrix-zero/releases/tag/v2.0.0> with
`unimatrix-zero-2.0.0-prism.zip`. The package bytes equal 1.0.0's
(`d474ae0e…`), since it follows the stable selector; only its name changed. The
stable selector on `main` serves `da4d214`. Unpacked into an empty directory,
the package selected `da4d214` and installed its 130 client files (129 JARs and
the Sparkles resource pack) matching their SHA-512 pins, none missing or extra,
plus the three shipped defaults.

Content: 56 projects added (the candidates, 18 required libraries and
TerraBlender, which Biomes O' Plenty needs but does not declare), Create Fly and
Enderscape removed with Enderscape's and Create's captured configuration, and
Distant Horizons 3.4.1, Iris 1.12.3 and Sodium 0.9.3. Versions, sides, licenses
and dependencies were resolved from Modrinth; Packwiz side labels were corrected
from it (Moog's structure mods and library server-only, Sparkles client-only),
and Fusion and Structure Pool API set to both sides after JAR checks. Chisels &
Bits has no 26.3 Fabric build. All 37 Animal Garden species with 26.3 builds
were already present. Staging accepts client-only resource and shader packs and
checked `config/` files, which never enter the server artifact; 25 offline tests
pass. `da4d214` stages 131 server JARs with no missing dependencies, and a static
client check (dependencies, version ranges, `breaks`) passes for its 129 client
JARs; on `932aac4` that check reproduces both client failures described below.

Deployment (the maintainer is the only player, so production served as the test
server): the v1.0.0 JARs were moved out of `mods/` and the 131 artifact JARs
copied in; the old world was renamed `world-v1.0.0` and kept. Production's live
`mods/` matches the `da4d214` manifest. The first new world was discarded because
it used the vanilla preset; with `LEVEL_TYPE=wover:normal` BetterEnd shapes the
End. `locate` found Terralith and Biomes O' Plenty Overworld biomes, Incendium
and Biomes O' Plenty Nether biomes and BetterEnd End biomes. The maintainer
joined with the development instance and played.

Problems found and fixed:

- JARs copied as root were unreadable by the server (`Mod discovery failed`);
  fixed by owner and mode, now in the runbook.
- First client launch: the RPG class mods require Structure Pool API on the
  client, and Distant Horizons 3.4.1 breaks Iris below 1.11.99.
- Distant Horizons 3.4.1 keeps its database in SQLite WAL mode, which Unraid's
  `/mnt/user` FUSE path corrupted within two minutes. The container now maps the
  `applications` pool directly and the database was rebuilt; the backup plugin's
  allowed paths include the new path.
- A `docker restart` with the default 10-second timeout cut a world save short;
  clean stops take about 7 seconds with this pack. Unraid's `DOCKER_TIMEOUT` is
  now 60 seconds.
- First-run prompts: client defaults installed only when missing turn off the
  Distant Horizons update check and Go Fish telemetry and complete the WorldWeaver
  welcome screen; verified on the development instance. On the server, Go Fish
  telemetry is off and MCA's start-location teleport is disabled so everyone
  starts at the shared spawn (maintainer decisions).

Rollback: v1.0.0 JARs in `/mnt/user/appdata/unimatrix-releases/60ae15eeae72/mods/`
(verified) and the intact `world-v1.0.0`.

Limits: no boot test on Spock (insufficient memory); the first nightly backup on
the new path, after the timeout change, was not yet observed. Whether Nullscape
still shapes the End under BetterEnd is unchecked. Play-testing was one short
session; balance, the two skill-tree packs and MCA alongside Village Quest are
untested. Windows and macOS clients are untested. The new mods' server
configuration is not yet captured in `server/config/`. The client check is a
scratch script, not part of the staging tool. Independent review not required
under the DEC-005 amendment.

## T-012 — Design profession skill trees

Status: Not pursued | Closed: 2026-12-14 | Owner: Maintainer

Scope was custom peaceful profession progression with Pufferfish's Skills,
including XP triggers, caps, balance and multiplayer tests. The maintainer chose
to use the skill trees shipped with v2.0.0 (Default Skill Trees and Skill Tree
(RPG Series)) instead. No design work was done; the task can be reopened.

## T-006 — Resolve pack hostname HTTPS

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: [OPERATIONS §4.4](docs/OPERATIONS.md#44-pack-https-troubleshooting):
valid, enforced HTTPS for `pack.unimatrixzero.world` without disturbing the
Playit delegation of `mc`, or retiring the hostname. No insecure bypass.

On retest, authoritative and public resolvers returned the `pack` CNAME to
`kottmans.github.io`, with no DS record and no CAA restriction. GitHub's Pages
health check, which earlier reported `dns_resolves: false`, `InvalidDNSError`
and a CAA NXDomain, now reported `dns_resolves: true`, `is_valid: true` and
`is_https_eligible: true`, confirming the earlier failure was stale DNS caching
after the nameserver move. Pages still had no certificate (`https_certificate:
null`) because none had been requested while DNS failed. With the maintainer's
approval the custom domain was removed and re-added through the Pages API; the
certificate went from `authorization_pending` to `approved` within about a
minute (Let's Encrypt, `CN=pack.unimatrixzero.world`, expires 2027-03-14,
renewed by GitHub). **Enforce HTTPS** was then enabled. After the edge rollout,
ten consecutive checks returned 200 over HTTPS for `pack.toml` and `index.toml`
and 301 from HTTP to HTTPS; both files matched `main`. The `mc` delegation was
not touched.

Limits: the hostname remains a legacy surface serving the `main` branch, not an
immutable release; clients keep using the API selector. Independent review not
required under the DEC-005 amendment.

## T-017 — Release v2.1.0: remaining Macaw's mods and performance mods

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: add the two Macaw's mods the pack lacks and five performance mods, as v2.1.0 on the existing world. Macaw's Holidays (Modrinth `rH20L2Lp`, by the Macaw's author) adds seasonal decorations. Macaw's Biomes O' Plenty (`Tanquv9C`, by Samlegamer, a different author) makes Macaw's blocks in Biomes O' Plenty woods and needs the new library AddonsLib (`cl5ec0Qm`). Lithium (`gvQqBUqZ`) optimizes server ticking; Modrinth lists it as optional on both sides, and it is installed server-only, since multiplayer clients gain little from it. FerriteCore (`uXXizFIs`) reduces memory use on both sides. ImmediatelyFast (`5ZwdcRci`), Entity Culling (`NNAgCjsB`) and Dynamic FPS (`LQ3K71Q1`) improve client rendering and are client-only. The optional Macaw's Square Roofs RP resource pack is not included unless the maintainer asks for it. Release following [RELEASE](docs/RELEASE.md): stage and boot-test, check client dependencies, and on a restored copy of production check the new blocks in game and compare `/tick query` results with and without Lithium; deploy in a maintenance window after a verified backup, then move the stable selector and confirm that a second player's existing stable client, not only the maintainer's, updates at launch and joins. This is the first rollout to another player. The maintainer waived the development-instance play-test (RELEASE step 3) for this release on 2026-12-14: the stable rollout is tested live, and pointing the stable selector back at `da4d214` is the client rollback.

Content: pinned on 2026-12-14 from Modrinth, each JAR checked against its SHA-512: Macaw's Holidays 1.1.3 (`s54o5rUj`), Macaw's Biomes O' Plenty 26.3-1.6 (`Mtq8Tyqu`), AddonsLib 26.3-1.0 (`iKArxYbI`, no dependencies of its own), all three both sides and All Rights Reserved, downloaded from Modrinth rather than redistributed; Lithium 0.26.6 (`W9og9eYF`, LGPL-3.0), server-only; FerriteCore 9.0.0 (`d5ddUdiB`, MIT), both sides; ImmediatelyFast 1.17.2 (`T5V2fmpY`, LGPL-3.0-or-later, published 2026-12-14), Entity Culling 1.12.3 (`GhNW7PQ9`) and Dynamic FPS 3.11.11 (`czyFT0J7`, MIT), client-only. Entity Culling's tr7zw Protective License permits use without commercial advantage or payment; the pack downloads it from Modrinth and does not redistribute it. `pack.toml` is 2.1.0 with a CHANGELOG entry; 142 entries (136 client, 136 server), no duplicate projects. A static check of the `fabric.mod.json` files of both sets found every requirement and version range met and no `breaks`. Lithium requires MixinExtras 0.5.5 or later, which it does not bundle; Fabric Loader 0.20.1 provides 0.5.5, as the v2.0.0 boot log shows.

Staging: release commit `9bcd146` staged 136 server JARs (130 both, 6 server-only), every hash matching and every required mod present. The boot test on production's image digest, with launcher 1.1.2 and a 3 GB heap, passed all 16 checks: first boot, restart and offline restart, all staged mods loaded (including Lithium, FerriteCore and the Macaw's mods) and clean stops with world saves; the first boot logged no errors. Production's 131 live JARs matched the `da4d214` manifest, so the deployment adds the five new server JARs. The artifact, with its manifest and `SHA512SUMS`, is in `unimatrix-releases/9bcd146b1844/` on Picard. The maintainer waived the verified-backup gate for this release on 2026-12-14, because the new world holds nothing to preserve. The restored-copy test was not done: no backup of the current world existed yet, and `boot-test --restore-archive` boots the backup's own JARs rather than the release. Lithium's effect is measured with `/tick query` on production before and after the deployment instead.

Deployment, 2026-12-14: before the stop, `/tick query` on v2.0.0 with no players reported 0.1 ms per tick (P95 and P99 0.2 ms), too idle to show Lithium's effect; a reading with players online is still to be taken. The maintainer stopped the server, copied the five new server JARs and fixed their ownership; the live `mods/` then matched the `9bcd146` manifest (136 JARs) with `mods/luckperms/` intact. The server started with 231 mods loaded, all five new ones included, LuckPerms 5.5.85 enabled and no errors logged; its 15 warnings all came from mods already in v2.0.0. The stable selector was moved to `9bcd146` (`a22e665`), and the GitHub API served it within seconds. The published Prism package, unpacked into an empty directory, selected `9bcd146` and installed exactly its 137 client files, every hash matching, without Lithium. The maintainer reported v2.1.0 running fine. The maintainer later reported that the second player's install works; it was a first install, not an update of an existing one.

Release: tag `v2.1.0` on `9bcd146` and GitHub release
<https://github.com/kottmans/minecraft-unimatrix-zero/releases/tag/v2.1.0> with
`unimatrix-zero-2.1.0-prism.zip`. `package_instance.py` built it from the release
commit byte-identical to the 2.0.0 package (`d474ae0e…`). It is not marked latest,
since v2.2.0 (T-019) followed the same day.

Limits: the development-instance play-test and the verified-backup gate were
waived by the maintainer, and the restored-copy test was not possible, as
recorded above. No second player's existing install has yet been seen updating
to a new release. Lithium's effect is not measured: the only reading was idle,
and T-016 takes one with players online. Independent review not required under
the DEC-005 amendment.

## T-019 — Release v2.2.0: Xaero's maps

Status: Complete (bounded implementation verification) | Completed: 2026-12-14 | Owner: Maintainer

Scope: add Xaero's Minimap (Modrinth `1bokaNcj`) and Xaero's World Map (`NcUtCpym`) on clients only. Modrinth lists both as required on clients and optional on servers; neither needs the server, so the server artifact and production stay unchanged and no server deployment is needed. The Fair-Play edition of the minimap, which removes cave mode and the radar, has no 26.3 build. Waypoint teleport runs `/tp`, which ordinary players cannot use (REQ-005). Release: client dependency check and an install test from the candidate, then move the stable selector.

Content: pinned on 2026-12-14 from Modrinth, each JAR checked against its SHA-512: Minimap 26.6.3 (`nlWMQvIZ`) and World Map 1.47.3 (`WcnIWnOg`), both released 2026-12-08, All Rights Reserved, downloaded from Modrinth rather than redistributed. Each requires only Fabric API; Open Parties and Claims is optional and not added. Both bundle `xaerolib`. `pack.toml` is 2.2.0 with a CHANGELOG entry; 144 entries (138 client, 136 server), no duplicate projects. A static check of the client set found every requirement met and no `breaks`; the server set is unchanged. Update test: the v2.1.0 test install from T-017, updated from the uncommitted pack served locally, downloaded only the two map JARs and then held exactly the 139 v2.2.0 client files, every hash matching.

Release: commit `a87bb05` staged the same 136 server JARs as `9bcd146`
(identical `SHA512SUMS`), and production's live `mods/` matched its manifest, so
the server was not touched. The stable selector was moved to `a87bb05`
(`3db5ba7`); the GitHub API served it within seconds, and the release selector
on the updated test install selected `a87bb05` with nothing left to download.
The maintainer updated and used the world map in game. Tag `v2.2.0` on
`a87bb05` and GitHub release
<https://github.com/kottmans/minecraft-unimatrix-zero/releases/tag/v2.2.0>,
marked latest, with `unimatrix-zero-2.2.0-prism.zip`, again byte-identical to
the 2.0.0 package; the README's latest-release link serves it with that hash.

Limits: the minimap's radar and cave mode are available to everyone, since the
Fair-Play edition had no 26.3 build. Map teleport relies on the server refusing
`/tp` to players without permission; not yet tried with a non-op account
(T-016). Independent review not required under the DEC-005 amendment.

## T-020 — Release v3.0.0: larger biomes and more End structures on a fresh world

Status: Closed 2026-12-15: deployed for testing, never tagged; the 26.3 line ends and its world settings were rebuilt for 4.0.0 ([T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)) | Priority: High | Risk: Medium | Depends on: T-019

Scope: [DEC-011](PROJECT.md#dec-011--larger-biomes-and-more-end-structures-on-a-fresh-world). Also Distant Horizons in the End, where BetterEnd's floating islands render as walls and flat sheets: DH's cave culling treats everything below Y 60 without sky light as underground, and the End has no sky light. The maintainer tries cave culling off and vertical quality High in game, with the End in DH's ignored dimensions as the fallback; the pack's default for new installs follows the result, since existing players keep their own DH settings. Check why Biomes O' Plenty's server `gameplay.toml` is an empty file. Test on Spock: the staging boot test now takes `--level-type` and `--datapack`, so a test world generates as production will; it needs about 5 GB of free memory, more than Spock has while the maintainer's game runs. Deploy in a maintenance window: stop, rename `world` to `world-v2.2.0`, create `world/datapacks/unimatrix-worldgen/`, apply the two configuration files, set `LEVEL_TYPE=unimatrix:spaced`, start and check. Players clear Distant Horizons' and Xaero's map data for the server, since the address stays the same and old-world LODs and maps would otherwise show.

Progress: the datapack was generated from the 26.3 server JAR and the Terralith, Nullscape and WorldWeaver JARs, changing only the intended values: temperature −10 → −11, vegetation −9 → −10, erosion −10 → −11 (Terralith's) and continentalness −9 → −10 (vanilla); End cities spacing 26 → 15 and separation 18 → 8; preset End sizes 256 → 512 for land, void and barrens. Pack format 121, matching 26.3's data pack version and Terralith's metadata. The two configuration files start from production's current files: TerraBlender `overworld_region_size` 3 → 4 and Moog's `per_mod` `{"mes": 3.0}`; `server/config-snapshot.sha256` reproduces the existing entries exactly and adds the two. BetterEnd's `end_city_fail_chance` of 1 cancels no End cities (its mixin cancels when `nextInt(chance) != 0`). Staging tool: `--level-type` and `--datapack` added, with a required check that each datapack is enabled after the first boot; 28 offline tests pass.

First test world (2×, commit `57203ec`): the boot test on Spock with `--level-type unimatrix:spaced` passed all 16 checks, created the world with that preset ("Creating new world with World Preset unimatrix:spaced"), enabled `file/unimatrix-worldgen`, loaded 231 mods and logged no errors. Biomes O' Plenty writes an empty `gameplay.toml` on a clean server too, so the empty file on production is normal. On production, at the maintainer's request, the v2 world was deleted, the datapack and both configuration files installed (checked against the repository) and `LEVEL_TYPE` set to `unimatrix:spaced`; the server created the world with that preset and logged 54 "unsafe terrain read" errors, all from vanilla's `minecraft:sculk_patch_deep_dark`, which no mod overrides. None appeared at v2's creation or in its play, nor in the 2× boot test, which used another seed; cause unknown, generation continued. The maintainer's and the development instance's Distant Horizons and Xaero data for the server were deleted on Spock. In game, DH's cave culling off and vertical quality High fixed the wall-like island shapes, but stars still drew over terrain; turning BetterEnd's custom sky off removes that, so DH ignoring the End is to be tried next. The maintainer found 2× biomes too big and chose 1.75× for both dimensions: the noises are back to their originals, and the five density functions that sample them have `xz_scale` 0.25 / 1.75; End sizes 448.

Before the 1.75× reset the maintainer asked for nine structure mods, if they support 26.3 and do not conflict. Only Moog's Voyager Structures (Modrinth `OQAgZMH1`) has 26.3 Fabric builds: 5.2.1 (`HR51fyq3`, 2026-12-09, MIT, SHA-512 checked), server-only like Moog's other mods, requiring Moog's Structure Lib 4.1.0 or later (4.1.1 installed) and Fabric API's resource loader. It declares no `breaks` or `conflicts`, overrides no `minecraft:` files, has no replace-vanilla presets, supports data pack formats 48 to 129 and adds 116 structure sets (spacing 12 to 112, median 35). The other eight have no 26.x build (see PROJECT expansion scope). `pack.toml` is 3.0.0 with a CHANGELOG entry; 145 entries (138 client, 137 server), no duplicate projects; the static check of both sets found no new problems.

## T-022 — Add the 2026-12-15 ambience and content mods to v3.0.0

Status: Closed 2026-12-15: deployed to production on 26.3 for testing, never tagged; its choices carry over to 4.0.0 where a build exists ([T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)) | Priority: High | Risk: Medium | Depends on: T-020

Scope: the maintainer's list, refined as they went: Wet Sand, Interactive Foliage, Particle Interactions, AFK Cinematics, Ripple, Cinematic Interactions, Swinging Hanging Signs, Weather Glass, Stormie's Spiders, 3D Maps, Mielon's The Sift, then ImmersiveVFX (instead of Better Smoke), Chimes, Rustling Leaves, Falling Leaves Plus and Living Wind. Hoarfrost: Snow & Blizzards has no Fabric or 26.x build (NeoForge 1.21.1 and Forge 1.20.1 only). Dynamic Surroundings was requested and then withdrawn for now. Names follow the EnderVerse ambience video the maintainer pointed to; its "Swinging Hanging Signs" is CurseForge `swinging-hanging-signs`, not Modrinth's "Swinging Signs" (`7hhG7HyT`), which was briefly added and removed.

Added, all 26.3 Fabric builds, each JAR's `fabric.mod.json` read and its download hash checked:

- Modrinth, both sides: Wet Sand 0.1.4-26.3-beta (`aCchvKq6`/`SmxglV96`, GPL-3.0, beta), Stormie's Spiders 3.3.3 (`3dsI6Hle`/`rXVDOFVt`, LGPL-2.1), 3D Maps 0.8.2 (`s4WQHerM`/`ArCyixUt`, MIT in the JAR), Mielon's The Sift 2.0.6 (`j0IfTxBq`/`LoYrOugL`, MIT, 81 MB), GeckoLib 5.5.7 (`8BmcQJ2H`/`kSxHvs99`, MIT; The Sift requires 5.5.6 or later, and its Modrinth page pins a NeoForge 1.21.1 build by mistake), Chimes 2.2.0 (`mjGOuygR`/`bwzF6R4M`), Rustling Leaves 2.9.3 (`Iawrz1d2`/`yRT2jpvn`, MIT; client required, server optional, the server handling leaf-pile raking).
- Modrinth, client only: Interactive Foliage 2.3.0 (`ba5MV2CF`/`P4TnZUXS`) with SWAY API 2.5.0 (`Gj6Yce3v`/`K6Gg5fWD`; its common mixin targets the client-only `LevelRenderer`), Particle Interactions 0.10.5 (`xFCYuAs8`/`wdwSEgcr`), AFK Cinematics 2.11.26 (`MjVuY1gY`/`go7q6Jf8`), Ripple 1.2.5 (`5hOgUfig`/`qYDERndO`), Falling Leaves Plus 26.3.2 (`PZyzzLjz`/`rFZOtCBq`).
- CurseForge only (DEC-012): Cinematic Interactions 0.18.30 (project 1743441, file 9345442; both sides: it adds items, uses network payloads and mixes into furnaces, brewing stands, crafting and enchanting) and Living Wind 1.5.1 (1743716, 10325233; both sides: items, an entity, payloads and a command), Weather Glass 0.6.2 (1757481, 9613436), ImmersiveVFX 2.4.0 (1766116, 10079643; alpha, checks Iris's `isShaderPackInUse`) and Swinging Hanging Signs 1.0.1 (1747756, 9421567), all three client only. A headless packwiz-installer run against a scratch pack downloaded all five through CurseForge's API, so their authors allow third-party downloads.

Conflict checks: no `breaks` or `conflicts` declared; no `replace: true` tags; none of the new server-side JARs touches the status, handshake or connection code. Wet Sand overrides `minecraft:overworld` noise settings with a vanilla-based copy, which Terralith also overrides; at the maintainer's choice the datapack now carries Terralith 2.6.5's file unchanged (DEC-011 amendment), and `datapack list` puts `file/unimatrix-worldgen` above every mod pack. Wet Sand also overrides `disk_sand` and the shovel block transformer, which no other mod overrides. The Sift replaces vanilla's three Ancient City centre pieces (its entrance) and adds tags; no other mod overrides those pieces. Living Wind ships optional compatibility mixins, enabled by a plugin, for Interactive Foliage, Falling Leaves Plus, Chimes, Weather Glass, Swinging Hanging Signs and Iris; Rustling Leaves has one for Living Wind. Visual overlaps are expected rather than conflicts: Rustling Leaves and Falling Leaves Plus both add falling leaves, and ImmersiveVFX changes fog and sky; untested on a client. Fabric API stays 0.167.0 (packwiz tried to raise it to 0.169.4 while adding Chimes; reverted; every new mod accepts 0.167.0).

Tooling: `staging.py` accepts `metadata:curseforge` entries with a numeric project and file ID and SHA-1, building `https://mediafilez.forgecdn.net/files/<id // 1000>/<id % 1000>/<name>`; URL entries still need `cdn.modrinth.com` and SHA-256 or SHA-512; CurseForge projects must be unique; the manifest records project and file IDs. 32 offline tests pass (4 new). Boot tests on Spock (production image by digest, `unimatrix:spaced`, the datapack): two runs loaded 241 mods with none missing, enabled `file/unimatrix-worldgen`, answered the console and stopped cleanly with the world saved, but `mc-health` failed once right after "Done" (both boots of the first run, the first boot of the second). A fresh-world probe pinged once a second from "Done": two EOFs, then every ping answered; an existing world answered at once. A startup gap of about 2 seconds, not a lasting fault; the boot test now retries `mc-health` every 5 seconds, up to 7 tries. Staging from an uncommitted tree (a temporary commit object, no ref moved): 146 server JARs (139 both, 7 server only), 18 client-only entries excluded, MATCH, no missing dependencies. 163 entries: 156 for players, 146 for the server, 5 from CurseForge.

## T-023 — Add the second 2026-12-15 batch of mods to v3.0.0

Status: Closed 2026-12-15: deployed to production on 26.3 for testing, never tagged; its choices carry over to 4.0.0 where a build exists ([T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)) | Priority: High | Risk: Medium | Depends on: T-022

Scope: the maintainer's second list: Particle Rain, Dungeons and Taverns, Grim Kingdoms: Lost Structures and Ruins, Better Nether Portals, Pulse Trims, Elytra Trims and Icy's Better Horses, then Subtle Effects, Slabbed, Moog's Soaring Structures (Moog's End Structures is already in the pack), World Alive and Do a Barrel Roll. All are on Modrinth with 26.3 Fabric builds; each JAR's `fabric.mod.json` read and SHA-512 checked. World Alive is also on CurseForge; Modrinth was used.

- Both sides: Dungeons and Taverns 6.2.0+mod (`tpehi7ww`/`SeFWyzVX`; client assets: textures, models and its own item models for maps and trial keys), Better Nether Portals 1.0.0 (`bi0HAGC0`/`9yDuKDIN`), Elytra Trims 4.9.6 (`XpzGz7KD`/`BapQo5Xp`, LGPL-3.0), Icy's Better Horses 2.1.8 (`XlUm5I57`/`AvgqdGip`), Subtle Effects 1.15.3 (`4q8UOK1d`/`igsrd43g`; server optional), Slabbed 0.8.0-alpha (`5nraCxl9`/`7Mm1igRr`, GPL-3.0; Modrinth says client unsupported, but its JAR has a client entrypoint and client mixins that render the offset blocks, so both), Do a Barrel Roll 3.8.5 (`6FtRfnLg`/`fmAJrjVS`, GPL-3.0; server optional; `breaks` only OptiFabric and old Controlify, neither in the pack); libraries Fabric Language Kotlin 1.14.4 (`Ha28R6CL`/`5gm6MHc3`), Fzzy Config 0.7.7+fix3 (`hYykXjDp`/`YkOumqzV`), Modonomicon 2.26.0 (`692GClaE`/`OB9lHp3A`) and CICADA 0.15.3 (`IwCkru1D`/`f5sDzSl6`).
- Server only, data without client assets: Grim Kingdoms 2.0.5+mod (`f4d4E9De`/`HNjWgGlN`, the main edition rather than the Vanilla Edition, which drops its unique items) and Moog's Soaring Structures 2.3.1 (`RJCLIx7k`/`VQMcnp1s`, needs Moog's Structure Lib 4.1.0 or later; 4.1.1 installed).
- Client only: Particle Rain 4.0.5 (`nrikgvxm`/`SccvbU3Z`), Pulse Trims 1.0.3 (`5YOjKSuq`/`hV9vDnL2`), World Alive 1.3.0 (`YFkuYUFq`/`gBkVJgEG`).
- Catalogued for later, not added (maintainer, 2026-12-15): Living Horizons 1.14.3, client only, CurseForge only (project 1770037, file 10020663, ARR). Checked: `environment: client`, depends only on Fabric Loader 0.20.1+, Minecraft 26.3 and Fabric API; mixins on biome colours, fog, the game renderer and block models, overlapping ImmersiveVFX; replaces no vanilla textures; a headless packwiz-installer run downloaded it, so third-party downloads are allowed. To add it: copy the metadata with `side = "client"` (DEC-012).

Conflict checks: no data file (other than additive tags) is shared with any server JAR of `7dcf354`, with the datapack, or among the new mods. Against vanilla's own data, Dungeons and Taverns replaces the 16 harness dye recipes and Icy's Better Horses the Frost Walker and Respiration enchantments; no other mod in the pack replaces those. Dungeons and Taverns' other `minecraft:` files are its own new structures (jungle and swamp villages and pieces named after mansions, fortresses and witch huts), not replacements; it runs one per-player command each tick. Only Dungeons and Taverns replaces the map and trial-key item models; 3D Maps draws maps through mixins. Slabbed ships compatibility mixins for Lithium's collision sweeper, Sodium, Fusion and Cinematic Interactions; Better Nether Portals mixes into `PortalForcer`, `NetherPortalBlock` and `BaseFireBlock`, classes loaded at server start, so a clash would show in the boot test. Weather is now drawn by several mods (Particle Rain, ImmersiveVFX, Subtle Effects, with Weather Glass on windows); untested on a client. packwiz changed no existing entry. 179 entries: 170 for players, 159 for the server; 5 from CurseForge. Staging from an uncommitted tree (temporary commit object): 159 server JARs (150 both, 9 server only), MATCH. Boot test on Spock (production image by digest, `unimatrix:spaced`, the datapack): all 17 checks passed, 276 mods loaded with none missing, no errors on the first boot or the restart (the offline restart logs only the expected Modrinth and Go Fish network errors); `mc-health` answered on its second try after the first boot and the restart. Deployed 2026-12-15 together with T-022 (release folder `ecb871ddd96f`, 22 JARs and the datapack): the live mods matched the manifest (159), all 22 new mod IDs loaded, no errors, the datapack enabled, the server answered on its public address; the stable selector then moved to `ecb871d`.

## T-024 — Follow-ups after the v3.0.0 deploy

Status: Closed 2026-12-15: deployed to production on 26.3 for testing, never tagged; its choices carry over to 4.0.0 where a build exists ([T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)) | Priority: Medium | Risk: Low | Depends on: T-023

Scope: small changes asked for while testing the deployed v3.0.0 set; none changes the server's mods.

- Cinematic Interactions asks on first start whether to use a client-only mode; its answer is `multiplayer.serverHintSeen` in `config/cinematic-client.json` (clicking Continue sets it `true` and leaves `clientOnlyMode` `false`, as the maintainer's instance showed). The pack ships that file, built from the mod's own first-start defaults with only that value changed, preserved like BetterEnd's (installed only when missing, so existing players' files are kept). `plan_release` accepts it; the server set stays 159.
- Grassier Grass 1.4.5 (Modrinth `3jCB9cn2`/`Ktvm8pvj`, All Rights Reserved): `environment: client`, depends only on Fabric Loader, Minecraft 26.3 and Fabric API; client mixins on the chunk cache, level and renderers with Iris and Sodium handling; replaces no vanilla files. Living Wind ships a compatibility mixin for it. It animates grass like Interactive Foliage, and adds geometry, so it costs frame rate.
- Not a pack change: the maintainer's low frame rate came from Distant Horizons' LOD distance of 256 chunks at full detail in their own instance (the pack's default file sets only `enableAutoUpdater`); 128 fixed it. Their laptop's game had been killed by the kernel's OOM killer at 6 GB resident while rendering on the integrated GPU; `DRI_PRIME=1` on their instance moved it to the NVIDIA T600 (Zink on NVK). Voxy (beta, client-side LODs only of explored terrain unless a server add-on is used, shaders need explicit support, needs Sodium 0.9.4) and Chunky (server pre-generation; best after the mod list settles, since generated land keeps the mod set it was made with) were discussed, not adopted.

## T-025 — Install only what players' games need

Status: Closed 2026-12-15: deployed to production on 26.3 for testing, never tagged; its choices carry over to 4.0.0 where a build exists ([T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)) | Priority: Medium | Risk: Low | Depends on: T-024

Scope: [DEC-013](PROJECT.md#dec-013--players-install-only-what-their-game-needs) and its procedure in [choosing a side](docs/DEVELOPMENT.md#choosing-a-side); move every `both` mod that players' games do not need to `server`.

Audit of the 150 `both` entries against the JARs installed in the maintainer's instance (author's client setting, assets beyond `lang/`, client entrypoints and mixins, and dependencies of client-side mods): 13 have no client role. Epic Structures Villages, Epic Dungeons, Biome Strongholds, Epic Structures Igloo, Epic Jungle Temples, Epic Witch Huts, Nullscape and Default Skill Trees are data only (no entrypoints or assets); Enchants Plus is data only (no entrypoints or mixins; 26.3 syncs enchantments from the server); Incendium and Terralith run world generation on the server, and their biome names reach players through Sparkles (113 Terralith, 8 Incendium and 3 Nullscape names); Lithostitched is needed only by Terralith and its author marks the client unsupported; Placeholder API is required by no mod (the mod list said Mod Menu; corrected). They are client optional or unsupported on Modrinth. About 53 MB less for players: 158 files instead of 171; the server keeps the same 159 JARs. Join test before publishing: a temporary copy of the maintainer's instance, synced from a local copy of the candidate, removed the 13 JARs (158 files, 290 mods loaded) and joined the live server, whose 159 JARs equal the candidate's; its log had no missing-content or registry errors (only World Alive's own invalid texture names). Kept on both: FerriteCore (lowers the game's own memory), libraries that client mods require (for example Structure Pool API for the RPG classes), and mods with textures or client features (Dungeons and Taverns, Elytra Trims, Living Wind, Slabbed, Distant Horizons, Cinematic Interactions).

## T-027 — Let players switch off players-only extras

Status: Closed 2026-12-15: pushed, never released on 26.3; the rule and the optional mods carry over to 4.0.0 ([T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)) | Priority: Medium | Risk: Low | Depends on: T-025

Scope: a player reported that mods they remove come back at every start. Confirmed with the real launcher in a throwaway copy: it changes no settings file (213 checked across an update and two starts), but downloads any removed or disabled mod again. [DEC-014](PROJECT.md#dec-014--players-choose-the-players-only-extras): nine `client` mods are optional, on by default: Interactive Foliage, Particle Rain, Ripple, Weather Glass, World Alive, Swinging Hanging Signs, Pulse Trims, Xaero's Minimap and Xaero's World Map.

Evidence, 2026-12-15, packwiz-installer 0.5.14 on Linux: no required mod depends on any of the nine (SWAY API only recommends Interactive Foliage; each Xaero mod bundles XaeroLib). On an existing install the checkbox window opened by itself; unticking all nine removed them, and they stayed off at the next start. Not tested: Windows, and starting the game with the nine off.

Remaining: start the game with the nine off.

## T-028 — Rework visual and performance mods

Status: Closed 2026-12-15: pushed, never released on 26.3; its choices carry over to 4.0.0 ([T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)) | Priority: High | Risk: Medium | Depends on: T-025

Scope: the maintainer's laptop (Intel i7-12800H, NVIDIA T600) ran the pack at 7 to 15 fps with Complementary Reimagined. Added for players: ModernFix-mVUS, More Culling, BadOptimizations, Better Block Entities, Ixeris, Async Logger, Sodium Extra 0.9.6 and Reese's Sodium Options 2.2.6 (the last for Sodium 0.9.3) and spark. Removed: AFK Cinematics, Dynamic FPS, Grassier Grass, ImmersiveVFX, Falling Leaves Plus, Particle Interactions and, from players and server, Slabbed.

Evidence (Java Flight Recorder, share of the game's main thread): ImmersiveVFX 17%, Grassier Grass 15%, Slabbed 9% and more than half of chunk rebuild requests. Falling Leaves Plus was already suppressed by Living Wind and Rustling Leaves; Particle Interactions repeated Subtle Effects. Particle Core was tried and dropped: its asynchronous particle ticking failed with the other particle mods. The laptop also lowers its CPU power limit to 19 W under combined load. Frame rate with this exact set is not measured yet.

Blocks placed on slabs with Slabbed disappear where the world is kept. A game without Slabbed cannot join a server with it, so the server changes before the stable selector moves.

## T-029 — Skill trees of our own

Status: Closed 2026-12-15: pushed, never released on 26.3; the trees were converted for 4.0.0 ([T-030](TASKS.md#t-030--move-to-minecraft-1211-on-neoforge)) | Priority: Medium | Risk: Medium | Depends on: T-025

Scope: replace Default Skill Trees with 12 generated trees ([SKILL_TREES](docs/SKILL_TREES.md)): 2,647 skills, 1,610 points, about 910 hours by estimate. Upgrades are small and frequent, noticeable but not game-breaking; trees have forks, crossroads and one special ability per capstone. Critical hits, rolls and evasion are included; spell power is left to the class trees.

Evidence: offline tests pass (reachability, exclusions, pacing, stat limits, no free points, every capstone tag has a function). On a local test server the data pack loaded without errors, and capstone functions and predicates ran on test mobs and blocks.

Not tested: any of it with a real player, including earning points, pacing, how the trees look, and the sneaking, gliding and hoe capstones. Tune from play.

## T-013 — Alacrity compatibility

Status: Closed 2026-12-16, not pursued: the normal Minecraft look is the standard ([DEC-016](PROJECT.md#dec-016--the-normal-minecraft-look-is-the-standard)) | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.

Note, 2026-12-14: a player uses Solas Shader 3.9 (Modrinth `EpQFjzrQ`, Iris, All Rights Reserved; lists Distant Horizons as compatible) with Alacrity 39 (`PUUpX2qq`, All Rights Reserved). Both are listed as optional extras in the [mod list](docs/MODS.md#optional-extras). Possible pack default, not approved: ship both files and enable them only for new installs (like the Distant Horizons default), since existing players keep their own options. Test Solas with Distant Horizons and with BetterEnd's custom End sky (T-020), and its cost on weaker PCs.

## T-032 — The Otherside and minable spawners

Status: Closed 2026-12-16: released as 4.1.0 (`1f6114d`), deployed on a new world | Priority: Medium | Risk: Medium | Depends on: T-030

Scope (maintainer, 2026-12-16): add Silkier Touch for spawners only, Deeper and Darker, Deeper and Darker: Spellbooks, Resonant Synthesis, and Dungeons And Villages: Deeper and Darker.

Evidence, on Spock: with all server mods, The Sift and the Otherside share an Ancient City's frame in either order: the first portal stays, the other item does nothing. Water closes the Otherside's portal. In a smaller test both portals survived a restart and a pig reached the Otherside. The four summon spells work. The three dungeons, the village and the temple generate with loot. Iron's Spells' two ring slots stay. Two repairs in `unimatrix-fixes`: the Curse of Binding list, and recipes for the missing Create mod. The update ran on a copy of the live world, kept and new, and its undo was tested with a mod missing. Offline tests pass.

Not tested before release: the game itself with these mods, and a player going through The Sift's portal ([known issues](docs/KNOWN_ISSUES.md#not-checked-yet) 28 and 29). No independent review.

## T-033 — Dynamic Trees

Status: Closed 2026-12-16: released as 4.2.0 (`89859bb`), deployed on a new world | Priority: Medium | Risk: High | Depends on: T-030

Scope (maintainer, 2026-12-16): add Dynamic Trees. Needed with it: Dynamic Trees Plus and the add-ons for Terralith, Biomes O' Plenty, BetterEnd and Vanilla Backport; Terralith and Lithostitched now also in players' games.

Evidence, on Spock: a server with all mods starts, and nearly all trees in about 20 places are dynamic. Breaking a dynamic mangrove's roots threw the reported exception, so mangrove swamps and the Skylands use normal trees; new land there was checked. The game itself started with the players' mods and entered a test world. Offline tests pass.

Not tested before release, at the maintainer's request to go on: felling dead trees in the game, Woodcutting points with a real player, frame rate, and the update on a copy of the live world ([known issue](docs/KNOWN_ISSUES.md#not-checked-yet) 33). No independent review.

## T-034 — Dynamic Felling

Status: Closed 2026-12-16: released as 4.3.0 (`c2645c7`), deployed on the same world | Priority: Medium | Risk: Medium | Depends on: T-033

Scope (maintainer, 2026-12-16): wood was too easy to get. Server settings of Dynamic Trees: `maxTreeHardness` 60 and `axeDamageMode` `VOLUME`. Then add Dynamic Felling 1.3.0 with `beeAngerChance` 0.05. Changes to the Woodcutting skills were offered and declined, because the skill trees are to be reworked as a whole.

Evidence, on Spock: the staging boot test passed with all 193 server mods, and the bee setting was kept. The game itself, with the players' mods plus the server's, felled two full-block trees with an iron axe in 6 swings as the counter showed: 7.5 and 4.75 seconds, 11 and 9 durability, 12 Woodcutting points each. Offline tests pass. The update script was tried on a stand-in folder, including a failed start.

Not tested before release: [known issue](docs/KNOWN_ISSUES.md#not-checked-yet) 35. No independent review.

## T-035 — Safe server updates and backups

Status: Closed 2026-12-17 | Priority: High | Risk: Medium | Depends on: —

Scope (maintainer, 2026-12-17), from the independent review of 4.2.0 ([report](reviews/2026-12-16-4.2.0.md), findings C1, H1, H2, H3 and M4): one update script for all releases that stops at any failure and never deletes the world; the old world-deleting scripts on Picard renamed; the LuckPerms path in the restore drill; `trees/` in staging artifacts and boot tests; documents that still described the Fabric server. A player joining before the selector moves was suggested by the review and declined by the maintainer for now.

The fault: the update scripts of 4.1.0 to 4.3.0, written by hand for each release, went on after a damaged file or a failed stop, and the first two could delete the world after a failed backup. No world was lost; the 4.3.0 update stopped the server cleanly and its saved copy is complete.

Evidence, 2026-12-17 on Spock: 51 offline tests pass; those of `deploy.sh` make each step fail, and twelve faults put into the script on purpose were caught, except one that a later check catches as well. On a real 4.2.0 test server on production's image, `deploy.sh` updated to 4.3.0 in 54 seconds, refused a second run, and after a release with a broken mod put 4.3.0 and its world back in 67 seconds, also in a container with a terminal attached like production's. The boot test of 4.2.0 passed with `trees/` in place. The restore drill passed on an archive of that test server.

Not tested: `deploy.sh` on Picard itself, with Docker instead of Podman, and with a world of production's size; a join on the restored copy; the first nightly run with the corrected list. No independent review of these changes.

Found on 2026-12-17: the nightly backups of 15, 16 and 17 December are 111 bytes and hold only an empty `downloads/` folder; the last good one is of 14 December, from the 26.3 world. The backup plugin's source list names the server folder itself, which the plugin then skips ([OPERATIONS §9.2](docs/OPERATIONS.md#92-backups-picard)). The check that would have shown it was open in T-016. The maintainer corrected the list and ran a backup at 08:23: 2.85 GB, with the current world (294 region files), the retired world, all 193 mods, `trees/` and the permission database. It passed the restore drill on production's image: start, restart and restart without network, with the mods, `trees/` and data packs of `c2645c7`, no world errors in the log and unchanged player files. The archive copy and the restored data were deleted.

## T-037 — Jewelry and more food

Status: Closed 2026-12-17: released as 4.4.0 (`278c4f7`), deployed on the same world | Priority: Medium | Risk: Medium | Depends on: —

Scope (maintainer, 2026-12-17): add Jewelry (RPG Series), Rustic Delight, Farmer's Cutting for Biomes O' Plenty and BetterEnd, Brewin' And Chewin', Farmer's Knives, Ocean's, Crate, Barbeque's, Fruits, Storage and Display Delight, Gazebos (RPG Series), Dungeon Difficulty, Farmer's Spell 'n Spell Book and Improved Mobs with TenshiLib, Traveler's Titles with YUNG's API (players only) and Traveler's Backpack. Difficulty: Improved Mobs for the whole world (each player's own level, averaged when together) plus Dungeon Difficulty for places; the maintainer chose this over Apotheosis's World Tiers for now (2026-12-17). Dungeon Difficulty covers 195 modded Overworld structures and 49 in the Nether and the End; the Nether and the End are one level easier than its defaults, and each extra player online adds half its default (10% health, 5% damage) (maintainer, 2026-12-17). Mythic Upgrades was looked at as a swap for Jewelry; the maintainer kept Jewelry, which is made for the RPG Series, and keeps Mythic Upgrades as a possible swap later (T-031) (2026-12-17). Nothing else changes. Corpse, Just Enough Items, Jade and AppleSkin were built in as well, and taken out the same day because the maintainer does not want them.

Sides: the two Farmer's Cutting add-ons hold only recipes and Gazebos only village buildings, so `server`; Traveler's Titles and YUNG's API `client`; the other 15 `both`. Players need them to join except Improved Mobs and TenshiLib, which are optional for them. The launcher texts of the libraries they use were extended.

Evidence, 2026-12-17 on Spock, for the first 12 mods, without Gazebos: 66 offline tests pass. `stage` verified 205 server JARs (174 both, 31 server only), exactly the 12 new ones compared with 4.3.0. The boot test (production's image digest, 4 GB heap, `unimatrix:spaced`, all data packs) passed on a new world, and so did a world made by 4.3.0 and then started with the new mods. New errors: recipes of Farmer's Knives for mods we do not have, and two of More Delight for meals it lacks ([known](docs/KNOWN_ISSUES.md#harmless-log-messages)). The game reached its title screen three times on a hidden screen without errors from the new mods (without Distant Horizons). Jewelry's gem ore, Jeweler's Kit, rings and necklaces worked in the real game, in an earlier build that also had the four removed mods.

Fruit trees: Dynamic Trees removed 13 of Fruits Delight's 17 fruits from new land (none in 705 chunks; lemons did grow), because they use Minecraft's tree type. `feature_canceller_exclusions.json` in `unimatrix-fixes` lists them in Dynamic Trees' own tag for exceptions; with it, 9 of the 13 kinds were found in 2,144 chunks. Jewelry's shops were seen in villages.

Release evidence, 2026-12-17 on Spock, for `278c4f7`: 75 offline tests pass. `stage` verified 211 server JARs (179 both, 32 server only) and built the package that updates 4.3.0 to 4.4.0 with `deploy.sh`. The boot test on a new world passed with production's image digest. On a copy of production's backup from 08:23 that day, run in a Podman container, `deploy.sh` went through all five steps; the only new log errors were the known harmless ones, now also Improved Mobs skipping Traveler's Backpack's placed backpack. An earlier run, whose Docker stand-in passed on Podman's start time in a form that `podman logs --since` rejects, did not see the start, put 4.3.0 back as designed, and that started too. The game reached its title screen with all 202 player mods on a hidden screen, at 5.5 GB resident, and kept the Traveler's Titles setting. The copy of the production world was deleted afterwards.

Deployment: `deploy.sh` ran on Picard at 21:27 and reported the server up with 4.4.0 at 21:28:18, on the same world ([OPERATIONS §9.10](docs/OPERATIONS.md#910-moving-production-to-440)). Players were moved in `5a3f48e`; tag `v4.4.0` and a GitHub release with the full and light player packages followed. No join was checked before the selector moved.

Not tested: a join over the network, several players online (Improved Mobs' average level, Dungeon Difficulty's boost per extra player), and memory, frame rate and the new keys in play ([known issues](docs/KNOWN_ISSUES.md#not-checked-yet) 38 and 39). No independent review.

Balance: rings and necklaces add 4 to 15% damage or spell power each, on top of the skill trees (T-031).
