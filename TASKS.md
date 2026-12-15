# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-016 — Follow up the v2.0.0 release

Status: Proposed | Priority: High | Risk: Medium | Depends on: T-011

Scope: from the [T-011 limits](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world): confirm the first nightly backup on the direct pool path includes Minecraft and shows a clean save; add the client-side check (dependencies, version ranges, `breaks`) to the staging tooling; capture the new mods' server configuration in `server/config/`; check whether Nullscape still shapes the End and keep or drop it; collect play-testing feedback for balance fixes; decide on a recipe viewer; remove the leftover `DistantHorizons.sqlite.corrupt` and the mixed `mods-v1.0.0` folder on Picard.

## T-017 — Release v2.1.0: remaining Macaw's mods and performance mods

Status: In progress (scope approved 2026-12-14) | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: add the two Macaw's mods the pack lacks and five performance mods, as v2.1.0 on the existing world. Macaw's Holidays (Modrinth `rH20L2Lp`, by the Macaw's author) adds seasonal decorations. Macaw's Biomes O' Plenty (`Tanquv9C`, by Samlegamer, a different author) makes Macaw's blocks in Biomes O' Plenty woods and needs the new library AddonsLib (`cl5ec0Qm`). Lithium (`gvQqBUqZ`) optimizes server ticking; Modrinth lists it as optional on both sides, and it is installed server-only, since multiplayer clients gain little from it. FerriteCore (`uXXizFIs`) reduces memory use on both sides. ImmediatelyFast (`5ZwdcRci`), Entity Culling (`NNAgCjsB`) and Dynamic FPS (`LQ3K71Q1`) improve client rendering and are client-only. The optional Macaw's Square Roofs RP resource pack is not included unless the maintainer asks for it. Release following [RELEASE](docs/RELEASE.md): stage and boot-test, check client dependencies, and on a restored copy of production check the new blocks in game and compare `/tick query` results with and without Lithium; deploy in a maintenance window after a verified backup, then move the stable selector and confirm that a second player's existing stable client, not only the maintainer's, updates at launch and joins. This is the first rollout to another player. The maintainer waived the development-instance play-test (RELEASE step 3) for this release on 2026-12-14: the stable rollout is tested live, and pointing the stable selector back at `da4d214` is the client rollback.

Progress: pinned on 2026-12-14 from Modrinth, each JAR checked against its SHA-512: Macaw's Holidays 1.1.3 (`s54o5rUj`), Macaw's Biomes O' Plenty 26.3-1.6 (`Mtq8Tyqu`), AddonsLib 26.3-1.0 (`iKArxYbI`, no dependencies of its own), all three both sides and All Rights Reserved, downloaded from Modrinth rather than redistributed; Lithium 0.26.6 (`W9og9eYF`, LGPL-3.0), server-only; FerriteCore 9.0.0 (`d5ddUdiB`, MIT), both sides; ImmediatelyFast 1.17.2 (`T5V2fmpY`, LGPL-3.0-or-later, published 2026-12-14), Entity Culling 1.12.3 (`GhNW7PQ9`) and Dynamic FPS 3.11.11 (`czyFT0J7`, MIT), client-only. Entity Culling's tr7zw Protective License permits use without commercial advantage or payment; the pack downloads it from Modrinth and does not redistribute it. `pack.toml` is 2.1.0 with a CHANGELOG entry; 142 entries (136 client, 136 server), no duplicate projects. A static check of the `fabric.mod.json` files of both sets found every requirement and version range met and no `breaks`. Lithium requires MixinExtras 0.5.5 or later, which it does not bundle; Fabric Loader 0.20.1 provides 0.5.5, as the v2.0.0 boot log shows.

Staging: release commit `9bcd146` staged 136 server JARs (130 both, 6 server-only), every hash matching and every required mod present. The boot test on production's image digest, with launcher 1.1.2 and a 3 GB heap, passed all 16 checks: first boot, restart and offline restart, all staged mods loaded (including Lithium, FerriteCore and the Macaw's mods) and clean stops with world saves; the first boot logged no errors. Production's 131 live JARs matched the `da4d214` manifest, so the deployment adds the five new server JARs. The artifact, with its manifest and `SHA512SUMS`, is in `unimatrix-releases/9bcd146b1844/` on Picard. The maintainer waived the verified-backup gate for this release on 2026-12-14, because the new world holds nothing to preserve. The restored-copy test was not done: no backup of the current world existed yet, and `boot-test --restore-archive` boots the backup's own JARs rather than the release. Lithium's effect is measured with `/tick query` on production before and after the deployment instead. Not yet deployed.

## T-018 — Audit libraries no mod requires

Status: Proposed | Priority: Low | Risk: Low | Depends on: T-017

Scope: Better Lib (`better_lib`) and YetAnotherConfigLib (`yet_another_config_lib_v3`) have been in the pack since the baseline capture (`c7a9c22`). On 2026-12-14 no mod in v2.1.0 listed either one: neither the Modrinth metadata of the pinned versions nor any `fabric.mod.json` (`depends`, `recommends` or `suggests`) named them. Find out whether anything uses them, for example for settings screens or at runtime without declaring it. Remove them in a later minor release only if nothing does, after a boot test and a client launch, and update the [mod list](docs/MODS.md).

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.
