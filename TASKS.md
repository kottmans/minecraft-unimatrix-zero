# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-005 — Consistent release distribution

Status: In Progress | Priority: High | Risk: High (client compatibility)

Scope: [DEC-003](PROJECT.md#dec-003--dns-and-distribution-consistency), workflow, launcher and pack artifacts. Design a stable selector that fetches one immutable revision per launch, preserves previous release availability, rejects invalid manifests, handles failure safely and supports rollback. Verify all indexed files are published or resolvable, mixed-cache cases, clean install/update/rollback and that stable selection changes only with approval after server readiness. No automatic production deployment. Design recorded in [DEC-006](PROJECT.md#dec-006--immutable-release-channels-via-github-api).

Progress (2026-12-14): selector prototype, immutable downloads, development
upgrade/rollback and Prism discovery-failure launch prevention verified. Initial
permanent selectors contain baseline-equivalent commits. Remaining: publish and
verify permanent endpoints, smoke-test development hook and stable selector
against the development instance, verify indexed payload hashes and record
limitations. Keep existing stable hook pinned under T-006; no server changes.
Windows and interrupted installer behavior remain unverified; do not claim them
as passed. Release package and production rollout are T-009.

## T-006 — Resolve pack hostname HTTPS

Status: Blocked (external DNS validation at last check) | Priority: Medium | Risk: Medium

Scope: [OPERATIONS](docs/OPERATIONS.md#44-pack-https-troubleshooting). Retest GitHub health and certificate, resolve NXDOMAIN diagnostic without disrupting game delegation; require successful TLS verification and enforce HTTPS. Keep stable client pinned until T-005 and this task pass. No insecure bypass.

## T-007 — Stage server releases and validate artifacts

Status: Proposed | Priority: High | Risk: High | Depends on: T-005

Scope: scripts/server tooling and staging. Resolve exact server-side JARs, verify hashes and dependencies, test isolated startup without boot-time mod downloads. Exclude client-only artifacts; preserve private configuration. No live deployment. Record version pins and rollback plan.

## T-008 — Verify backup and restore

Status: Proposed | Priority: High | Risk: Critical | Depends on: T-004

Scope: [OPERATIONS](docs/OPERATIONS.md#9-backups-deployment-and-disaster-recovery). Establish private backup destination, schedule, retention, world/config/permissions coverage, and a successful isolated restore with inventory and join checks. Verify free space and recoverability; no production overwrite. Record evidence privately where sensitive.

## T-009 — Release reproducible baseline

Status: Proposed | Priority: High | Risk: High | Depends on: T-005, T-006, T-007, T-008

Scope: versioned release, player installation package, deployment and rollback procedures. Verify server and client exact baseline, publish only with maintainer approval; coordinate stable selector and server readiness, smoke test LAN/public join, document actual procedure in docs/RELEASE.md and changelog. No expansion mods.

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
