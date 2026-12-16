# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-016 — Follow up the v2.0.0 release

Status: Proposed | Priority: High | Risk: Medium | Depends on: T-011

Scope: from the [T-011 limits](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world): confirm the first nightly backup on the direct pool path includes Minecraft and shows a clean save; add the client-side check (dependencies, version ranges, `breaks`) to the staging tooling; capture the new mods' server configuration in `server/config/`; check whether Nullscape still shapes the End and keep or drop it; collect play-testing feedback for balance fixes; decide on a recipe viewer; take a `/tick query` reading with players online to judge Lithium (T-017); confirm with a non-op account that teleporting from Xaero's map is refused (T-019); remove the leftover `DistantHorizons.sqlite.corrupt` and the mixed `mods-v1.0.0` folder on Picard.

## T-026 — List the server in new players' games

Status: Proposed (requested by the maintainer 2026-12-15) | Priority: Medium | Risk: Low | Depends on: —

Scope: on first launch, Unimatrix Zero should already be in the Multiplayer list, so a new player only clicks Join. Today each player adds `mc.unimatrixzero.world` by hand: the Prism package deliberately carries no server list ([release procedure](docs/RELEASE.md), player package), so this reverses that choice and must update that note and the README's joining steps.

Options: (1) put `servers.dat` in the Prism package zip, which reaches only new downloads of the zip; (2) ship it through the pack as a preserved file (installed only when missing), like the BetterEnd and Cinematic Interactions defaults, which reaches every install without a server list and never overwrites a player's own list; this needs `staging.py` to accept a preserved root file besides `config/`; (3) a client mod that adds a default server, which is more than a data file needs. Option 2 is the likely choice. `servers.dat` is uncompressed NBT: generate it from the name and the public address (already in the README) with a small standard-library script, and decide whether to pre-accept the server resource-pack prompt (`acceptTextures`). Verify with a headless install that the file appears when missing and that an existing list is kept. Not to be published until the maintainer allows publishing again.

## T-030 — Move to Minecraft 1.21.1 on NeoForge

Status: In progress (maintainer, 2026-12-15) | Priority: High | Risk: High | Depends on: —

Scope: [DEC-015](PROJECT.md#dec-015--minecraft-1211-on-neoforge): rebuild the pack for Minecraft 1.21.1 and NeoForge 21.1.268 as version 4.0.0 on a new world. The 26.3 release `a553e7e` is pushed but not deployed; the live server and the stable selector stay on 26.3 (`9cde509`) until 4.0.0 is ready. The 26.3 test files, containers and Prism instances on Spock were deleted at the maintainer's request.

Mods: of the 182 entries in `a553e7e`, 157 have a 1.21.1 NeoForge build. BetterEnd (New Dawn), Farmer's Delight, My Nether's Delight, Beautify, ModernFix and the accessory slots (Curios) change to their NeoForge counterparts. Dropped: Wilder Wild, Village Quest, RpgDifficulty, Nameplate, DragonLoot, Biome Strongholds, World Alive, 3D Maps, Wet Sand and Ripple. Added at the maintainer's request: Vanilla Backport (with Platform), MCA: Quests, When Dungeons Arise, its Seven Seas add-on, Sky Whale Ship, Sunken Spires and Jacaranda 1.2.0 (beta, used without its companion Punchy). Eight players-only extras are optional (DEC-014).

Converted: launcher template, player package, staging tool (NeoForge metadata, `/neoforge mods`), world generation and skill tree data packs, server settings. New: `unimatrix-fixes` repairs 11 Beautify loot tables written in a pre-1.21 format. WorldWeaver ignores other world types unless `force_default_world_preset` is `false`.

Evidence, 2026-12-15 on Spock: 51 offline tests pass. `stage` verified 160 server JARs (138 both, 22 server only). The boot test (image tag `java21`, 4 GB heap, `unimatrix:spaced`, all three data packs) started, restarted and restarted offline with every check passing: 210 mod files loaded, the skill trees loaded without errors, the End's biome sizes are 448, and Beautify's loot errors are gone. Structures from the four added structure mods generate. Remaining log errors are minor: BCLib's level check on a new world and four advancements whose parents are missing. The player package builds identically twice from one commit; it has not been imported into Prism, and the game has not been started.

Remaining: start the game, measure frame rates and try the skill trees with a real player; build and test the player package; production steps ([OPERATIONS](docs/OPERATIONS.md#96-moving-production-to-400)); create `launcher/stable-1.21.1.txt`; release. Later: capture other server settings worth changing, and consider geographic difficulty (REQ-004) now that RpgDifficulty is gone.

## T-021 — Client display issues

Status: Proposed (logged 2026-12-14) | Priority: Low | Risk: Low | Depends on: T-017, T-019

Scope: find and fix the causes behind the workarounds in the [mod list's known issues](docs/MODS.md#known-issues); until then the workarounds stand, and nothing is changed in the pack.

- Nameplate 1.2.0's health bar draws as a missing texture (magenta and black) above mobs, including through blocks because of its "Show Nameplate If Obstructed" option. It draws `nameplate:textures/icons.png`, which is in its JAR; the client log names no missing texture. Suspect ImmediatelyFast 1.17.2 (added in v2.1.0), which batches in-world text and icon rendering: test with its batching off, then with Nameplate's health bar off as a pack default for new installs.
- BetterEnd's custom End sky draws stars over terrain; turning the sky off removes it (maintainer, 2026-12-14). From 3.0.0 the pack ships `config/betterend/client.json` with `custom_sky` false, preserved (installed only if missing; a headless test showed it installed when absent and a player's later change kept). To get the sky back for everyone, test Distant Horizons rendering off in the End; if that fixes it, `minecraft:the_end` in DH's ignored dimensions could become the default instead. Solas Shader, which a player uses (T-013), may replace the sky.
- Distant Horizons draws the End's floating islands as walls and sheets: cave culling treats areas without sky light below Y 60 as caves. Cave culling off and vertical quality High fixed the shapes in game.

## T-018 — Audit libraries no mod requires

Status: Proposed | Priority: Low | Risk: Low | Depends on: T-017

Scope: Better Lib (`better_lib`) and YetAnotherConfigLib (`yet_another_config_lib_v3`) have been in the pack since the baseline capture (`c7a9c22`). On 2026-12-14 no mod in v2.1.0 listed either one: neither the Modrinth metadata of the pinned versions nor any `fabric.mod.json` (`depends`, `recommends` or `suggests`) named them. Find out whether anything uses them, for example for settings screens or at runtime without declaring it. Remove them in a later minor release only if nothing does, after a boot test and a client launch, and update the [mod list](docs/MODS.md). Update, 2026-12-15: Particle Interactions (T-022) builds its settings screen with YetAnotherConfigLib when it is present (14 classes use it; it does not declare it), so YACL is now used and stays; Do a Barrel Roll (T-023) also suggests it for its settings screen.

## T-013 — Alacrity compatibility

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-011

Scope: audit approved mod visual gaps, prioritize model overrides/reuse and licensed assets, test resource-pack ordering, shapes/rendering and Distant Horizons. No unlicensed redistribution.

Note, 2026-12-14: a player uses Solas Shader 3.9 (Modrinth `EpQFjzrQ`, Iris, All Rights Reserved; lists Distant Horizons as compatible) with Alacrity 39 (`PUUpX2qq`, All Rights Reserved). Both are listed as optional extras in the [mod list](docs/MODS.md#optional-extras). Possible pack default, not approved: ship both files and enable them only for new installs (like the Distant Horizons default), since existing players keep their own options. Test Solas with Distant Horizons and with BetterEnd's custom End sky (T-020), and its cost on weaker PCs.
