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

Check actual JARs, not menu buttons; verify SHA-512 against approved metadata, side counts and absence of old duplicates. Preserve an actual copy of options.txt before a test, compare after standalone install, then after game launch to distinguish game changes. Use disposable markers in personal directories for bounded preservation checks; real modded world migration requires a separate copied-world test. Rollback to exact previous approved revision and recheck hashes and files. Restore the permanent development selector hook after isolated testing. Historical results are in [T-003](../COMPLETED_TASKS.md#t-003--verify-client-synchronization).

## Release selector

The Java helper and validation test live under `launcher/release-selector/`.
Build with a JDK 21 or newer; the helper runs under Prism's Java 25 runtime.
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
Prism Java 25. Windows and reproducible installation packaging remain unverified.

Permanent selector URLs (published and verified):

- Stable: `https://api.github.com/repos/kottmans/minecraft-unimatrix-zero/contents/launcher/stable-commit.txt?ref=main`
- Development: `https://api.github.com/repos/kottmans/minecraft-unimatrix-zero/contents/launcher/development-commit.txt?ref=develop`

Permanent development pre-launch command:

```bash
"$INST_JAVA" -jar "$INST_MC_DIR/release-selector.jar" "$INST_MC_DIR" "https://api.github.com/repos/kottmans/minecraft-unimatrix-zero/contents/launcher/development-commit.txt?ref=develop"
```

Use the stable URL only when the maintainer authorizes client cutover. The helper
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

## Change gate

Inspect full scoped diff, check duplicate metadata, exact dependency and side compatibility, provider/license and file integrity. Run `git diff --check`; update canonical docs and task evidence. For documentation-only changes, run `packwiz refresh` and verify pack.toml/index.toml and mods are unchanged. For managed changes inspect index changes and test installer against immutable revision, then launch and join only a compatible approved environment. For world-affecting changes, stage a separate world copy with backup/restore proof. Independent reviews are optional; release approval follows PROJECT policy. Server deployment tooling and formal releases remain pending; do not treat these development commands as a live deployment procedure.
