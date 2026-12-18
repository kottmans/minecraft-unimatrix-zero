# Active tasks

Unfinished work only. See [completed tasks](COMPLETED_TASKS.md) for historical evidence. Owner is Maintainer / assigned capability role unless stated otherwise. Sequence by dependencies; scope changes require approval. Establish exact review base before implementation; no implied permission to publish or modify production.

## T-016 — Follow up the v2.0.0 release

Status: Proposed | Priority: High | Risk: Medium | Depends on: T-011

Scope: from the [T-011 limits](COMPLETED_TASKS.md#t-011--release-the-expanded-pack-on-a-fresh-world): add the client-side check (dependencies, version ranges, `breaks`) to the staging tooling; capture the new mods' server configuration in `server/config/`; check whether Nullscape still shapes the End and keep or drop it; collect play-testing feedback for balance fixes; take a `/tick query` reading with players online to judge Lithium (T-017); confirm with a non-op account that teleporting from Xaero's map is refused (T-019); remove the leftover `DistantHorizons.sqlite.corrupt` and the mixed `mods-v1.0.0` folder on Picard.

## T-026 — List the server in new players' games

Status: Built on 2026-12-16, to be checked with the first import of the 4.0.0 zip (maintainer) | Priority: Medium | Risk: Low | Depends on: —

Scope: on first launch, Unimatrix Zero should already be in the Multiplayer list, so a new player only clicks Join. Today each player adds `mc.unimatrixzero.world` by hand: the Prism package deliberately carries no server list ([release procedure](docs/RELEASE.md), player package), so this reverses that choice and must update that note and the README's joining steps.

Options: (1) put `servers.dat` in the Prism package zip, which reaches only new downloads of the zip; (2) ship it through the pack as a preserved file (installed only when missing), like the BetterEnd and Cinematic Interactions defaults, which reaches every install without a server list and never overwrites a player's own list; this needs `staging.py` to accept a preserved root file besides `config/`; (3) a client mod that adds a default server, which is more than a data file needs. Option 2 is the likely choice. `servers.dat` is uncompressed NBT: generate it from the name and the public address (already in the README) with a small standard-library script, and decide whether to pre-accept the server resource-pack prompt (`acceptTextures`). Verify with a headless install that the file appears when missing and that an existing list is kept. Not to be published until the maintainer allows publishing again.

Built: option 1. The zip carries a `servers.dat` made by `scripts/client/package_instance.py`, so updates never touch a player's list. It reaches new instances only, which 4.0.0 needs anyway. `acceptTextures` is left out, so Minecraft asks if the server ever offers a resource pack.

## T-030 — Move to Minecraft 1.21.1 on NeoForge

Status: Released as 4.0.0 on 2026-12-16; open until another player has installed the zip and joined | Priority: High | Risk: High | Depends on: —

Scope: [DEC-015](PROJECT.md#dec-015--minecraft-1211-on-neoforge): rebuild the pack for Minecraft 1.21.1 and NeoForge 21.1.268 as version 4.0.0 on a new world. The 26.3 selector stays frozen at `9cde509`. The 26.3 test files, containers and Prism instances on Spock were deleted at the maintainer's request.

Mods: of the 182 entries in `a553e7e`, 157 have a 1.21.1 NeoForge build. BetterEnd (New Dawn), Farmer's Delight, My Nether's Delight, Beautify, ModernFix and the accessory slots (Curios) change to their NeoForge counterparts. Dropped: Wilder Wild, Village Quest, RpgDifficulty, Nameplate, DragonLoot, Biome Strongholds, World Alive, 3D Maps, Wet Sand and Ripple. Added at the maintainer's request: Vanilla Backport (with Platform), MCA: Quests, When Dungeons Arise, its Seven Seas add-on, Sky Whale Ship, Sunken Spires and Jacaranda 1.2.0 (beta, used without its companion Punchy). Players can switch off any mod (DEC-014). Added on 2026-12-16 at the maintainer's request: Shippy Ships, Moog's Mineshafts Reimagined, Moog's Bountiful Structures, Ember's Castles And Keeps, Streams Reflowing, Scorched, Iron's Spells 'n Spellbooks, L_Ender's Cataclysm, Cataclysm: Spellbooks, Archaion, Gliders, ATi Structures and Towers of the Wild Modded, with their libraries.

Converted: launcher template, player package, staging tool (NeoForge metadata, `/neoforge mods`), world generation and skill tree data packs, server settings. New: `unimatrix-fixes` repairs 11 Beautify loot tables written in a pre-1.21 format. WorldWeaver ignores other world types unless `force_default_world_preset` is `false`.

Evidence, 2026-12-15 on Spock: 51 offline tests pass. `stage` verified 160 server JARs (138 both, 22 server only). The boot test (image tag `java21`, 4 GB heap, `unimatrix:spaced`, all three data packs) started, restarted and restarted offline with every check passing: 210 mod files loaded, the skill trees loaded without errors, the End's biome sizes are 448, and Beautify's loot errors are gone. Structures from the four added structure mods generate. Remaining log errors are minor: BCLib's level check on a new world and four advancements whose parents are missing. The player package builds identically twice from one commit.

Evidence, 2026-12-16: production runs 180 server JARs on a new world, and the maintainer joined and played without a crash or lag warning. The player package, unpacked into an empty directory, installed 173 mods and the resource pack from the internet; all 174 hashes matched.

Remaining: an import of the package into Prism by another player, Windows included; frame rates; the skill trees in play; and what is [not checked yet](docs/KNOWN_ISSUES.md#not-checked-yet). Later: capture other server settings worth changing, and consider geographic difficulty (REQ-004) now that RpgDifficulty is gone.

## T-036 — Other findings of the 4.2.0 review

Status: Proposed | Priority: Medium | Risk: Medium | Depends on: T-035

Scope: what the [review](reviews/2026-12-16-4.2.0.md) found and T-035 leaves out. Nothing is decided.

- Launcher (H4, M1): check the installed mods after the updater has run, and stop the start when one is missing or wrong, without undoing a player's own choices; pass `--bootstrap-no-update`, so the updater stays at the version we packed. Players may need a new launcher package.
- Staging (M2): check the players' mods and versions as well, not only the server's.
- Village zones (M3): `scripts/server/village_zones.py` sets 9 chunks where 12 of Dungeons and Taverns' structure sets had 10 (the review's count). Only new land would change.
- Web copy (L1): the GitHub Pages copy of the pack is incomplete and unused; repair or retire it.
- Settings: `maxTreeHardness` and `axeDamageMode` are changed in production's `config/dynamictrees-server.toml` but not captured in `server/config/`, so test servers and a rebuilt server use the mod's defaults.

## T-037 — Jewelry and more food

Status: Committed to `main`, not released (2026-12-17) | Priority: Medium | Risk: Medium | Depends on: —

Scope (maintainer, 2026-12-17): add Jewelry (RPG Series), Rustic Delight, Farmer's Cutting for Biomes O' Plenty and BetterEnd, Brewin' And Chewin', Farmer's Knives, Ocean's, Crate, Barbeque's, Fruits, Storage and Display Delight, Gazebos (RPG Series), Dungeon Difficulty, Farmer's Spell 'n Spell Book and Improved Mobs with TenshiLib, Traveler's Titles with YUNG's API (players only) and Traveler's Backpack. Difficulty: Improved Mobs for the whole world (each player's own level, averaged when together) plus Dungeon Difficulty for places; the maintainer chose this over Apotheosis's World Tiers for now (2026-12-17). Dungeon Difficulty covers 195 modded Overworld structures and 49 in the Nether and the End; the Nether and the End are one level easier than its defaults, and each extra player online adds half its default (10% health, 5% damage) (maintainer, 2026-12-17). Mythic Upgrades was looked at as a swap for Jewelry; the maintainer kept Jewelry, which is made for the RPG Series, and keeps Mythic Upgrades as a possible swap later (T-031) (2026-12-17). Nothing else changes. Corpse, Just Enough Items, Jade and AppleSkin were built in as well, and taken out the same day because the maintainer does not want them.

Sides: the two Farmer's Cutting add-ons hold only recipes and Gazebos only village buildings, so `server`; the other ten `both`, and players need them to join. The launcher texts of four mods they need were extended.

Evidence, 2026-12-17 on Spock, for the first 12 mods, without Gazebos: 66 offline tests pass. `stage` verified 205 server JARs (174 both, 31 server only), exactly the 12 new ones compared with 4.3.0. The boot test (production's image digest, 4 GB heap, `unimatrix:spaced`, all data packs) passed on a new world, and so did a world made by 4.3.0 and then started with the new mods. New errors: recipes of Farmer's Knives for mods we do not have, and two of More Delight for meals it lacks ([known](docs/KNOWN_ISSUES.md#harmless-log-messages)). The game reached its title screen three times on a hidden screen without errors from the new mods (without Distant Horizons). Jewelry's gem ore, Jeweler's Kit, rings and necklaces worked in the real game, in an earlier build that also had the four removed mods.

Open: Dynamic Trees removes 13 of Fruits Delight's 17 fruits from new land (none in 705 chunks; lemons do grow), because they use Minecraft's tree type. `feature_canceller_exclusions.json` in `unimatrix-fixes` lists them in Dynamic Trees' own tag for exceptions; its test was stopped, so it is not known to work.

Not tested: Gazebos, a join over the network, several players, a copy of the production world, Jewelry's shops in villages, and memory and frame rate in play.

Remaining: version number, commit, test with a copy of a production backup, and release. Balance: rings and necklaces add 4 to 15% damage or spell power each, on top of the skill trees (T-031).

## T-031 — Magic skill tree and balanced boosts

Status: Planned for the update after T-037 (maintainer, 2026-12-17: rework all the skill trees then; Apotheosis is out) | Priority: Medium | Risk: Medium | Depends on: T-030

Goal: casters progress as fighters do, with Iron's Spells 'n Spellbooks and the RPG Series treated alike. Maintainer's wishes so far: maxed-out trees give every fighting style a similar boost, about 45% overall; our own trees rather than premade ones are under discussion; players could specialize in one magic system or the other. Nothing is decided or built, and building needs a new approval.

Proposed design:

- A 13th tree, Magic, earning points by casting spells from either system. An early fork locks one of two paths: Spellbooks (Iron's: fire, ice, holy, ender; mana, mana regeneration, cooldowns) or Runes (RPG Series: fire, frost, healing, arcane; casting speed, critical spells).
- About 45% in the chosen path and 29% in the other. The 29% is today's magic damage from Crafting and Alchemy, which works for both systems.
- The same slow pace as the other trees: about 70 to 90 hours.

Today's totals for a player with every point: melee 28% plus sword 36%, axe 46%, trident 47% or mace 33%; ranged 27% plus 15% arrow speed; magic 29%. Critical hits add 7% chance and 28% damage. To reach 45%, swords, axes, tridents and maces go down and ranged goes up. First find out how the mods combine these boosts: whether general and weapon damage add or multiply, and whether Iron's and Spell Power's own stats multiply with Pufferfish's.

Checked in the mod code on 2026-12-17, not yet in game:

- Pufferfish counts each hit as exactly one of magic, ranged or melee. Sword, axe, trident and mace bonuses follow the main-hand item and apply to every hit, spells included. Spell Engine builds every RPG Series melee weapon as a sword, so the axe and mace bonuses reach only vanilla and a few modded axes and maces.
- Magic damage and resistance cover Iron's spells and RPG Series arcane, fire, frost and healing spells; RPG warrior, rogue and archer abilities are physical. Critical Strike covers melee and arrows, not spells. Pet damage does not reach Iron's summons.
- Doing nothing today: 19 evasion skills (a multiplier on a stat that starts at 0), 16 sweeping skills (Better Combat turns vanilla sweeping off), 84 luck skills outside Fishing (only fishing and a few chests use luck) and any speed skill on dynamic trees (Dynamic Felling uses only the axe's tier and Efficiency). No spell in the pack uses RPG Series soul, air, water, earth, blood, nature, shadow, holy or unholy power, or Iron's Hydro or Occult power.
- Overlaps: healing (Pufferfish, Iron's Lib, Spell Engine), fall damage (Pufferfish and two vanilla stats), experience (Pufferfish and Iron's Lib).
- Besides stats, the RPG Series Skill Tree lets our trees give a stat only while a weapon type is held, or give an RPG Series spell.
- Battle Correction (global player damage settings per damage type) was looked at and not added; a fallback if one fighting style stays too strong because of gear.

Building blocks:

- Iron's casts: [Pufferfish's Unofficial Additions](https://modrinth.com/mod/pufferfishs-unofficial-additions) (MIT, server only, 2.2.8 for 1.21.1) adds the experience source `pufferfish_unofficial_additions:spell_casting` with mana cost, rarity, level and school. It fires on every tick of a continuous spell.
- RPG Series casts: `puffish_skills:criterion` with the trigger `spell_engine:spell_cast`.
- Stats: `irons_spellbooks:` `max_mana`, `mana_regen`, `cooldown_reduction`, `cast_time_reduction` and `<school>_spell_power`; `spell_power:` `fire`, `frost`, `arcane`, `healing` and its haste and critical stats.
- The RPG Series already has its own class tree (Skill Tree, at most 13 points), which mostly changes spells and adds about 1% per stat skill. Iron's has nothing similar.

Looked at and not chosen:

- [Iron's Magic Trees Bridge](https://www.curseforge.com/minecraft/mc-mods/irons-magic-trees-bridge): made for its author's modpack. It has no trees, gives experience only to that pack's two trees, and blocks some fire spells until they are unlocked there.
- [Iron's Spells 'n Spellbooks Dynamic Skill Trees](https://modrinth.com/mod/irons-spells-n-spellbooks-dynamic-skill-trees) (MIT): four finished trees for Iron's only, with up to 44% spell power plus 20% for a main school, on top of our own boosts.
- [Pufferfish's Skills: Iron's Spellbooks Compat](https://www.curseforge.com/minecraft/mc-mods/irons-spellbooks-x-pufferfishs-skills): can lock spells behind skills or grant a spell as a skill. It could serve capstones later.

Related ideas, kept for later (maintainer, 2026-12-17):

- Recipes that swap spare runes and Iron's materials, both ways. Wanted, but balance them first: it is not known what the two are worth to each other. For reference, a Rune Crafting Altar makes 8 or 16 runes from one stone and one reagent.
- RPG Series robes giving Iron's power, which may be too strong.
- Apotheosis (World Tiers, affix gear, gems): out for the skill tree rework (maintainer, 2026-12-17); if it comes back later, then as a replacement for Improved Mobs, not on top of it. Overlaps: Jewelry's gems and sockets, Enchanting Infuser, Silkier Touch, armour formula, Iron's gear needs an add-on.
- Mythic Upgrades (5.1.1 for 1.21.1 NeoForge; needs Cloth Config, which we have): a possible later swap for Jewelry (maintainer, 2026-12-17). It adds eight gem ores, gear sets above netherite with set effects, crystal geodes, nine potions and new cave biomes in the Overworld and the End. Five of its gems share names with Jewelry's (Ruby, Topaz, Citrine, Jade, Sapphire), so run one or the other. Its caves are added by changing the Overworld's and the End's biome sources: test them with WorldWeaver, Terralith and BetterEnd on a new world and a copy of production first.
- Farmer's Spell 'n Spell Book (added in T-037) brings a new Iron's school, Gluttony, and meals that restore mana: include it in the balance of the rework (maintainer, 2026-12-17).
- Spell Power's enchantments also strengthening Iron's spells, which works against specializing.
- One shared mana bar, which would need a custom mod.

The shared loot (runes from Iron's wizards, Iron's scrolls in other mods' dungeons) is built in T-037. No existing mod that links the two systems was found on Modrinth or CurseForge on 2026-12-17.

## T-021 — Client display issues

Status: Proposed (logged 2026-12-14) | Priority: Low | Risk: Low | Depends on: T-017, T-019

Scope: find and fix the causes behind the workarounds in the [known issues](docs/KNOWN_ISSUES.md#problems-in-the-game); until then the workarounds stand, and nothing is changed in the pack.

- Nameplate 1.2.0's health bar draws as a missing texture (magenta and black) above mobs, including through blocks because of its "Show Nameplate If Obstructed" option. It draws `nameplate:textures/icons.png`, which is in its JAR; the client log names no missing texture. Suspect ImmediatelyFast 1.17.2 (added in v2.1.0), which batches in-world text and icon rendering: test with its batching off, then with Nameplate's health bar off as a pack default for new installs.
- BetterEnd's custom End sky draws stars over terrain; turning the sky off removes it (maintainer, 2026-12-14). From 3.0.0 the pack ships `config/betterend/client.json` with `custom_sky` false, preserved (installed only if missing; a headless test showed it installed when absent and a player's later change kept). To get the sky back for everyone, test Distant Horizons rendering off in the End; if that fixes it, `minecraft:the_end` in DH's ignored dimensions could become the default instead. Solas Shader, which a player uses (T-013), may replace the sky.
- Distant Horizons draws the End's floating islands as walls and sheets: cave culling treats areas without sky light below Y 60 as caves. Cave culling off and vertical quality High fixed the shapes in game.

## T-018 — Audit libraries no mod requires

Status: Proposed | Priority: Low | Risk: Low | Depends on: T-017

Scope: Better Lib (`better_lib`) and YetAnotherConfigLib (`yet_another_config_lib_v3`) have been in the pack since the baseline capture (`c7a9c22`). On 2026-12-14 no mod in v2.1.0 listed either one: neither the Modrinth metadata of the pinned versions nor any `fabric.mod.json` (`depends`, `recommends` or `suggests`) named them. Find out whether anything uses them, for example for settings screens or at runtime without declaring it. Remove them in a later minor release only if nothing does, after a boot test and a client launch, and update the [mod list](docs/MODS.md). Update, 2026-12-15: Particle Interactions (T-022) builds its settings screen with YetAnotherConfigLib when it is present (14 classes use it; it does not declare it), so YACL is now used and stays; Do a Barrel Roll (T-023) also suggests it for its settings screen.
