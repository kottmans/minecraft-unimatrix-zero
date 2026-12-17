# Unimatrix Zero — Release Procedure

How an approved change becomes a release that the server runs and players
receive. The maintainer approves each publishing and production step. Server
details are in [OPERATIONS](OPERATIONS.md); tooling in [DEVELOPMENT](DEVELOPMENT.md).

## Versions

A release is one commit whose managed files (`pack.toml`, `index.toml`,
`mods/`) production runs and the stable selector serves. Its `pack.toml`
`version` and the Git tag `vX.Y.Z` on that commit name it.

- **Major:** Minecraft, mod loader or Java changes, or a change that resets or
  regenerates world data.
- **Minor:** mods added or removed.
- **Patch:** mod updates and configuration fixes without new content.

Never move or delete a published tag; release again instead.

## Steps

1. **Prepare on `develop`** (or directly on `main` while the maintainer asks for it). Make the approved change, run `packwiz refresh`,
   review `git diff -- pack.toml index.toml mods/`, check each new or changed
   mod's side by [choosing a side](DEVELOPMENT.md#choosing-a-side) (players get
   only what their game needs), set the new `version` in
   `pack.toml` and add a [CHANGELOG](../CHANGELOG.md) entry. When mods are
   added or removed, or a mod or world setting changes, update the
   [mod list](MODS.md) and its [settings table](MODS.md#settings-we-change).
2. **Stage and test** on Spock: `staging.py stage --previous` with the release
   production runs now, and `boot-test` with production's image digest. For changes that touch the world, also boot a copy
   of production with `--restore-archive` and check it in game.
3. **Play-test** with a local test instance fed by a loopback pack server
   ([DEVELOPMENT](DEVELOPMENT.md#local-test-instance)).
4. **Publish to `main`.** Merge `develop` into `main` so the candidate commit is
   on `main`; it is the release commit.
5. **Deploy the server** in an announced maintenance window: copy the staged
   package to Picard and run its `deploy.sh` there. It saves the world, installs
   the release, checks the server and puts the old release back if anything fails
   ([OPERATIONS §9.5](OPERATIONS.md#95-server-artifact-pins-and-rollback-plan)).
   Then read the log for new errors. Whether a player joins before step 6 is the
   maintainer's choice; without one, say in the record that no join was checked.
6. **Move players.** Once the server is ready, set `launcher/stable-1.21.1.txt`
   on `main` to the release commit, in its own commit, and merge `main` back into
   `develop`. Clients pick it up at their next launch; the GitHub API may serve
   the old value for about a minute.
7. **Tag and announce.** Create the annotated tag `vX.Y.Z` on the release commit
   and a GitHub release with the changelog entry, attaching the player package
   when it was rebuilt.
8. **Record** the deployment in [COMPLETED_TASKS](../COMPLETED_TASKS.md) and the
   production pins in OPERATIONS.

**Rollback.** `deploy.sh` goes back by itself when the new release does not start.
Later, stop the server and restore the previous JARs, `config/`, `trees/` and the
world from before the update together (OPERATIONS §9.4): starting a release can
already change the world. If players have moved, also point the stable selector
back at the previous release commit.

## Player package

Players import a Prism Launcher instance from the GitHub release. Its
pre-launch command runs the release selector against the stable channel, which
installs the approved mods with Packwiz before every launch, so one package
serves every release. Rebuild it only when Minecraft, NeoForge, the release
selector or the Packwiz pins change; players then import it as a new instance.

The zip holds `instance.cfg` (Prism defaults except the pre-launch command),
`mmc-pack.json` from `launcher/prism/`, the Packwiz bootstrap v0.0.3 and
installer v0.5.14 (MIT, pinned by SHA-256, with their licenses in
`THIRD-PARTY-NOTICES.txt`) and the release selector compiled from
`launcher/release-selector/`, the starting key bindings from
`launcher/prism/options.txt`, and a `servers.dat` that lists our server. It holds
no mods, accounts or other options. Never add `options.txt` or `servers.dat` to the
Packwiz index: an update could then replace or delete a player's own settings.

With `--light`, the same script builds `unimatrix-zero-VERSION-light-prism.zip` for
computers with 8 GB of memory and a weak graphics chip. It sets the memory to 4 GB,
adds the video settings from `launcher/prism/options-light.txt`, and carries a
`packwiz.json` in which the heaviest mods (`LIGHT_OFF` in the script) are switched
off. All mods are listed there, so the launcher does not open the list at the first
start. Same server, same updates; the player can switch everything on later.

```bash
python3 scripts/client/package_instance.py --commit "$COMMIT" \
    --output /tmp/uz-package --cache /tmp/uz-package-cache
```

The build reads its inputs from that commit, needs a JDK 21 or newer, and is
deterministic: the same commit gives the same bytes. It writes the zip, its
`.sha256` and `package-manifest.json`. Before publishing:

- **Headless check:** unpack the zip into an empty directory and run its
  pre-launch command there with `JAVA_TOOL_OPTIONS=-Djava.awt.headless=true`.
  It must select the stable commit and install exactly that commit's client
  JARs.
- **Prism check:** import the zip into Prism, launch, join the server, then
  delete the test instance.

Offline tests: `python3 -m unittest discover -s scripts/client`.
