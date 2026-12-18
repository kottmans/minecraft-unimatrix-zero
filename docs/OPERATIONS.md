# Unimatrix Zero — Operations Runbook

**Last documented:** 2026-12-17 (sections 1 to 3, 5.2 and 9); the rest 2026-12-14\
**Scope:** Existing production Minecraft server, networking, modpack distribution, administration, troubleshooting and recovery.\
**Status:** Production baseline operational when last tested and released as `v1.0.0`; the release procedure is in [RELEASE](RELEASE.md).

> This document records the last known configuration, not a live inventory. Recheck actual settings before maintenance. Commands marked **Picard** run in the Unraid terminal; commands marked **Spock** run on the Fedora development machine. Minecraft commands are entered in the server console or authorized in-game chat as indicated. Examples are not instructions to change production immediately.

## Contents

- [1. Architecture](#1-architecture)
- [2. Production server configuration](#2-production-server-configuration)
- [3. Storage and persistent data](#3-storage-and-persistent-data)
- [4. Networking and DNS](#4-networking-and-dns)
- [5. Administration and permissions](#5-administration-and-permissions)
- [6. Modpack and release management](#6-modpack-and-release-management)
- [7. Client setup](#7-client-setup)
- [8. Routine operations and troubleshooting](#8-routine-operations-and-troubleshooting)
- [9. Backups, deployment and disaster recovery](#9-backups-deployment-and-disaster-recovery)
- [10. Outstanding work and known issues](#10-outstanding-work-and-known-issues)
- [11. Maintenance of this runbook](#11-maintenance-of-this-runbook)
- [12. References](#12-references)

## 1. Architecture

Unimatrix Zero is a persistent, whitelisted Java Edition survival server on NeoForge. The live world must be preserved when introducing new mods, changing configuration or upgrading the runtime.

```mermaid
flowchart LR
    P[Remote Minecraft players] --> D[mc.unimatrixzero.world]
    D --> T[Playit.gg tunnel]
    T --> S[Picard: Unraid / Docker]
    L[Local Minecraft players] --> S
    S --> W[Persistent /data and world]
    R[GitHub repository] --> A[GitHub Actions]
    A --> H[GitHub Pages: legacy pack surface]
    R --> B[Release selectors and immutable pack commits]
    B --> C[Prism + release selector + Packwiz clients]
    B --> G[Spock: staged server artifact and isolated boot test]
    G -->|deploy.sh, started by the maintainer| S
```

The Minecraft connection and the HTTP(S) modpack distribution are separate services. An outage of GitHub Pages should not require restarting Minecraft. Likewise, a Playit connection failure does not necessarily indicate a modpack hosting problem.

| Component | Role |
| --- | --- |
| Picard | Unraid host running the production Docker container |
| Spock | Fedora development workstation; Git, GitHub CLI, Packwiz and Prism testing |
| Kirk | Fedora gameplay workstation; Prism Launcher |
| Playit.gg | External Minecraft TCP connectivity |
| Squarespace Domains | Domain registrar |
| Cloudflare | Authoritative DNS for the parent domain |
| GitHub | Version control and modpack metadata |
| GitHub Actions / Pages | Legacy publication of stable pack files; not used by the release selector |
| Prism Launcher / Packwiz | Client installation and synchronization |

## 2. Production server configuration

### 2.1 Last recorded settings

| Setting | Value |
| --- | --- |
| Host OS | Unraid 7.2.8 (flash backup name, 2026-12-14) |
| CPU / system RAM | Intel Core i7-13700K / approximately 64 GB |
| Container name | `itzg-minecraft-server` |
| Image | `itzg/minecraft-server@sha256:34d9cc2d392774859412d7a73ce6c6e9849d01f1c5b6e11cdd05a1a55f57e6d8` (a `java21` build, pinned 2026-12-16) |
| Minecraft | `1.21.1` |
| Loader | NeoForge `21.1.268` |
| Java | 21 |
| Java heap | `8G` |
| Host data path | `/mnt/applications/appdata/minecraft/` (pool path, since 2026-12-14; same files as `/mnt/user/appdata/minecraft/`) |
| Container data path | `/data` |
| Networking | Docker bridge |
| Minecraft TCP port | `25565` |
| RCON port | `25575` inside container; host exposure not verified |
| Game mode / difficulty | Survival / Normal |
| Maximum players | 20 |
| View / simulation distance | 10 / 10 |
| Empty server pause | 60 seconds (last recorded) |
| Authentication | Online mode and whitelist enabled |
| Timezone | `America/Chicago` |
| Server mods | 211 JARs (4.4.0, `278c4f7`), with `trees/` and three data packs |

The `java21` image tag is mutable, so the template pins the digest: **Apply** does not change the image. Update it deliberately after a staging boot test with the new digest. The full Unraid template, restart policy, numeric user/group IDs, host RCON mapping and physical storage pool placement have not been verified in this document.

### 2.2 Docker template

In Unraid, open **Docker → itzg-minecraft-server → Edit**. Repository: `itzg/minecraft-server@` with the digest from section 2.1. These are the recorded runtime pins, not a complete replacement template:

```dotenv
TYPE=NEOFORGE
VERSION=1.21.1
NEOFORGE_VERSION=21.1.268
LEVEL_TYPE=unimatrix:spaced
MEMORY=8G
TZ=America/Chicago
```

Bind mount `/mnt/applications/appdata/minecraft/` (the `applications` pool directly) to `/data` with write access; Curseforge Manual Downloads uses `/mnt/applications/appdata/minecraft/downloads/`. Do not use `/mnt/user/...`: Unraid's FUSE layer (`fuse.shfs`) corrupted Distant Horizons' SQLite database in WAL mode within minutes on 2026-12-14. The `appdata` share is pool-only (`shareUseCache="only"`), so the direct path always holds the files. Keep the existing identity, permissions and port mappings; confirm `EULA` acceptance as applicable when recreating the container.

Recorded Extra Parameters:

```text
--health-cmd='mc-health' --health-interval=5s --health-retries=20 --health-timeout=5s --health-start-period=1m -it
```

`-it` enables interactive console attachment; `OpenStdin=true` and `TTY=true` were previously confirmed.

**Important startup decision:** `MODS_FILE` was removed because provider HTTP 500 errors caused startup failures even when all necessary mods were already on disk. `REMOVE_OLD_MODS` was not configured. A leftover `mods.txt` is not the live source of truth. Resolve and download updates separately; do not restore automatic boot-time mod downloads as a troubleshooting shortcut.

**Startup without internet:** in staging boot tests (4.0.0 and 4.3.0) the server also restarted with no network. Production itself was never tried that way. (The Fabric server needed a pinned launcher for this: [DEC-008](../PROJECT.md#dec-008--release-gating-and-fabric-launcher-pin).)

**Stop timeout** (found and fixed 2026-12-14): the template set `STOP_SERVER_ANNOUNCE_DELAY=30`, so on a stop signal the image announces the shutdown in game and waits 30 seconds before stopping the server. Unraid's Docker manager, used by the web interface and the Appdata Backup plugin, passes Docker an explicit stop timeout (`DOCKER_TIMEOUT`, 10 seconds unless set), which overrides any `--stop-timeout` on the container. Those stops killed the server before it saved. The variable was removed with T-014 (DEC-009 in PROJECT.md); afterwards a 10-second stop took 2.6 seconds with `Saving worlds` logged. With the expanded pack a clean stop took about 7 seconds and a busy one more than 10, so `DOCKER_TIMEOUT` in `/boot/config/docker.cfg` was raised from 10 to 60 seconds on 2026-12-14 (backup `docker.cfg.bak-20261214`). Unraid reads it on each request; recheck it after saving the Docker settings page. Do not reintroduce a stop delay unless `DOCKER_TIMEOUT` exceeds it plus the save time. Manual restarts use `docker restart -t 120`.

### 2.3 Read-only inventory (Picard)

```bash
MC=itzg-minecraft-server
DATA=/mnt/user/appdata/minecraft

docker ps -a --filter "name=$MC"
docker inspect --format 'Image={{.Config.Image}} ID={{.Image}} Network={{.HostConfig.NetworkMode}} Restart={{.HostConfig.RestartPolicy.Name}}' "$MC"
docker inspect --format '{{range .Mounts}}{{println .Source "->" .Destination "RW=" .RW}}{{end}}' "$MC"
docker inspect --format 'OpenStdin={{.Config.OpenStdin}} TTY={{.Config.Tty}}' "$MC"
docker inspect --format '{{json .Config.Healthcheck}}' "$MC"
docker port "$MC"
docker inspect --format '{{range .Config.Env}}{{println .}}{{end}}' "$MC" \
  | grep -E '^(TYPE|VERSION|NEOFORGE_VERSION|MEMORY|INIT_MEMORY|MAX_MEMORY|TZ|UID|GID|ENABLE_AUTOPAUSE|AUTOPAUSE_TIMEOUT_EST|AUTOPAUSE_TIMEOUT_INIT|MODS_FILE|REMOVE_OLD_MODS)='
docker exec "$MC" java -version

find "$DATA/mods" -maxdepth 1 -type f -name '*.jar' | wc -l
find "$DATA/mods" -maxdepth 1 -type f -name '*.jar' -exec sha512sum {} + | sort -k2
```

Inspect selected non-secret server properties (do not publish the entire file):

```bash
grep -E '^(online-mode|white-list|enforce-whitelist|gamemode|difficulty|max-players|view-distance|simulation-distance|level-name|server-port|enable-rcon|rcon.port)=' "$DATA/server.properties"
```

To compare production with a staged release, save the `sha512sum` output above to a file, copy it to Spock and run `staging.py verify --manifest … --listing …` ([server staging](DEVELOPMENT.md#server-staging)). The listing holds only public mod file names and hashes; it is still read-only output, not a change.

To identify the installed image for future recovery:

```bash
docker image inspect "$(docker inspect --format '{{.Image}}' "$MC")" \
  --format 'ID={{.Id}} RepoDigests={{json .RepoDigests}}'
```

Keep complete Docker inspection output private; it may contain credentials. The commands above deliberately restrict environment and server-property output.

## 3. Storage and persistent data

Container replacement should leave the host bind mount intact. Removing the bind-mounted data, however, can permanently destroy the world.

```text
/mnt/applications/appdata/minecraft/   # host (pool path); mapped to /data
├── world/                       # current world (created 2026-12-16 with 4.2.0), dimensions, player data
│   └── datapacks/               # our three data packs
├── mods/                        # actual production mod JARs
├── trees/                       # our changes to Dynamic Trees, from the repository
├── config/                      # runtime mod configuration
│   └── luckperms/               # LuckPerms H2 permission database and libraries (confirmed 2026-12-17)
├── logs/                        # server log files
├── server.properties            # server configuration; may contain secrets
├── whitelist.json               # private
├── ops.json                     # private
└── ...                          # LuckPerms data, generated files, loader files
```

The tree is illustrative, not an exhaustive inventory. Locate the actual LuckPerms storage and any external database before designing backups. Production LuckPerms uses `storage-method = "h2"`; its database `luckperms-h2-v2.mv.db`, `contexts.json` and downloaded `libs/` are in `config/luckperms/` (confirmed 2026-12-17; on Fabric they were in `mods/luckperms/`). Back up and preserve that directory with the world. Preserve all relevant world/dimension data, player inventories, statistics, advancements, datapacks and configuration. Do not change `level-name` or select a blank world to solve a startup problem.

The public Git repository contains pack metadata and deliberately selected configuration material, not private player/world data. The host's appdata share and Unraid template must be backed up independently of Git. Parity protection, if present, is not a backup.

## 4. Networking and DNS

### 4.1 Connection paths

| Service | Address | Status at last check |
| --- | --- | --- |
| Public Minecraft | `mc.unimatrixzero.world` | Joined successfully without an explicit port |
| Local Minecraft | `<PICARD_LAN_IP>:25565` | Previously joined successfully; actual IP kept in private notes |
| Apex Minecraft alias | `unimatrixzero.world` | Previously worked; not retested after DNS migration |
| Pack distribution | `https://pack.unimatrixzero.world/pack.toml` | Legacy Pages hostname serving `main`; HTTPS valid and enforced since 2026-12-14; not used by the release selector |
| GitHub Pages default URL | `https://kottmans.github.io/minecraft-unimatrix-zero/pack.toml` | Initially verified; may redirect to custom domain now |

Use the verified public Minecraft subdomain, not the pack distribution hostname, in the multiplayer server list. LAN clients can bypass Playit by using the reserved LAN address of Picard. Keep the exact LAN IP and router reservation details privately; verify them through Unraid/router administration.

### 4.2 Registrar and DNS configuration

The domain remains registered at Squarespace. DNS authority moved to Cloudflare; registrar transfer was not performed.

| Zone / name | Type | Target / value |
| --- | --- | --- |
| Parent domain (registrar delegation) | NS | `serenity.ns.cloudflare.com` |
| Parent domain (registrar delegation) | NS | `sonny.ns.cloudflare.com` |
| `mc` | NS | `livejournal-shire.ns.playit.gg` |
| `mc` | NS | `livejournal-susceptible.ns.playit.gg` |
| `pack` | CNAME | `kottmans.github.io` (DNS only; TTL Auto) |
| `_github-pages-challenge-kottmans` | TXT | Existing GitHub ownership-verification value; keep in DNS, not in this file |

The `mc` subdomain is delegated to Playit. It should not simultaneously have a Cloudflare CNAME or conflicting records for the delegated name. Let Playit manage the Minecraft discovery records in its delegated zone. The existing Premium tunnel (Chicago region at last check) targets the Minecraft service on port 25565. Confirm the agent and local destination in the Playit dashboard rather than assuming the current address or tunnel ID.

There were also older apex A/AAAA/SRV records and imported mail/autodiscover-style SRV records after migration. They were not fully audited or cleaned up. Do not delete them blindly; verify each dependency first. Do not alter the working `mc` delegation to fix `pack` HTTPS.

### 4.3 DNS and connectivity checks (Spock)

```bash
dig +short NS unimatrixzero.world
dig +trace NS mc.unimatrixzero.world
dig +short SRV _minecraft._tcp.mc.unimatrixzero.world
dig +short A mc.unimatrixzero.world
dig +short AAAA mc.unimatrixzero.world
dig @1.1.1.1 pack.unimatrixzero.world CNAME
dig @8.8.8.8 pack.unimatrixzero.world CNAME
```

An SRV target and port may differ from the local Minecraft port; use the returned target and port for any direct TCP test. A successful TCP connection alone does not prove Minecraft login, mod compatibility or permissions. The definitive test is joining the server with the matching Prism instance.

### 4.4 Pack HTTPS troubleshooting

**Resolved 2026-12-14 (T-006).** About a day after the nameserver move, the Pages health check reported the domain valid and HTTPS-eligible, but no certificate had been requested. Removing and re-adding the custom domain once (Pages settings or `PUT repos/kottmans/minecraft-unimatrix-zero/pages` with `cname`) triggered a Let's Encrypt certificate within a minute; **Enforce HTTPS** is on, and the edge served it consistently after about ten minutes. The original diagnosis follows. The first diagnostic on 2026-12-14 returned HTTP 200 for the custom pack URL over plain HTTP, but HTTPS failed with a certificate hostname mismatch. Both Cloudflare nameservers and public recursive resolvers returned the correct CNAME. No parent DS record was found, and the CAA lookup through the CNAME permitted Let's Encrypt. GitHub's completed health response nevertheless reported `dns_resolves: false`, `InvalidDNSError` and `caa_error: Dnsruby::NXDomain`.

Stale resolver/delegation or negative caching after the nameserver migration was the cause: it cleared within a day. The current working configuration was left in place. Do not repeatedly reset the custom domain or disable TLS verification.

```bash
dig @serenity.ns.cloudflare.com pack.unimatrixzero.world CNAME +norecurse
dig @sonny.ns.cloudflare.com pack.unimatrixzero.world CNAME +norecurse
dig @1.1.1.1 unimatrixzero.world DS
dig @1.1.1.1 unimatrixzero.world CAA
dig @1.1.1.1 pack.unimatrixzero.world CAA

gh api -i repos/kottmans/minecraft-unimatrix-zero/pages/health
curl -I https://pack.unimatrixzero.world/pack.toml
```

The Pages health API can return HTTP 202 with an empty object while processing, then HTTP 200 with its diagnostic payload. HTTP 200 from the API itself does not mean the domain passed validation. If the failure persists after propagation, use [GitHub Pages troubleshooting](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/troubleshooting-custom-domains-and-github-pages) and [GitHub Support](https://support.github.com/contact).

After validation succeeds, enable **Enforce HTTPS** in repository Pages settings and verify actual GET requests for the pack and index. Keep the clients on a known-good pinned HTTPS URL until then.

## 5. Administration and permissions

### 5.1 Console access (Picard)

```bash
docker exec itzg-minecraft-server rcon-cli list
docker logs --tail 100 itzg-minecraft-server
docker attach --sig-proxy=false itzg-minecraft-server
```

Detach from the interactive Docker console with **Ctrl+P, then Ctrl+Q**. Do not use Ctrl+C as the routine detach method. RCON works for ordinary commands, but LuckPerms commands previously produced blank RCON output. Use the attached console or authorized in-game chat for LuckPerms if needed. The cause was not established.

### 5.2 Access model

- Keep online authentication and whitelist enabled. Never disable them just to diagnose a failed join.
- The owner retains OP and LuckPerms administration access. Trusted players receive selected permissions rather than OP.
- `default`: ordinary survival, no command-based teleportation (including future home, warp, spawn, back or teleport-request commands).
- `trusted`: selected gameplay/admin conveniences; verify the saved permission nodes and inheritance instead of assuming the policy matches the database.
- Installed permission mod: LuckPerms NeoForge `5.4.150`. Vanilla Permissions has no NeoForge build, so Minecraft's own commands follow operator levels only, and the nodes below have no effect on them ([known issue](KNOWN_ISSUES.md#not-checked-yet) 16).

These are the eight historically discussed trusted nodes; audit actual permissions before making changes:

```text
minecraft.command.teleport
minecraft.command.tp
minecraft.command.locate
minecraft.command.spawnpoint
minecraft.command.time
minecraft.command.weather
minecraft.command.seed
minecraft.command.gamemode
```

Fine-grained target restrictions and Creative-mode limitations were proposed but not verified. The broad gamemode node must not be mistaken for a self-only or Survival-only grant.

Read-only or inspection commands in authorized Minecraft chat:

```text
/lp group default permission info
/lp group trusted permission info
/lp user USERNAME parent info
```

Administration examples (replace `USERNAME`, confirm authorization):

```text
/lp user USERNAME parent add trusted
/lp user USERNAME parent remove trusted
/whitelist add USERNAME
/whitelist remove USERNAME
```

Use `/lp editor` for an interactive review if useful, but keep generated editor URLs private. Test the ordinary and trusted roles with non-OP accounts after permission changes or new command mods.

## 6. Modpack and release management

### 6.1 Source of truth and baseline

Repository: [kottmans/minecraft-unimatrix-zero](https://github.com/kottmans/minecraft-unimatrix-zero).

The original production baseline was imported as exact Packwiz metadata, matched against Modrinth, rather than downloading each project's latest release. Baseline commit:

```text
c7a9c22324318252cf6e30952e9579c71b126b8a
```

| Baseline scope | Count |
| --- | ---: |
| Shared client/server JARs | 76 |
| Server-only JARs | 2 |
| Client-only JARs | 3 |
| Server total | 78 |
| Client total | 79 |
| Union / Packwiz mod entries | 81 |
| Exact provider matches | 81 |

Server-only: LuckPerms and Vanilla Permissions. Client-only: Iris `1.11.7`, Sodium `0.9.2`, Mod Menu `21.0.1`. All 79 clean client downloads matched their expected SHA-512 hashes and the client joined production. The actual pinned versions and side assignments are in `mods/*.pw.toml`; do not duplicate a full inventory in this runbook where it can drift.

A private baseline snapshot preserved 54 server configuration files; the exact live comparison matched at the time. Distant Horizons was separately handled with a sanitized template and private original. A configuration archive in Git or on a workstation is not proof that a new server has had it applied.

### 6.2 Repository workflow

- `main`: approved stable pack; publishes GitHub Pages on push. It is not itself a record that production was deployed.
- `develop`: proposed changes and compatibility testing.
- `test/packwiz-sync`: retained historical client synchronization test branch; do not merge its test history into production.
- `v1.0.0`: annotated tag on `60ae15e` and GitHub release with the player package (2026-12-14). Release steps: [RELEASE](RELEASE.md).
- `v2.0.0`: annotated tag on `da4d214`, the RPG expansion on a fresh world, deployed and selected for stable clients (2026-12-14).
- `v2.1.0`: annotated tag on `9bcd146`, building and performance mods, deployed by adding five server JARs (2026-12-14).
- `v2.2.0`: annotated tag on `a87bb05`, Xaero's maps on clients only, server unchanged; selected for stable clients (2026-12-14).

`pack.toml` defines pack identity, runtime versions and index hash; `index.toml` enumerates managed files; `mods/*.pw.toml` contains exact provider/download metadata and hashes. Git tracks metadata rather than redistributing third-party JARs. Use `packwiz refresh` after deliberate file changes, and review the manifest diffs. Preserve `.packwizignore` so operational docs, scripts and private material are not distributed as client pack content.

Spock development checkout (example local checkout location, adjust for other machines):

```bash
cd /mnt/storage/minecraft_projects/minecraft-unimatrix-zero
git status --short --branch
git log -5 --oneline --decorate
```

For an approved mod change on an appropriate development branch:

```bash
packwiz refresh
git diff -- pack.toml index.toml mods/
```

Do not run bulk update commands blindly, change the game version independently, or merge incompatible versions into `main`. Resolve dependencies and verify actual loader/game versions, side assignments and licenses.

### 6.3 GitHub Pages publishing

The repository uses `.github/workflows/publish-pack.yml` with GitHub Actions as the Pages source. Initial workflow commit: `9bc7b8e`; a successful deployment was observed. The current workflow stages `pack.toml`, `index.toml`, `mods/` and a `.nojekyll` marker for static hosting. It leaves out `config/`, `resourcepacks/` and `trees/`, which the index lists, so this copy cannot be installed from. Our launcher does not use it.

Review Actions runs and Pages settings:

```bash
gh run list --workflow publish-pack.yml --limit 5
gh api repos/kottmans/minecraft-unimatrix-zero/pages
```

The custom domain is configured in GitHub Pages settings. With a custom Actions publication workflow, a repository-root `CNAME` file is not required. Cloudflare proxying is not enabled for `pack`.

### 6.4 Distribution integrity and caching

Raw branch URLs have demonstrated independent caching: `pack.toml` was current while `index.toml` was stale, and Mod Menu did not reinstall until the raw branch response caught up. A raw response advertised `max-age=300`. Do not assume GitHub Pages solves consistency automatically.

For test branches, run from the matching clean Git checkout (Spock):

```bash
BASE=https://raw.githubusercontent.com/kottmans/minecraft-unimatrix-zero/test/packwiz-sync
for FILE in pack.toml index.toml; do
  if curl -fsSL "$BASE/$FILE" | cmp -s "$FILE" -; then
    echo "$FILE: UP TO DATE"
  else
    echo "$FILE: NOT READY"
  fi
done
```

These comparisons cover two manifests, not every indexed payload. Validate all managed file hashes and downloads when certifying a release. The API-backed immutable release selector has passed prototype testing with the actual installer. See [development procedures and evidence](DEVELOPMENT.md#release-selector). Permanent endpoints are verified; the existing stable client remains pinned. The selector route does not rely on GitHub Pages or the custom pack hostname. Coordinate publication with the approved live server release so clients do not update ahead of it.

## 7. Client setup

### 7.1 Known-good Prism profile

Version 4.0.0: Prism Launcher with Minecraft `1.21.1`, NeoForge `21.1.268` and Java 21. Instances for 26.3 (Fabric) can no longer join and cannot be updated to 4.0.0. Obtain Java and the launcher from their official sources. The baseline uses Packwiz installer bootstrap to synchronize before Minecraft starts.

Spock's Flatpak Prism instances directory:

```bash
INSTANCES="$HOME/.var/app/org.prismlauncher.PrismLauncher/data/PrismLauncher/instances"
```

Other installations and platforms have different paths. Use **Folder** / Minecraft folder in Prism to locate the instance rather than assuming this path applies everywhere.

| Instance | Channel |
| --- | --- |
| Unimatrix Zero - 1.21.1 Test | Local test copy of 4.0.0, fed by a pack server on Spock ([local test instance](DEVELOPMENT.md#local-test-instance)) |

The 26.3 stable, test and development instances on Spock were deleted on 2026-12-15.

Players import the Prism instance package from the GitHub release, which sets up everything below ([player package](RELEASE.md#player-package)). It pins the Packwiz bootstrap v0.0.3 and installer v0.5.14 by SHA-256.

To set up an instance by hand, put `packwiz-installer-bootstrap.jar` and `release-selector.jar` in its Minecraft directory, then in **Edit → Settings → Custom Commands** enable the per-instance override and set the pre-launch command. Stable channel for 4.0.0 and later:

```bash
"$INST_JAVA" -jar "$INST_MC_DIR/release-selector.jar" "$INST_MC_DIR" "https://api.github.com/repos/kottmans/minecraft-unimatrix-zero/contents/launcher/stable-1.21.1.txt?ref=main"
```

Do not point profiles at the custom distribution URL: it serves the `main` branch rather than an immutable release.

### 7.2 Version changes and personal files

An installer prompt changed the launcher components during initial testing; the first game launch was vanilla and a restart loaded Fabric correctly. Do not promise seamless Minecraft, mod loader or Java upgrades on the basis of this one test. Verify launcher components and logs, relaunch as required, and coordinate any runtime change with the server.

Personal options, keybindings, graphics settings, shaders, resource packs, screenshots, local worlds and unmanaged configurations should remain outside pack management. Alacrity is the preferred resource pack; Distant Horizons is used on both sides. Respect redistribution permissions for resource packs and mods.

Automatic removal, reinstallation, version replacement (21.0.1 to 21.0.3) and JAR rollback were implementation-verified in development. The stable instance retained its original JAR. Direct Packwiz installation preserved options.txt byte-for-byte; Minecraft itself added only the new unassigned Mod Menu keybinding. Four unmanaged marker files survived synchronization. See [completed test evidence](../COMPLETED_TASKS.md#t-003--verify-client-synchronization) and [development commands](DEVELOPMENT.md). These bounded checks do not establish full world migration or runtime rollback safety.

## 8. Routine operations and troubleshooting

### 8.1 Quick health checks (Picard)

```bash
MC=itzg-minecraft-server
docker ps -a --filter "name=$MC"
docker inspect --format '{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{else}}no-healthcheck{{end}}' "$MC"
docker logs --tail 150 "$MC"
docker exec "$MC" rcon-cli list
docker stats --no-stream "$MC"
df -h /mnt/user/appdata/minecraft
```

To observe startup or errors continuously, use `docker logs -f --tail 100 "$MC"`; Ctrl+C exits log following, not the attached game console. If the server is paused when empty, test by connecting and allowing it to wake before concluding it is offline.

### 8.2 Start / stop / restart (Picard)

Announce maintenance first. Stop gracefully with a generous timeout; do not force-kill a running world unless emergency recovery requires it. Verify logs show a clean save and stop before moving files.

```bash
docker exec itzg-minecraft-server rcon-cli save-all flush
docker stop -t 120 itzg-minecraft-server
# After maintenance, when ready:
docker start itzg-minecraft-server
docker logs -f --tail 100 itzg-minecraft-server
```

If a command fails, inspect the state/logs instead of continuing blindly. The configured container may restart automatically according to its restart policy; verify that it remains stopped during backup or recovery. Do not stop the entire Unraid array merely to restart Minecraft.

### 8.3 Diagnostic decision table

| Symptom | First checks | Avoid |
| --- | --- | --- |
| Server fails to start | Docker state/logs, free space, bind mount, NeoForge/Java pins, incompatible dependencies | Deleting world or updating every mod |
| Local connection fails | Server running/healthy, wake from pause, LAN address, published port, matching game profile | Disabling authentication or whitelist |
| LAN works, remote fails | Playit agent/tunnel, endpoint and SRV/NS delegation, actual Minecraft join | Changing modpack hosting DNS |
| Remote TCP works but join fails | Client/server versions, disconnect message, whitelist, logs, shared mod hashes | Assuming tunnel connectivity proves compatibility |
| Missing or duplicate mod | Local JAR names/hashes, Packwiz side metadata, launch output, manifest consistency | Adding unpinned replacement JARs |
| Packwiz update not visible | Instance pre-launch URL, remote branch vs commit, cache headers, pack/index byte comparisons | Repeatedly reinstalling or deleting the instance |
| Pages TLS invalid | CNAME, authoritative DNS, GitHub health API, certificate validation | `curl -k`, plaintext permanent endpoint, changing Playit records |
| LuckPerms output blank | Attached console or authorized chat, group membership and inheritance | Giving all trusted users OP |
| Client shader/Mesa crash | Prism/client log, graphics driver, Iris/Sodium/Distant Horizons and shader interaction; try without shaders in dev | Assuming server corruption |
| Tick lag / generation lag | CPU/RAM, server tick measurements, concurrent chunk work, disk, DH settings | Arbitrary performance caps without measurement |
| Wrong or empty world | `level-name`, bind mount, actual world files, recent template edits | Generating or overwriting a replacement world |

### 8.4 Distant Horizons and performance

Previous light-load measurement was approximately 0.9 ms mean tick time. It is a historical measurement, not a guarantee under the expanded pack. Distant Horizons settings were intentionally left generous. Last recorded configuration included 12 workers, 100% thread usage, generation/sync distance values of 4096 (units and exact key semantics need verification), radius value 256, generation/sync rates 20/50, global bandwidth unlimited, per-player bandwidth 500 KB/s, `FEATURES` / `SURFACE_THEN_CHUNKS` modes, and `limitIfServerUnhealthy=true`. Check the actual configuration keys and units in the installed version before tuning.

Do not preemptively reduce generation, view distance or thread settings without establishing the actual bottleneck. Track comparable tick measurements and logs with and without players during staging tests.

## 9. Backups, deployment and disaster recovery

**Status:** releases are staged and boot-tested on Spock ([server staging](DEVELOPMENT.md#server-staging)) and installed with `deploy.sh` (section 9.5). Nightly backups run on Picard (section 9.2). The last restore test was on 2026-12-17, with a backup of 4.3.0 made that morning ([T-035](../COMPLETED_TASKS.md#t-035--safe-server-updates-and-backups)). There is no off-host copy (DEC-009). Git is not a world backup.

### 9.1 Before any production change

1. Record the deployed pack commit, image digest, Minecraft/NeoForge/Java versions, mod hashes and configuration state.
2. Export/save the current Unraid container template privately, including credentials and actual host/network settings.
3. Announce maintenance; flush world saves and stop gracefully.
4. Create a full backup of the bind-mounted data and any external permission database or other external state. Keep it on independent storage; verify archive integrity and available space.
5. Resume the unchanged server if the backup or staging plan fails. Do not proceed without a usable recovery point.
6. Stage and boot-test the new pack on Spock (`staging.py stage` and `boot-test`), which uses its own data directory and publishes no port; never bind a staging server to the live data directory.

### 9.2 Backups (Picard)

Unraid's Appdata Backup plugin backs up the Minecraft container nightly, one container at a time. It stops the container, archives the whole data directory as `itzg-minecraft-server.tar.zst` (world and dimensions, `config/` including `config/luckperms/`, `mods/`, `trees/`, whitelist, ops and server properties), verifies the archive against the data, and starts the container again. Each run's folder also holds the Unraid container templates, and a flash-drive backup is kept beside it. Players are disconnected for about a minute. Under **Appdata source(s)** the plugin must list the parent folder `/mnt/applications/appdata`, never `/mnt/applications/appdata/minecraft` itself: it skips a container folder that is exactly a source path, keeps only `downloads/`, and still reports "Backup created without issues". That happened on 2026-12-15, 16 and 17, after the move to the direct pool path; corrected on 2026-12-17. The list only tells the plugin which container folders belong to appdata: it copies the folders of the selected containers, not the whole source. The backups are on an array disk separate from the pool that holds appdata; destination, schedule and retention are recorded privately (section 11). Parity is not a backup, and there is no off-host copy (DEC-009 in PROJECT.md). Archives contain private data (player data, whitelist, ops, RCON settings); keep them on restricted storage.

**Graceful stop:** the plugin stops the container with Unraid's `DOCKER_TIMEOUT`, 60 seconds since 2026-12-14 (section 2.2). Until 2026-12-14 a 30-second shutdown announcement made it kill the server before it saved, so earlier archives hold the world as of its last autosave. Look at the size of `itzg-minecraft-server.tar.zst` after every change to the container's paths or to the plugin: it was 2.85 GB on 2026-12-17, with the old world; the empty ones were 111 bytes. Check occasionally that the plugin's `backup.log` reports the Minecraft stop well inside the timeout and that the server log for that night shows `Saving worlds`.

A backup is not proven until it restores. Compute the archive's SHA-256 on Picard, copy the archive to Spock with a `sha256sum`-format `ARCHIVE.sha256` beside it, and run the [restore drill](DEVELOPMENT.md#restore-drill), which boots it in isolation on production's image and compares its JARs with the release manifest.

### 9.3 Proposed release gate

The release steps are in [RELEASE](RELEASE.md); these are the checks behind them.

- Stage the exact release commit with `staging.py stage` (server-side JARs verified against their pinned hashes: SHA-512 for Modrinth, SHA-1 for CurseForge; static dependency and side checks) and pass `boot-test` with the image digest intended for production. Before changing production, compare its JARs with the previous release manifest using `verify --listing`. Do not download over the live `mods/` directory.
- Test a clean world and a separate copy of production; protect the live world during world-generation changes, mod removals and registry migrations.
- Verify startup, existing chunks, inventories, dimensions, permissions, gameplay, restart persistence and multiplayer from a matching client.
- During a maintenance window, run the release's `deploy.sh` (section 9.5), then check the log and join.
- Only advertise the corresponding approved client release after server verification, with a coordinated maintenance/update plan. Keep the previous manifest and backup.
- Record deployment date, commit/tag, backup reference and test results. No GitHub Actions runner should receive direct administrative access to Picard.

### 9.4 Rollback and full recovery

If a deployment fails, do not repeatedly start production with mixed mod versions. Stop the server and preserve logs and the failed state. Restore the matching previous runtime, modpack, configuration and **world backup** as a consistent set. Reverting JARs alone may not reverse registry or world-format changes.

For a full recovery on a replacement host:

1. Verify the archive checksum, restore into a new private staging path, and confirm expected world and data files exist. Preserve ownership and permissions using appropriate local tools.
2. Recover the private Unraid template, credentials, whitelist, ops list and LuckPerms data (including external database if used). Recreate the recorded container image/runtime and data mapping without starting it against an empty or unintended path.
3. Start an isolated copy first. Confirm the known world, player inventory, dimensions, permissions and exact approved mod versions. Stop staging cleanly.
4. Point production at the verified restored data, not the original failed data. Keep the failed state until recovery is accepted. Verify the published port and firewall/access policy.
5. Restore Playit agent/tunnel mapping as necessary, test LAN and public Minecraft connections and ensure the advertised client release matches.

The exact restore commands depend on actual backup layout, ownership and replacement host. Do not extract an archive over a running world. The current backup destination, schedule, retention and tested recovery point must be recorded privately when implemented.

### 9.5 Server artifact pins and rollback plan

**Updating.** On Spock, stage the release against the one production runs now, which is the commit in `launcher/stable-1.21.1.txt` ([server staging](DEVELOPMENT.md#server-staging)), and copy the package to its own folder in `unimatrix-releases/` on Picard. Then, in Picard's terminal:

```bash
bash /mnt/applications/appdata/unimatrix-releases/RELEASE/deploy.sh
```

| Step | What `deploy.sh` does | If it fails |
| --- | --- | --- |
| 1 | Checks every file of the package, that the server runs exactly the previous release (mods, `trees/`, data packs), and that there is room for two copies of the world | Nothing is changed |
| 2 | Copies the new files next to the server and checks them, then stops it. It goes on only if the server is down and logged that it saved the world | The old version is started again |
| 3 | Saves `world/`, `config/` and `trees/` to `before.tar` and compares it with the originals | The old version is started again |
| 4 | Moves the old files aside and the new ones in, and checks the result | The old version is put back, with its world and settings |
| 5 | Starts the server. It must finish starting, answer three times in a row, answer on its console, have our data packs switched on and still hold the right files | The old version is put back, with its world and settings |

It deletes nothing. Whatever it replaced, `before.tar`, a failed new version and the messages are in `kept-DATE` beside the script, and each update needs about the size of the world. Remove an old `kept-DATE` folder by hand once a newer nightly backup exists. After a power cut in the middle of an update, do not start the server: compare the data folder with `kept-DATE` first.

It changes mods, `trees/`, our data packs, and those files of `server/config/` that differ between the two releases. Other settings stay as the server has them. It cannot start a new world, or change Minecraft, NeoForge, the image or the container template; those remain separate, approved steps.

- **Old scripts.** Do not run the `update.sh` of an earlier release. They go on after a damaged file or a failed stop, and those of 4.1.0 and 4.2.0 can delete the world. Those two were renamed to `update.sh.OLD-DO-NOT-RUN` on 2026-12-17. The one of 4.0.0 starts a new world too, but refuses once someone has played.
- **Pins.** `server-manifest.json` records the pack commit, index hash, Minecraft and NeoForge versions, each JAR's SHA-512 and provider IDs, and the hashes of `trees/` and the data packs. The boot-test report records the image digest and Java version. Keep both for the current and previous production releases.
- **Going back later.** Once a release has run on the world, its mods may have changed it. Restore JARs, `config/`, `trees/` and the world from before the update together (section 9.4), and point the stable selector at the previous release.
- **By hand.** Replace top-level `*.jar` files only, never the whole `mods/` directory, and check the result with `verify --listing` before starting. Files copied as root on Picard are unreadable to the server, which then fails with `Mod discovery failed` (seen 2026-12-14): use `chown --reference=whitelist.json mods/*.jar` and `chmod 644 mods/*.jar`.

Earlier releases: v1.0.0 needed no deployment; v2.0.0 (T-011) and v2.1.0 (T-017) were installed by hand. Their artifacts are in `unimatrix-releases/` on Picard.

### 9.6 Moving production to 4.0.0

Done on 2026-12-15 and 2026-12-16. Deployed on 2026-12-16: 180 server JARs of
the 4.0.0 release (LuckPerms 5.4.150) and its three data packs, on a new world, with
image `itzg/minecraft-server@sha256:34d9cc2d392774859412d7a73ce6c6e9849d01f1c5b6e11cdd05a1a55f57e6d8`.
Checked: mod hashes, data packs, whitelist, server ping and a player's join.

Version 4.0.0 runs Minecraft 1.21.1 on NeoForge with Java 21 and a new world
([DEC-015](../PROJECT.md#dec-015--minecraft-1211-on-neoforge)). Container template changes:

| Setting | 26.3 | 4.0.0 |
|---|---|---|
| Repository | `itzg/minecraft-server@sha256:024db339…` (java25) | a `java21` image, pinned by the digest that passed the boot test |
| `TYPE` | `FABRIC` | `NEOFORGE` |
| `VERSION` | `26.3` | `1.21.1` |
| `FABRIC_LOADER_VERSION`, `FABRIC_LAUNCHER_VERSION` | `0.20.1`, `1.1.2` | remove both |
| `NEOFORGE_VERSION` | — | `21.1.268` |
| `LEVEL_TYPE` | `unimatrix:spaced` | `unimatrix:spaced` |

Order, in an announced maintenance window with no players online:

1. Take a verified backup if anything from 26.3 is to be kept. A 1.21.1 server cannot open the 26.3 world.
2. Stop the container. Remove the old world, top-level `mods/*.jar`, `config/` and the Fabric launcher files; keep `whitelist.json`, `ops.json` and `server.properties`.
3. Copy `mods/luckperms/luckperms-h2-v2.mv.db` to `config/luckperms/`: LuckPerms keeps its data there on NeoForge. Check groups afterwards. Without Vanilla Permissions, Minecraft's own commands follow operator levels only.
4. Copy in the staged artifact's `mods/`, this repository's `server/config/`, and all three directories of `server/datapacks/` into `world/datapacks/`, before the first start. Set ownership and modes as in section 9.5.
5. Change the template, start, and check health, the mod list (`neoforge mods`), `datapack list`, the End's `land_biomes_size` (448) in `level.dat`, the whitelist and a join.
6. Create `launcher/stable-1.21.1.txt` with the release commit, then publish the new player package. Leave `launcher/stable-commit.txt` as it is.

### 9.7 Moving production to 4.1.0

Done on 2026-12-16: six server JARs added (186 in total), the `unimatrix-fixes` data pack
and `config/serilum/silkiertouch.json` updated, on a new world at the maintainer's request.
4.1.0 also runs on a 4.0.0 world; this was tested on a copy. Checked: mod hashes, data packs,
log and server ping. The previous world was kept on Picard as
`unimatrix-releases/1f6114d76271/world-before-20261216-190244.tar` until 2026-12-17 (section 9.10). To go back, restore
that file, remove the six JARs and point the stable selector at `bb3a747`.

### 9.8 Moving production to 4.2.0

Done on 2026-12-16: six server JARs added (192 in total), the `unimatrix-skills` data pack
updated, and the repository's `trees/` folder copied beside `mods/`, on a new world at the
maintainer's request. Checked: mod hashes, data packs, `trees/`, log and server ping. The
previous world was kept on Picard as
`unimatrix-releases/89859bb79bc1/world-before-20261216-202409.tar` until 2026-12-17. To go back, restore that
file, remove the six JARs and `trees/`, and point the stable selector at `1f6114d`.

### 9.9 Moving production to 4.3.0

Done on 2026-12-16 on the same world: one server JAR added (193 in total) and
`config/dynamicfelling-server.toml`. Earlier that evening `maxTreeHardness` and
`axeDamageMode` in `config/dynamictrees-server.toml` were changed on the running server;
NeoForge reloads such a file at once, and players get the new values when they next join.
Checked: mod hashes, settings, log and server ping. The world from before the update was kept on
Picard as `unimatrix-releases/c2645c713571/world-before-20261216-220113.tar` until 2026-12-17, and the earlier
tree settings as `unimatrix-releases/89859bb79bc1/dynamictrees-server.toml.before-20261216`.
To go back, remove the JAR and its config file and point the stable selector at `89859bb`.

### 9.10 Moving production to 4.4.0

Done on 2026-12-17 on the same world, the first update with `deploy.sh` (section 9.5): 18 server
JARs added (211 in total), the `unimatrix-fixes` data pack updated, and `config/improvedmobs/`
(`common.toml`, `equipment.json`) and `config/dungeon_difficulty/difficulty_v2.json` added. The
server was down for 42 seconds. Checked by `deploy.sh`: the package and the previous release, the
saved world, the start, three health answers in a row, the console, the data packs and the files.
The files it replaced are in `unimatrix-releases/278c4f751351/kept-20261217-212732/old/`. To go back,
restore a nightly backup from before the update as in section 9.4 and point the stable selector at
`c2645c7`.

The same day the maintainer had every world but the current one deleted, while the pack is still
being tested: the retired `world-v1.0.0` (DEC-010) in the data directory, the copies from the updates
to 4.1.0, 4.2.0 and 4.3.0, and `before.tar` of this update. Older nightly backups still hold
`world-v1.0.0` until the plugin removes them.

## 10. Outstanding work and known issues

Current project status and remaining work are maintained in [PROJECT.md](../PROJECT.md#current-status) and [TASKS.md](../TASKS.md). Historical implementation evidence is in [COMPLETED_TASKS.md](../COMPLETED_TASKS.md). The runbook is authoritative for operator procedures and last recorded live settings, not the task queue.

Pack hostname HTTPS is valid and enforced (section 4.4). Production moved to Minecraft 1.21.1 / NeoForge on 2026-12-16 (section 9.6, T-030) and runs version 4.4.0 since 2026-12-17 (section 9.10). Old 26.3 instances stay on `9cde509` and can no longer join. Preserve normal survival permissions and the current world; the retired `world-v1.0.0` was deleted on 2026-12-17 at the maintainer's request (section 9.10); expansion constraints are in PROJECT.md.

## 11. Maintenance of this runbook

Update this document whenever a production setting, connection endpoint, deployment mechanism, permission policy or recovery procedure changes. Keep the live mod inventory in Packwiz metadata rather than duplicating it here. Record temporary incidents with dates and a resolution when known; mark proposed settings as proposed.

After each production release, record (in an appropriate public or private location):

- Deployment date, pack version/commit, runtime versions and image digest.
- Actual server-side mod hashes, config changes and successful health/join checks.
- Backup identifier and location, rollback point, and most recent restore-test date.
- Any DNS or tunnel changes and their verified result.

### Private operations inventory (keep outside this public repository)

Maintain an access-controlled local record or password-manager entry with the actual LAN address and DHCP reservation, complete Unraid template export, full image digest, host identity/permissions, private DNS/tunnel details, RCON and Playit credentials, GitHub/registrar recovery information, player/admin identifiers and UUIDs, whitelist/ops/LuckPerms database, backup paths/credentials, and latest restore evidence. Never publish world seeds, private player data, complete Docker environment dumps, token-bearing links or secrets. Do not assume `.gitignore` protects material that was already committed.

Before adding new docs/configuration, inspect `git diff --cached` for private material. Keep this file in `docs/`, which is excluded from the current Packwiz client distribution. Do not put private notes in public Git history even temporarily.

## 12. References

- [itzg Minecraft server image documentation](https://docker-minecraft-server.readthedocs.io/en/latest/)
- [itzg server commands](https://github.com/itzg/docker-minecraft-server/blob/master/docs/sending-commands/commands.md)
- [itzg backup companion (candidate, not installed by this runbook)](https://github.com/itzg/docker-mc-backup)
- [Packwiz documentation](https://packwiz.infra.link/)
- [Packwiz installer setup](https://packwiz.infra.link/tutorials/installing/packwiz-installer/)
- [Packwiz refresh](https://packwiz.infra.link/reference/commands/packwiz/refresh/)
- [Prism Launcher](https://prismlauncher.org/)
- [LuckPerms documentation](https://luckperms.net/wiki/Home)
- [Playit.gg](https://playit.gg/)
- [Cloudflare DNS documentation](https://developers.cloudflare.com/dns/)
- [GitHub Pages custom domain troubleshooting](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/troubleshooting-custom-domains-and-github-pages)
- [GitHub Pages HTTPS](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)

Configuration provenance: project handoff dated 2026-12-13, captured baseline inventory/configuration checks, and subsequent Git, Prism, DNS and Pages diagnostics dated 2026-12-14. Upstream links explain tooling; they do not independently verify this private server's live configuration.
