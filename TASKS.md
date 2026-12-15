# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-016 — Follow up the v2.0.0 release

Status: Proposed | Priority: High | Risk: Medium | Depends on: T-011

Scope: from the [T-011 limits](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world): confirm the first nightly backup on the direct pool path includes Minecraft and shows a clean save; add the client-side check (dependencies, version ranges, `breaks`) to the staging tooling; capture the new mods' server configuration in `server/config/`; check whether Nullscape still shapes the End and keep or drop it; collect play-testing feedback for balance fixes; decide on a recipe viewer; remove the leftover `DistantHorizons.sqlite.corrupt` and the mixed `mods-v1.0.0` folder on Picard.

## T-017 — Add the remaining Macaw's mods

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: add the two Macaw's mods the pack lacks. Macaw's Holidays (Modrinth `rH20L2Lp`, by the Macaw's author) adds seasonal decorations and requires only Fabric API. Macaw's Biomes O' Plenty (`Tanquv9C`, by Samlegamer, a different author) makes Macaw's blocks in Biomes O' Plenty woods; it requires Biomes O' Plenty, TerraBlender and GlitchCore, already in the pack, and AddonsLib (`cl5ec0Qm`), which is new. On 2026-12-14 Modrinth listed 26.3 Fabric releases of both (Holidays 1.1.3, Macaw's Biomes O' Plenty 26.3-1.6); exact versions, sides, licenses and AddonsLib's own dependencies are not yet resolved. Decide whether to add the optional Macaw's Square Roofs RP resource pack. Release as v2.1.0 on the existing world, following [RELEASE](docs/RELEASE.md): stage and boot-test, check client dependencies, check the new blocks in game on a restored copy of production, deploy in a maintenance window after a verified backup, then move the stable selector. On approval, add the mods to the Building row of the [expansion scope](PROJECT.md#expansion-scope).

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.
