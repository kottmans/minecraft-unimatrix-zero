# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-016 — Follow up the v2.0.0 release

Status: Proposed | Priority: High | Risk: Medium | Depends on: T-011

Scope: from the [T-011 limits](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world): confirm the first nightly backup on the direct pool path includes Minecraft and shows a clean save; add the client-side check (dependencies, version ranges, `breaks`) to the staging tooling; capture the new mods' server configuration in `server/config/`; check whether Nullscape still shapes the End and keep or drop it; collect play-testing feedback for balance fixes; decide on a recipe viewer; take a `/tick query` reading with players online to judge Lithium (T-017); confirm with a non-op account that teleporting from Xaero's map is refused (T-019); remove the leftover `DistantHorizons.sqlite.corrupt` and the mixed `mods-v1.0.0` folder on Picard.

## T-020 — Release v3.0.0: larger biomes and more End structures on a fresh world

Status: In progress (approved 2026-12-14) | Priority: High | Risk: Medium | Depends on: T-019

Scope: [DEC-011](PROJECT.md#dec-011--larger-biomes-and-more-end-structures-on-a-fresh-world). Also Distant Horizons in the End, where BetterEnd's floating islands render as walls and flat sheets: DH's cave culling treats everything below Y 60 without sky light as underground, and the End has no sky light. The maintainer tries cave culling off and vertical quality High in game, with the End in DH's ignored dimensions as the fallback; the pack's default for new installs follows the result, since existing players keep their own DH settings. Check why Biomes O' Plenty's server `gameplay.toml` is an empty file. Test on Spock: the staging boot test now takes `--level-type` and `--datapack`, so a test world generates as production will; it needs about 5 GB of free memory, more than Spock has while the maintainer's game runs. Deploy in a maintenance window: stop, rename `world` to `world-v2.2.0`, create `world/datapacks/unimatrix-worldgen/`, apply the two configuration files, set `LEVEL_TYPE=unimatrix:spaced`, start and check. Players clear Distant Horizons' and Xaero's map data for the server, since the address stays the same and old-world LODs and maps would otherwise show.

Progress: the datapack was generated from the 26.3 server JAR and the Terralith, Nullscape and WorldWeaver JARs, changing only the intended values: temperature −10 → −11, vegetation −9 → −10, erosion −10 → −11 (Terralith's) and continentalness −9 → −10 (vanilla); End cities spacing 26 → 15 and separation 18 → 8; preset End sizes 256 → 512 for land, void and barrens. Pack format 121, matching 26.3's data pack version and Terralith's metadata. The two configuration files start from production's current files: TerraBlender `overworld_region_size` 3 → 4 and Moog's `per_mod` `{"mes": 3.0}`; `server/config-snapshot.sha256` reproduces the existing entries exactly and adds the two. BetterEnd's `end_city_fail_chance` of 1 cancels no End cities (its mixin cancels when `nextInt(chance) != 0`). Staging tool: `--level-type` and `--datapack` added, with a required check that each datapack is enabled after the first boot; 28 offline tests pass.

First test world (2×, commit `57203ec`): the boot test on Spock with `--level-type unimatrix:spaced` passed all 16 checks, created the world with that preset ("Creating new world with World Preset unimatrix:spaced"), enabled `file/unimatrix-worldgen`, loaded 231 mods and logged no errors. Biomes O' Plenty writes an empty `gameplay.toml` on a clean server too, so the empty file on production is normal. On production, at the maintainer's request, the v2 world was deleted, the datapack and both configuration files installed (checked against the repository) and `LEVEL_TYPE` set to `unimatrix:spaced`; the server created the world with that preset and logged 54 "unsafe terrain read" errors, all from vanilla's `minecraft:sculk_patch_deep_dark`, which no mod overrides. None appeared at v2's creation or in its play, nor in the 2× boot test, which used another seed; cause unknown, generation continued. The maintainer's and the development instance's Distant Horizons and Xaero data for the server were deleted on Spock. In game, DH's cave culling off and vertical quality High fixed the wall-like island shapes, but stars still drew over terrain; turning BetterEnd's custom sky off removes that, so DH ignoring the End is to be tried next. The maintainer found 2× biomes too big and chose 1.75× for both dimensions: the noises are back to their originals, and the five density functions that sample them have `xz_scale` 0.25 / 1.75; End sizes 448.

Before the 1.75× reset the maintainer asked for nine structure mods, if they support 26.3 and do not conflict. Only Moog's Voyager Structures (Modrinth `OQAgZMH1`) has 26.3 Fabric builds: 5.2.1 (`HR51fyq3`, 2026-12-09, MIT, SHA-512 checked), server-only like Moog's other mods, requiring Moog's Structure Lib 4.1.0 or later (4.1.1 installed) and Fabric API's resource loader. It declares no `breaks` or `conflicts`, overrides no `minecraft:` files, has no replace-vanilla presets, supports data pack formats 48 to 129 and adds 116 structure sets (spacing 12 to 112, median 35). The other eight have no 26.x build (see PROJECT expansion scope). `pack.toml` is 3.0.0 with a CHANGELOG entry; 145 entries (138 client, 137 server), no duplicate projects; the static check of both sets found no new problems.

## T-021 — Client display issues

Status: Proposed (logged 2026-12-14) | Priority: Low | Risk: Low | Depends on: T-017, T-019

Scope: find and fix the causes behind the workarounds in the [mod list's known issues](docs/MODS.md#known-issues); until then the workarounds stand, and nothing is changed in the pack.

- Nameplate 1.2.0's health bar draws as a missing texture (magenta and black) above mobs, including through blocks because of its "Show Nameplate If Obstructed" option. It draws `nameplate:textures/icons.png`, which is in its JAR; the client log names no missing texture. Suspect ImmediatelyFast 1.17.2 (added in v2.1.0), which batches in-world text and icon rendering: test with its batching off, then with Nameplate's health bar off as a pack default for new installs.
- BetterEnd's custom End sky draws stars over terrain; turning the sky off removes it (maintainer, 2026-12-14). From 3.0.0 the pack ships `config/betterend/client.json` with `custom_sky` false, preserved (installed only if missing; a headless test showed it installed when absent and a player's later change kept). To get the sky back for everyone, test Distant Horizons rendering off in the End; if that fixes it, `minecraft:the_end` in DH's ignored dimensions could become the default instead. Solas Shader, which a player uses (T-013), may replace the sky.
- Distant Horizons draws the End's floating islands as walls and sheets: cave culling treats areas without sky light below Y 60 as caves. Cave culling off and vertical quality High fixed the shapes in game.



Status: Proposed | Priority: Low | Risk: Low | Depends on: T-017

Scope: Better Lib (`better_lib`) and YetAnotherConfigLib (`yet_another_config_lib_v3`) have been in the pack since the baseline capture (`c7a9c22`). On 2026-12-14 no mod in v2.1.0 listed either one: neither the Modrinth metadata of the pinned versions nor any `fabric.mod.json` (`depends`, `recommends` or `suggests`) named them. Find out whether anything uses them, for example for settings screens or at runtime without declaring it. Remove them in a later minor release only if nothing does, after a boot test and a client launch, and update the [mod list](docs/MODS.md).

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.

Note, 2026-12-14: a player uses Solas Shader 3.9 (Modrinth `EpQFjzrQ`, Iris, All Rights Reserved; lists Distant Horizons as compatible) with Alacrity 39 (`PUUpX2qq`, All Rights Reserved). Both are listed as optional extras in the [mod list](docs/MODS.md#optional-extras). Possible pack default, not approved: ship both files and enable them only for new installs (like the Distant Horizons default), since existing players keep their own options. Test Solas with Distant Horizons and with BetterEnd's custom End sky (T-020), and its cost on weaker PCs.
