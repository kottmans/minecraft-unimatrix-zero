# Development

Owner: Implementer / Maintainer. Update when verified development commands or validation procedures change. See [project policy](../PROJECT.md) and [active tasks](../TASKS.md) before modifying the pack.

## Environment and branches

Use Git, authenticated GitHub CLI, Packwiz CLI, Python 3 (3.11+ for tomllib) and Prism Launcher. Production runtime pins and the stable/development Prism setup are in [operations](OPERATIONS.md). Use one checkout on `develop` for normal work; `main` publishes stable content. Isolated test branch `test/packwiz-sync` contains historical synchronization experiments; do not merge it. Create another branch only for an approved isolation need. Never point experimental changes at the production world.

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

This command is an example, not an instruction to upgrade the stable baseline. The baseline remains 21.0.1. Do not add a separate slug when using ID flags; version ID alone also failed in the tested CLI. Packwiz created `mods/modmenu.pw.toml` instead of replacing imported `mods/mod-menu.pw.toml`. After verifying new metadata (same project ID, expected version, side, URL/hash), the test replaced the original canonical filename:

```bash
# Only after confirming both paths refer to the same intended project:
mv mods/modmenu.pw.toml mods/mod-menu.pw.toml
packwiz refresh
git diff --stat
git diff -- mods/ pack.toml index.toml
```

Never blindly overwrite a different project's metadata. Check for duplicates by provider project ID, not just filename, including unexpected dependencies. Baseline has 81 entries (79 client, 78 server). Counts change only with approved scope. A useful Modrinth duplicate check:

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

This checks only Modrinth project IDs, not internal Fabric mod IDs or other providers. Verify those separately when introduced.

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

Check actual JARs, not menu buttons; verify SHA-512 against approved metadata, side counts and absence of old duplicates. Preserve an actual copy of options.txt before a test, compare after standalone install, then after game launch to distinguish game changes. Use disposable markers in personal directories for bounded preservation checks; real modded world migration requires a separate copied-world test. Rollback to exact previous approved revision and recheck hashes and files. Restore development hook to `develop` after isolated testing. Historical results are in [T-003](../COMPLETED_TASKS.md#t-003--verify-client-synchronization).

## Change gate

Inspect full scoped diff, check duplicate metadata, exact dependency and side compatibility, provider/license and file integrity. Run `git diff --check`; update canonical docs and task evidence. For documentation-only changes, run `packwiz refresh` and verify pack.toml/index.toml and mods are unchanged. For managed changes inspect index changes and test installer against immutable revision, then launch and join only a compatible approved environment. For world-affecting changes, stage a separate world copy with backup/restore proof. Independent reviews are optional; release approval follows PROJECT policy. Production selector, server deployment tooling and formal releases remain to be implemented; do not treat these development commands as a live deployment procedure.
