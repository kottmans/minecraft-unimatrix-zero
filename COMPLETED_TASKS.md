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
