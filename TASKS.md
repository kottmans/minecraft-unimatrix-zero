# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-006 — Resolve pack hostname HTTPS

Status: Blocked (external DNS validation at last check) | Priority: Medium | Risk: Medium

Scope: [OPERATIONS](docs/OPERATIONS.md#44-pack-https-troubleshooting). Retest GitHub health and certificate, resolve NXDOMAIN diagnostic without disrupting game delegation; require successful TLS verification and enforce HTTPS, or retire the hostname. Does not gate T-009 or stable cutover ([DEC-008](PROJECT.md#dec-008--release-gating-and-fabric-launcher-pin)). No insecure bypass.

## T-016 — Follow up the v2.0.0 release

Status: Proposed | Priority: High | Risk: Medium | Depends on: T-011

Scope: from the [T-011 limits](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world): confirm the first nightly backup on the direct pool path includes Minecraft and shows a clean save; add the client-side check (dependencies, version ranges, `breaks`) to the staging tooling; capture the new mods' server configuration in `server/config/`; check whether Nullscape still shapes the End and keep or drop it; collect play-testing feedback for balance fixes; decide on a recipe viewer; remove the leftover `DistantHorizons.sqlite.corrupt` and the mixed `mods-v1.0.0` folder on Picard.

## T-012 — Design profession skill trees

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: peaceful profession progression using Pufferfish; validate XP triggers, caps, overlaps, multiplayer persistence and balance. Document design and test evidence; no mandatory classes.

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.
