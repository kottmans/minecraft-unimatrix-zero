# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-016 — Follow up the v2.0.0 release

Status: Proposed | Priority: High | Risk: Medium | Depends on: T-011

Scope: from the [T-011 limits](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world): confirm the first nightly backup on the direct pool path includes Minecraft and shows a clean save; add the client-side check (dependencies, version ranges, `breaks`) to the staging tooling; capture the new mods' server configuration in `server/config/`; check whether Nullscape still shapes the End and keep or drop it; collect play-testing feedback for balance fixes; decide on a recipe viewer; take a `/tick query` reading with players online to judge Lithium (T-017); confirm with a non-op account that teleporting from Xaero's map is refused (T-019); remove the leftover `DistantHorizons.sqlite.corrupt` and the mixed `mods-v1.0.0` folder on Picard.

## T-020 — Release v3.0.0: larger biomes and more End structures on a fresh world

Status: In progress (approved 2026-12-14) | Priority: High | Risk: Medium | Depends on: T-019

Scope: [DEC-011](PROJECT.md#dec-011--larger-biomes-and-more-end-structures-on-a-fresh-world). Also Distant Horizons in the End, where BetterEnd's floating islands render as walls and flat sheets: DH's cave culling treats everything below Y 60 without sky light as underground, and the End has no sky light. The maintainer tries cave culling off and vertical quality High in game, with the End in DH's ignored dimensions as the fallback; the pack's default for new installs follows the result, since existing players keep their own DH settings. Check why Biomes O' Plenty's server `gameplay.toml` is an empty file. Test on Spock: the staging boot test now takes `--level-type` and `--datapack`, so a test world generates as production will; it needs about 5 GB of free memory, more than Spock has while the maintainer's game runs. Deploy in a maintenance window: stop, rename `world` to `world-v2.2.0`, create `world/datapacks/unimatrix-worldgen/`, apply the two configuration files, set `LEVEL_TYPE=unimatrix:spaced`, start and check. Players clear Distant Horizons' and Xaero's map data for the server, since the address stays the same and old-world LODs and maps would otherwise show.

Progress: the datapack was generated from the 26.3 server JAR and the Terralith, Nullscape and WorldWeaver JARs, changing only the intended values: temperature −10 → −11, vegetation −9 → −10, erosion −10 → −11 (Terralith's) and continentalness −9 → −10 (vanilla); End cities spacing 26 → 15 and separation 18 → 8; preset End sizes 256 → 512 for land, void and barrens. Pack format 121, matching 26.3's data pack version and Terralith's metadata. The two configuration files start from production's current files: TerraBlender `overworld_region_size` 3 → 4 and Moog's `per_mod` `{"mes": 3.0}`; `server/config-snapshot.sha256` reproduces the existing entries exactly and adds the two. BetterEnd's `end_city_fail_chance` of 1 cancels no End cities (its mixin cancels when `nextInt(chance) != 0`). Staging tool: `--level-type` and `--datapack` added, with a required check that each datapack is enabled after the first boot; 28 offline tests pass. Not yet committed, staged or tested.

## T-018 — Audit libraries no mod requires

Status: Proposed | Priority: Low | Risk: Low | Depends on: T-017

Scope: Better Lib (`better_lib`) and YetAnotherConfigLib (`yet_another_config_lib_v3`) have been in the pack since the baseline capture (`c7a9c22`). On 2026-12-14 no mod in v2.1.0 listed either one: neither the Modrinth metadata of the pinned versions nor any `fabric.mod.json` (`depends`, `recommends` or `suggests`) named them. Find out whether anything uses them, for example for settings screens or at runtime without declaring it. Remove them in a later minor release only if nothing does, after a boot test and a client launch, and update the [mod list](docs/MODS.md).

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.
