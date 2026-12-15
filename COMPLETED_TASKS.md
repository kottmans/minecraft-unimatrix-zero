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
