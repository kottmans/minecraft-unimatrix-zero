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
