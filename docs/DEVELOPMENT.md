# Development

Owner: Implementer / Maintainer. Update when verified development commands or validation procedures change. See [project policy](../PROJECT.md) and [active tasks](../TASKS.md) before modifying the pack.

## Environment and branches

Use Git, authenticated GitHub CLI, Packwiz CLI, Python 3 (3.11+ for tomllib), Prism Launcher and, for server boot tests, rootless Podman. Production runtime pins and the stable/development Prism setup are in [operations](OPERATIONS.md). Use one checkout on `develop` for normal work; `main` publishes stable content. Isolated test branch `test/packwiz-sync` contains historical synchronization experiments; do not merge it. Create another branch only for an approved isolation need. Never point experimental changes at the production world.

```bash
git status --short --branch
git log -5 --oneline --decorate
packwiz --help
packwiz modrinth add --help
```

## Exact mod changes

Inspect `mods/*.pw.toml` and `pack.toml`, verify compatibility against the chosen provider version (game, loader, dependency IDs, licenses and both sides). Use explicit Modrinth project and version IDs together. For example, the tested Mod Menu upgrade was:

```bash
packwiz modrinth add --project-id mOgUt4GM --version-id l3vdx2pJ
```

This command is an example from the 26.3 baseline, not an instruction to add or upgrade anything. Do not add a separate slug when using ID flags; version ID alone also failed in the tested CLI. Packwiz created `mods/modmenu.pw.toml` instead of replacing imported `mods/mod-menu.pw.toml`. After verifying new metadata (same project ID, expected version, side, URL/hash), the test replaced the original canonical filename:

```bash
# Only after confirming both paths refer to the same intended project:
mv mods/modmenu.pw.toml mods/mod-menu.pw.toml
packwiz refresh
git diff --stat
git diff -- mods/ pack.toml index.toml
```

Never blindly overwrite a different project's metadata. Check for duplicates by provider project ID, not just filename, including unexpected dependencies. Counts change only with approved scope. A useful Modrinth duplicate check:

```bash
python3 - <<'PY'
from pathlib import Path
import tomllib
from collections import defaultdict
ids = defaultdict(list)
for p in Path('mods').glob('*.pw.toml'):
    meta = tomllib.loads(p.read_text())
    project = meta.get('update', {}).get('modrinth', {}).get('mod-id')
    if project:
        ids[project].append(str(p))
duplicates = {k: v for k, v in ids.items() if len(v) > 1}
for k, v in duplicates.items():
    print(k, *v)
raise SystemExit(bool(duplicates))
PY
```

This checks only Modrinth project IDs, not internal mod IDs or other providers; staging checks those. Verify those separately when introduced.

`packwiz modrinth add` also adds or replaces declared dependencies: adding Chimes once raised Fabric API from 0.167.0 to 0.169.4. Read `git status` after every add, revert dependency changes you did not intend, and add a needed library first, at the version you chose, so packwiz finds it present. Side comes from Modrinth's metadata; values packwiz does not know (such as `client_only_server_optional`) become `both`. Set the side yourself, by the rule below.

### Choosing a side

Players get a mod only when their game needs it ([DEC-013](../PROJECT.md#dec-013--players-install-only-what-their-game-needs)). For each new mod, and for each mod whose role changes:

1. Read the author's client and server settings (Modrinth `client_side` and `server_side`, or the CurseForge page).
2. Open the JAR: the `side` of its dependencies and any `displayTest` in `META-INF/neoforge.mods.toml`, client mixin configs, and `assets/` beyond `lang/` (textures, models, blockstates, items, sounds, particles, shaders). Blocks, items or entities registered in code, and network payloads, mean both sides.
3. Check which mods on players' games depend on it; NeoForge refuses to start a game with a missing dependency.
4. Choose: `client` for players-only effects and tools; `both` when players' games need it or work noticeably better with it; otherwise `server`. World generation, structures and data-only mods (enchantments, skill trees, loot tables) are `server`. Biome and item names for server-only mods must still reach players, for example through the Sparkles resource pack.
5. When a mod leaves players' games, test a join from a game without it (a boot test with `--join-port`, the test server's whitelist set over its console) before publishing.
6. Let players switch off every `client` and `both` mod ([DEC-014](../PROJECT.md#dec-014--players-choose-the-players-only-extras)). Add this to its `.pw.toml`, then run `packwiz refresh`:

   ```toml
   [option]
   optional = true
   default = true
   description = "Needed to join Unimatrix Zero. What it does. Keep it on while this is on: Other Mod."
   ```

   Start with `Needed to join Unimatrix Zero.` exactly when the server refuses players without the mod; the release selector looks for those words to warn a player who switched it off. That is the case when the mod adds entries to a registry the server syncs (blocks, items, entities, sounds, particles, attributes and so on; `/neoforge dump registry` lists them), when it has a network channel that is not optional, or when another needed mod requires it. If unsure, call it needed. `scripts/client/test_optional_mods.py` checks that every mod has the option.

   The installer asks once when a mod becomes optional, then shows **Optional mods...** for 10 seconds at each start. It stores the choice in the instance's `packwiz.json`. With `-g` (no window) it keeps the stored choice, or the default.

### Skill trees

The trees are designed in `scripts/skills/trees.py` and their capstone abilities in `scripts/skills/capstones.py`. After a change, run `python3 scripts/skills/build_skill_trees.py` to regenerate `server/datapacks/unimatrix-skills/` and [SKILL_TREES.md](SKILL_TREES.md), then `python3 -m unittest discover -s scripts/skills`. Do not edit the generated files. `--report` prints the pacing; `LIMITS` in `trees.py` caps what one player can reach in each stat. The data pack goes into the world's `datapacks/` folder.

### Key bindings

Follow [keeping the key list right](KEYBINDINGS.md#keeping-this-page-right) when a mod with keys is added or removed.

### Known issues

Record every problem found in testing or play in [known issues](KNOWN_ISSUES.md), and move it to Fixed in the change that solves it.

### LuckPerms on 1.21.1

Use the build labelled for 1.21.4 (5.4.150). The last one labelled for 1.21.1 (5.4.140) kicks players with "Invalid player data" while they join, when another mod, such as Balm, checks a permission first. Newer builds were reported not to start. A server boot test does not show this; only a join does.

### Linking mods

Document every change that makes two or more mods work together, in the same commit: a row under [links between mods](MODS.md#links-between-mods) with what it does, what happens without it, and the file. Prefer our own data pack files that refer to the mods' content by ID; do not copy a mod's files, whose licence may forbid it.

- **Which mod wins.** When two mods ship the same file, the game uses one of them whole. Do not infer which from the world: look the result up in the running server.
- **Biome features.** Add them with `neoforge:add_features` under `data/unimatrix/neoforge/biome_modifier/`. A feature listed twice in a biome, or in a different order than in another biome, stops the server with "Feature order cycle found". Where another biome already uses a feature, place it again under an ID of our own.
- **Damage types.** RPG Series tags its magic `c:is_magic`, Iron's Spells `neoforge:is_magic`, and Ace's Spell Utils (Cataclysm: Spellbooks) only `aces_spell_utils:*_magic`. Use `#unimatrix:magic` for all of them; `/neoforge tags minecraft:damage_type get unimatrix:magic` lists its contents.
- **Ground check for a building.** Use Lithostitched's `set_structure_spawn_condition` with a `grid` of `height_filter` conditions, as in `level_ground/`. The range is the building's start height minus the ground height, so subtract how far the ground may rise and add how far it may drop.
- **Villages.** `scripts/server/village_zones.py` writes other mods' structure sets with a zone around villages. Run it again when one of those mods is added, updated or removed: the server does not start if a set names a structure that is gone.
- **Switching a broken file off.** Put a file with only `{"neoforge:conditions": [{"type": "neoforge:false"}]}` at the same path in `unimatrix-fixes`.
- **Hiding many files of one mod.** Use `filter` in the `pack.mcmeta` of `unimatrix-fixes`. The game combines every namespace in the list with every path in it, so give each entry a narrow path; an entry without one hides all files of every listed namespace.
- **Replaced item lists.** `enchantable/equippable.json` in `unimatrix-fixes` replaces the lists of all mods. When you add, update or remove a mod with wearable items, compare it with the mods' own files.
- **Trees.** Files in [`trees/`](../trees/) override Dynamic Trees. Packwiz gives them to players; the server needs the same folder beside `mods/`, so staging artifacts hold it and `deploy.sh` installs it. A species file replaces the mod's whole file: compare them when a tree mod is updated. Files in `world_gen/` are added to the mods' own.
- **MCA villagers.** MCA Reborn replaces `minecraft:villager`. Find special villagers by their tags, not by that type.
- **Forge names.** Files written for Forge may use `#forge:` tags, which NeoForge does not have; the NeoForge names start with `#c:`.

### CurseForge-only mods

Use CurseForge only for mods not published on Modrinth ([DEC-012](../PROJECT.md#dec-012--curseforge-only-mods)). Pin the project and file:

```bash
packwiz curseforge add --addon-id 1757481 --file-id 9613436
```

CurseForge entries have no URL; they record `project-id`, `file-id` and a SHA-1. packwiz writes `side = "both"` for them, so set the side yourself, and answer no to its dependency prompt when the pack already has the library from Modrinth (it would add a second copy). Before committing, prove that players' launcher can fetch the file: serve a scratch pack containing only the new entries (`python3 -m http.server --bind 127.0.0.1`) and run `java -Djava.awt.headless=true -jar packwiz-installer-bootstrap.jar -g http://127.0.0.1:PORT/pack.toml` in an empty folder; it must report each file as downloaded, not ask for a manual download. Staging checks that CurseForge project IDs are unique.

## Reproducible client synchronization

Mutable raw branch URLs demonstrated separate cached responses. Comparing just pack.toml and index.toml is useful but not enough to certify all files. Use an exact published commit for tests. A development Prism pre-launch command uses the instance Java, bootstrap and URL; see operations for actual configuration. Do not change stable instance or production. With Minecraft closed, standalone installation can isolate installer behavior from the game:

```bash
# From the matching repository checkout; set DEV and JAVA to actual paths first.
REV=$(git rev-parse HEAD)
PINNED="https://raw.githubusercontent.com/kottmans/minecraft-unimatrix-zero/$REV"
(
    cd "$DEV" &&
    "$JAVA" -jar packwiz-installer-bootstrap.jar "$PINNED/pack.toml"
)
```

The tested Flatpak Java was located in Prism's `java/java-runtime-epsilon/bin/java`. This path is installation-specific. Verify `java -version` and work directory before execution. Standalone installer test uses the same Java and instance directory as the launcher, but does not start Minecraft. Ensure the launch hook also points to the tested revision before subsequent smoke tests.

Check actual JARs, not menu buttons; verify SHA-512 against approved metadata, side counts and absence of old duplicates. Preserve an actual copy of options.txt before a test, compare after standalone install, then after game launch to distinguish game changes. Use disposable markers in personal directories for bounded preservation checks; real modded world migration requires a separate copied-world test. Rollback to exact previous approved revision and recheck hashes and files. Restore the permanent development selector hook after isolated testing. Historical results are in [T-003](../COMPLETED_TASKS.md#t-003--verify-client-synchronization).

## Release selector

The Java helper and validation test live under `launcher/release-selector/`.
Build with a JDK 21 or newer; the helper runs under the instance's Java 21.
From the repository root (build in a temporary directory, not in the pack):

```bash
BUILD=$(mktemp -d)
javac --release 21 -d "$BUILD" launcher/release-selector/*.java &&
java -cp "$BUILD" SelectorTest &&
jar --create --file "$BUILD/release-selector.jar" \
    --main-class ReleaseSelector -C "$BUILD" ReleaseSelector.class
```

Copy the built JAR to the intended instance's Minecraft directory alongside
`packwiz-installer-bootstrap.jar`. The source is tracked; compiled JARs are not
Packwiz payloads. The prototype was built with Java 21 and tested on Linux with
Prism Java 25. Players receive it in the Prism instance package built by
`scripts/client/package_instance.py` ([RELEASE](RELEASE.md#player-package)).
Windows and macOS remain unverified.

Permanent selector URLs (published and verified):

- Stable, 4.0.0 and later (Minecraft 1.21.1): `https://api.github.com/repos/kottmans/minecraft-unimatrix-zero/contents/launcher/stable-1.21.1.txt?ref=main` (created when 4.0.0 is released)
- Frozen, Minecraft 26.3 instances: the same address with `stable-commit.txt`. Never point it at a 1.21.1 commit: those instances run Fabric

The stable 26.3 instance switched to the stable URL on 2026-12-14 (T-009). The helper
makes an unauthenticated HTTPS request with `Accept: application/vnd.github.raw+json`
and validates a 40-character lowercase commit SHA. It delegates to Packwiz at
`https://raw.githubusercontent.com/kottmans/minecraft-unimatrix-zero/<sha>/pack.toml`
using the instance's Java and propagates the subprocess exit status. Do not
embed API tokens. Discovery failures abort launch; do not bypass TLS or silently
fall back to raw branch selectors. API errors/rate limiting may prevent launch.

To inspect a published selector without starting the game:

```bash
curl -fsSL -H 'Accept: application/vnd.github.raw+json' "$SELECTOR"
```

Resolve the expected commit from the approved selector file, compare the response,
then run the helper with Minecraft closed and check managed JARs/hashes. For a
rollback, publish a selector pointing to a retained approved commit; never rewrite
published commit history. Do not activate an incompatible stable selector before
production is ready. The API can cache results; maintenance must accommodate
stale clients. A push to either branch alone must not change its selected SHA.

### Local test instance

Play-test unpublished work with a separate Prism instance (Minecraft 1.21.1,
NeoForge 21.1.268, Java 21) whose pre-launch command reads a pack server on the
same machine:

```bash
# In the repository, or a copy of pack.toml, index.toml, mods/, resourcepacks/ and config/
python3 -I -m http.server 8097 --bind 127.0.0.1
# Pre-launch command of the test instance
"$INST_JAVA" -jar "$INST_MC_DIR/packwiz-installer-bootstrap.jar" -g http://127.0.0.1:8097/pack.toml
```

Server-only mods and the data packs do not appear in its single-player worlds;
join a boot-test server (`--join-port`) to see them.

### Prototype verification — 2026-12-14

- Baseline commit `dd902ab` and upgrade `ed69fca` contain Mod Menu 21.0.1 and
  21.0.3 respectively. Selector change `a6b398e` upgraded automatically without
  changing the helper invocation; rollback `62218ca` restored the original using
  API discovery. Each verified 79 JARs, only the intended Mod Menu JAR, and its
  approved SHA-512. Both server-only entries were skipped.
- Stale raw responses kept a consistent old snapshot. Timestamp and no-cache
  requests failed to retrieve the rollback immediately; API returned the new
  SHA while raw remained stale. Observed API cache 60 seconds; limit 60/hour/IP.
- Prism on Linux launched with the valid experimental API selector and refused
  launch with an unreachable `.invalid` hostname. Missing selector behavior and
  failures partway through Packwiz installation are not established by that test.
- Both permanent endpoints were subsequently verified against their selected
  commits; both helper invocations preserved the exact 79-client-JAR baseline
  in the development instance. The permanent development hook launched in Prism.
  See [T-005](../COMPLETED_TASKS.md#t-005--consistent-release-distribution).
  Clean player packaging and production activation remain separate. No production
  server or stable instance changes were made.

## Server staging

`scripts/server/staging.py` builds and checks a server artifact from one exact
commit. It uses only the Python standard library, Git and, for boot tests,
rootless Podman, and never contacts production. Keep artifacts, the download
cache and boot-test data outside the repository; on Spock use
`/mnt/storage/minecraft_projects/unimatrix-staging/`.

```bash
S=/mnt/storage/minecraft_projects/unimatrix-staging
SHA=$(git rev-parse --verify "$REVISION^{commit}")
python3 -m unittest discover -s scripts/server
python3 scripts/server/staging.py stage --commit "$SHA" \
    --output "$S/artifacts/${SHA:0:12}" --cache "$S/cache"
python3 scripts/server/staging.py boot-test --accept-eula --heap 4G \
    --artifact "$S/artifacts/${SHA:0:12}" \
    --workdir "$S/boot-tests/${SHA:0:12}-$(date +%Y%m%d-%H%M%S)" \
    --level-type unimatrix:spaced \
    --datapack server/datapacks/unimatrix-worldgen \
    --datapack server/datapacks/unimatrix-skills \
    --datapack server/datapacks/unimatrix-fixes
```

For production, add `--previous` with the release the server runs now. The output
is then a package with `deploy.sh`, to be copied to Picard
([OPERATIONS §9.5](OPERATIONS.md#95-server-artifact-pins-and-rollback-plan)):

```bash
python3 scripts/server/staging.py stage --commit "$SHA" --cache "$S/cache" \
    --previous "$(cat launcher/stable-1.21.1.txt)" --output "$S/artifacts/${SHA:0:12}"
```

`stage` reads `pack.toml`, `index.toml` and metadata from the commit, not the
working tree, and fails closed. Index and metadata hashes must match. The pack
must pin exactly Minecraft and NeoForge, and every `.pw.toml` must be indexed.
URL downloads must be HTTPS from `cdn.modrinth.com` with a SHA-256 or SHA-512
hash. CurseForge entries (`mode = "metadata:curseforge"`) need numeric project
and file IDs and a SHA-1; staging downloads them from
`https://mediafilez.forgecdn.net/files/<file-id / 1000>/<file-id % 1000>/<name>`.
Filenames must be plain `.jar` names, and Modrinth projects, CurseForge projects
and mod IDs unique. Client-only resource and shader
packs (`resourcepacks/`, `shaderpacks/`) and checked `config/` files are allowed
but never enter the server artifact; `trees/` does. Other locations are rejected. It selects
`both` and `server` entries and verifies each download against its pinned
SHA-512, using a hash-keyed cache. It then reads each JAR's
`META-INF/neoforge.mods.toml`: every dependency required on a server must come
from the staged set, a nested JAR or the loader. A JAR without that file is
rejected unless it declares itself a library. NeoForge at boot remains
authoritative for version ranges. Client mods are not checked yet; T-011 found
client-only conflicts that way, so launch the development instance before
production. Output goes to a temporary sibling directory
and is renamed only after all checks pass. It contains `mods/`,
`trees/`, all of `server/datapacks/` as `datapacks/`, `server-manifest.json`
(commit, index hash, runtime pins, per-file SHA-512 and provider IDs) and
`SHA512SUMS`. The same commit gives a byte-identical manifest. With `--previous`
it also holds `deploy.sh` from the working tree, `PREVIOUS_SHA512SUMS` (what the
server must hold before the update), `VERSIONS`, and those files of
`server/config/` that differ between the two releases. Both releases must use the
same Minecraft and NeoForge.

`scripts/server/test_deploy.py` runs `deploy.sh` against a pretend server and makes
every step fail once. After a change to the script, also try it on a real test
server: start a boot-test data directory of the previous release in a container
of your own, put a `docker` stand-in that calls Podman first in `PATH`, and run
`deploy.sh` with `DATA` and `MC` set, once with a good release and once with a
broken one. On Fedora the container needs `--security-opt label=disable`, or the
server cannot read the files moved in.

`verify --manifest FILE --mods-dir DIR` or `--listing FILE` compares top-level
`*.jar` files, or `sha512sum` output such as the
[runbook inventory](OPERATIONS.md#23-read-only-inventory-picard), with a
manifest. It reports missing, unexpected and mismatched JARs and exits non-zero
on any difference.

`boot-test` needs `--accept-eula`. It rechecks the artifact, pulls the image and
runs it by digest. A new data directory receives the artifact's mods and `trees/`, the
commit's `server/config` (checked against `server/config-snapshot.sha256`) and
the data packs named with `--datapack`. The world is fresh, with online mode
and an enforced, empty whitelist. No ports are published and no mod-download
variables are set. Containers are named `uz-staging-*`, labelled
`unimatrix-zero.staging=true`, use `--userns=keep-id`, an SELinux-private volume
and a memory limit of heap plus 2 GiB, and are removed afterwards. Required
checks for the first boot and a restart: server ready, `mc-health` (retried
every 5 seconds, up to 7 tries, since a new world can refuse status pings for
about 2 seconds after "Done"), console via `rcon-cli`, mods directory and `trees/` unchanged,
and clean stop with world save. The first
boot must also list every staged mod in `/neoforge mods` and every data pack in
`/datapack list`. A final restart with `--network=none` is informational. The
mods check covers top-level JARs only. At first boot LuckPerms creates
`config/luckperms/`, holding its database and downloaded libraries. A world
preset can be ignored without an error: check the End's
`land_biomes_size` (448) in the new world's `level.dat`. Distant Horizons checks Modrinth for updates but does
not install them on a dedicated server. Results go to `boot-report.json`, with
`online.log` and `offline.log`. The `java21` tag is mutable: the report records
the digest, and `--image REPOSITORY@sha256:…` repeats a test exactly. Spock's
memory suits `--heap 3G`; production uses 8G. Delete boot-test directories when
finished. These commands never touch production.

### Restore drill

`boot-test --restore-archive ARCHIVE` boots a backup of the server data
directory instead of the artifact, such as the nightly
`itzg-minecraft-server.tar.zst` from Picard ([OPERATIONS](OPERATIONS.md#92-backups-picard)).
It checks the archive against `ARCHIVE.sha256` in `sha256sum` format (compute it
on Picard), extracts it with path checks into the new work directory, and uses
the shallowest directory holding `server.properties` as the data directory.
Compression is detected; zstd needs Python 3.14 or later. It requires
`level.dat` and, when LuckPerms is installed, its H2 database in
`config/luckperms/`. It compares the restored top-level JARs, `trees/` and data
packs with the artifact manifest; these checks are informational, and a difference
means production differs from that release. Restored JARs must be unchanged after
boot, and NeoForge must load every restored mod ID. `--join-port PORT --join-wait
SECONDS` publishes the game port on `127.0.0.1` only and holds the first boot
open, so the maintainer can join from a matching client and check their
inventory. The report counts joins without recording names.

```bash
python3 scripts/server/staging.py boot-test --accept-eula --heap 3G \
    --image "docker.io/itzg/minecraft-server@$DIGEST" \
    --artifact "$S/artifacts/${SHA:0:12}" --restore-archive "$ARCHIVE" \
    --workdir "$S/restore-tests/$(date +%Y%m%d-%H%M%S)" \
    --join-port 25599 --join-wait 600
```

A production archive holds private data: player data, whitelist, ops and RCON
settings. Keep it and the work directory outside Git, and delete the restored
`data/` after the drill. In the 2026-12-14 self-test, a hot archive of a staging
server (production image, 445 MiB) restored, booted, restarted and restarted
offline with every check passing, and its JARs matched the manifest. That
archive was a `tar.gz` taken with saving paused by a script since replaced by
the Appdata Backup plugin. On the same day a production archive from that plugin
(members stored under `mnt/user/appdata/minecraft/`) passed the drill, including
a join. Both were Fabric servers. On
2026-12-17 an archive of a 4.3.0 staging server, packed like the plugin's, passed
on NeoForge, and so did a production archive of 4.3.0, without a join.

## Change gate

Inspect full scoped diff, check duplicate metadata, exact dependency and side compatibility, provider/license and file integrity. Run `git diff --check`; update canonical docs and task evidence. For documentation-only changes, run `packwiz refresh` and verify pack.toml/index.toml and mods are unchanged. For managed changes inspect index changes and test installer against immutable revision, then launch and join only a compatible approved environment. For world-affecting changes, stage a separate world copy with backup/restore proof. Independent reviews are optional; release approval follows PROJECT policy. When server artifacts or staging tooling change, run the staging tests, `stage` and `boot-test`.
