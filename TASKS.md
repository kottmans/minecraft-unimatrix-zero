# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-016 — Follow up the v2.0.0 release

Status: Proposed | Priority: High | Risk: Medium | Depends on: T-011

Scope: from the [T-011 limits](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world): confirm the first nightly backup on the direct pool path includes Minecraft and shows a clean save; add the client-side check (dependencies, version ranges, `breaks`) to the staging tooling; capture the new mods' server configuration in `server/config/`; check whether Nullscape still shapes the End and keep or drop it; collect play-testing feedback for balance fixes; decide on a recipe viewer; take a `/tick query` reading with players online to judge Lithium (T-017); confirm with a non-op account that teleporting from Xaero's map is refused (T-019); remove the leftover `DistantHorizons.sqlite.corrupt` and the mixed `mods-v1.0.0` folder on Picard.

## T-018 — Audit libraries no mod requires

Status: Proposed | Priority: Low | Risk: Low | Depends on: T-017

Scope: Better Lib (`better_lib`) and YetAnotherConfigLib (`yet_another_config_lib_v3`) have been in the pack since the baseline capture (`c7a9c22`). On 2026-12-14 no mod in v2.1.0 listed either one: neither the Modrinth metadata of the pinned versions nor any `fabric.mod.json` (`depends`, `recommends` or `suggests`) named them. Find out whether anything uses them, for example for settings screens or at runtime without declaring it. Remove them in a later minor release only if nothing does, after a boot test and a client launch, and update the [mod list](docs/MODS.md).

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.
