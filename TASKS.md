# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-006 — Resolve pack hostname HTTPS

Status: Blocked (external DNS validation at last check) | Priority: Medium | Risk: Medium

Scope: [OPERATIONS](docs/OPERATIONS.md#44-pack-https-troubleshooting). Retest GitHub health and certificate, resolve NXDOMAIN diagnostic without disrupting game delegation; require successful TLS verification and enforce HTTPS, or retire the hostname. Does not gate T-009 or stable cutover ([DEC-008](PROJECT.md#dec-008--release-gating-and-fabric-launcher-pin)). No insecure bypass.

## T-008 — Verify backup and restore

Status: Ready (approved 2026-12-14) | Priority: High | Risk: Critical | Depends on: T-004

Scope: [OPERATIONS](docs/OPERATIONS.md#9-backups-deployment-and-disaster-recovery). Establish private backup destination, schedule, retention, world/config/permissions coverage (production's LuckPerms H2 database is in `mods/luckperms/`), and a successful isolated restore with inventory and join checks. Verify free space and recoverability; no production overwrite. Record evidence privately where sensitive.

## T-014 — Pin the Fabric launcher in production

Status: Ready | Priority: High | Risk: Medium | Depends on: a verified T-008 backup

Scope: [DEC-008](PROJECT.md#dec-008--release-gating-and-fabric-launcher-pin). In an announced maintenance window after a verified backup (it can share T-008's first backup window), add `FABRIC_LAUNCHER_VERSION=1.1.2` to the Unraid container template; Apply recreates and restarts the container. Keep the data mapping and other settings. Unraid typically pulls the image tag on Apply, so either set Repository to the current digest (`itzg/minecraft-server@sha256:024db339…`) or knowingly accept the newer `java25` build `sha256:e02611ec…`; both passed staging with the pin. Verify the log reports the launcher already available, then health, LuckPerms and a join with a matching client, and record the result in [OPERATIONS](docs/OPERATIONS.md#22-docker-template). Rollback: restore the previous template values and restart.

## T-009 — Release reproducible baseline

Status: Proposed | Priority: High | Risk: High | Depends on: T-005, T-007, T-008, T-014

Scope: versioned release, player installation package, deployment and rollback procedures. Deploy from a T-007 staging artifact following the [rollback plan](docs/OPERATIONS.md#95-server-artifact-pins-and-rollback-plan); record the deployed image digest and keep the DEC-008 launcher pin. Verify server and client exact baseline, publish only with maintainer approval; coordinate stable selector and server readiness, smoke test LAN/public join, document actual procedure in docs/RELEASE.md and changelog. No expansion mods.

## T-010 — Audit Create Fly removal

Status: Proposed | Priority: High | Risk: Critical | Depends on: T-008, T-009

Scope: audit dependencies and existing world content. Verify a copied world loads and persists with no unacceptable loss; obtain explicit approval before live removal. Exclude Copycats+; retain production if migration unsafe.

## T-011 — Stage approved RPG expansion

Status: Proposed | Priority: High | Risk: High | Depends on: T-009, T-010

Scope: [expansion scope](PROJECT.md#expansion-scope). Plan batches and allocate narrower task IDs before execution; verify exact 26.3 Fabric support, dependencies, licenses, world generation, combat/XP, quests/family, permissions, multiplayer and performance on staging. Keep unapproved candidates excluded. No live update until release gate.

## T-012 — Design profession skill trees

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: peaceful profession progression using Pufferfish; validate XP triggers, caps, overlaps, multiplayer persistence and balance. Document design and test evidence; no mandatory classes.

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.
