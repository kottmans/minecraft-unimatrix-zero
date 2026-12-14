# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-006 — Resolve pack hostname HTTPS

Status: Blocked (external DNS validation at last check) | Priority: Medium | Risk: Medium

Scope: [OPERATIONS](docs/OPERATIONS.md#44-pack-https-troubleshooting). Retest GitHub health and certificate, resolve NXDOMAIN diagnostic without disrupting game delegation; require successful TLS verification and enforce HTTPS, or retire the hostname. Does not gate T-009 or stable cutover ([DEC-008](PROJECT.md#dec-008--release-gating-and-fabric-launcher-pin)). No insecure bypass.

## T-009 — Release reproducible baseline

Status: In progress (approved 2026-12-14) | Priority: High | Risk: High | Depends on: T-005, T-007, T-008, T-014

Scope: versioned release, player installation package, deployment and rollback procedures. Deploy from a T-007 staging artifact following the [rollback plan](docs/OPERATIONS.md#95-server-artifact-pins-and-rollback-plan); record the deployed image digest and keep the DEC-008 launcher pin. Verify server and client exact baseline, publish only with maintainer approval; coordinate stable selector and server readiness, smoke test LAN/public join, document actual procedure in docs/RELEASE.md and changelog. No expansion mods.

Approach (approved 2026-12-14): tag `v1.0.0` on `60ae15e`, the commit the stable selector already serves and production runs, with no selector change; a Prism instance package for players; switch the stable instance to the stable selector; LAN and public join tests.

## T-010 — Audit Create Fly removal

Status: Proposed | Priority: High | Risk: Critical | Depends on: T-008, T-009

Scope: audit dependencies and existing world content. Verify a copied world loads and persists with no unacceptable loss; obtain explicit approval before live removal. Exclude Copycats+; retain production if migration unsafe.

## T-015 — Replace Enderscape in the End

Status: Proposed | Priority: Medium | Risk: Critical | Depends on: T-008, T-009

Scope: [DEC-004](PROJECT.md#dec-004--gameplay-boundaries). Replace Enderscape with BetterEnd (with BCLib), Nullscape and Moog's End Structures. On a copy of the production world, audit Enderscape content: explored End area, builds, and Enderscape blocks and items in inventories and containers. Removal deletes its blocks and items, and already-generated End chunks keep their terrain, so new terrain meets them at seams. Decide with the maintainer whether to keep existing End chunks or regenerate the End, which loses everything there; regeneration needs explicit approval and a verified backup. Resolve exact 26.3 versions and dependencies, and which mod shapes End terrain when BetterEnd and Nullscape are combined. Remove Enderscape's captured server configuration with it. Stage, boot-test and verify the copied world before any live change.

## T-011 — Stage approved RPG expansion

Status: Proposed | Priority: High | Risk: High | Depends on: T-009, T-010

Scope: [expansion scope](PROJECT.md#expansion-scope). Plan batches and allocate narrower task IDs before execution; verify exact 26.3 Fabric support, dependencies, licenses, world generation, combat/XP, quests/family, permissions, multiplayer and performance on staging. Keep unapproved candidates excluded. No live update until release gate.

## T-012 — Design profession skill trees

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: peaceful profession progression using Pufferfish; validate XP triggers, caps, overlaps, multiplayer persistence and balance. Document design and test evidence; no mandatory classes.

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.
