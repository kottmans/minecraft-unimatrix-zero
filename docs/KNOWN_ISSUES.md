# Unimatrix Zero — Known issues

Every problem we know about in pack version 4.4.0 (Minecraft 1.21.1 on NeoForge).
Last checked: 2026-12-17.

**Keeping this list:** add a problem when it is found, with a number that is never
reused, and say what is proven and what is only suspected. When it is solved, move
it to [Fixed](#fixed) with what solved it. Settings we change on purpose are in the
[mod list](MODS.md#settings-we-change); larger work is in the [tasks](../TASKS.md).

**Contents:** [Problems in the game](#problems-in-the-game) ·
[Missing features](#missing-features) · [Not checked yet](#not-checked-yet) ·
[Harmless log messages](#harmless-log-messages) · [Fixed](#fixed)

## Problems in the game

| # | What you notice | Cause | What to do |
|---|---|---|---|
| 1 | One key does several things | Mods choose the same default keys. The worst clashes are solved for new instances; the rest are listed under [keys that are still shared](KEYBINDINGS.md#keys-that-are-still-shared) | Change them under **Options → Controls → Key Binds**. An instance made before 2026-12-16 still has all clashes |
| 2 | Low frame rate with shaders on a laptop: about 35 on average, with dips to 15 | Shaders. Measured on 2026-12-15, before the mods added on 2026-12-16 | Shader preset **Low**, or shaders off. In the launcher, switch off visual mods you don't need |
| 3 | The game does not start after you switch off a mod | Another mod needs it | Read the error screen, or the text beside the mod under **Optional mods...**, and switch it back on |
| 4 | In the End, stars and the sky are drawn over the terrain | BetterEnd's custom End sky; a clash with Distant Horizons is suspected (T-021) | Off by default. To check: **Mods → BetterEnd → Config**, **Custom Sky** off |
| 5 | In the End, distant islands look like walls or flat sheets | Distant Horizons treats the sunless End as underground (T-021) | **Mods → Distant Horizons → Config → Advanced options → Graphics**: under **Culling** turn **Cave Culling** off; under **Quality** set **Vertical Quality** to **High** |
| 6 | With the Alacrity resource pack, some bushes, shrubs, hanging signs and hay look wrong | 16 models of version 39 use a format that 1.21.1 cannot read | Alacrity is a personal extra that we don't support. An older version may fit better; not tried |
| 7 | Macaw's framed windows show no rain, snow or frost | Weather Glass only supports full glass blocks and panes | None; mosaic and one-way glass do work |
| 8 | Distant Horizons warns about a "G1 garbage collector" at the start | Advice only: it cost about 1% of the time when measured | Ignore it, or set `showGarbageCollectorWarning = false` in `config/DistantHorizons.toml` |
| 9 | A villager in a mineshaft dies in a wall | Seen once on a test server: Moog's mineshafts spawn villagers in tight spots | None |
| 22 | A large building hangs over a slope or valley | Many mods measure the ground at one spot. Solved for the four largest of When Dungeons Arise, in newly created land only. Two palaces built with the fix still had 1% and 5% of their base more than 10 blocks up | Tell us which building and where; others can get the same ground check |
| 23 | Two buildings stand in each other | Mods don't know where other mods build. Solved for villages, in newly created land only; small scenery of Moog's mods, and the birch, jungle and swamp villages of Dungeons and Taverns, can still overlap with others | Tell us which and where. The mod Structurify prevents all overlaps, but fills the memory together with Distant Horizons ([report](https://github.com/Faboslav/structurify/issues/98)); look again when that is solved |
| 24 | A double chest in a building turns into two gold chests | Intended: Lootr gives every player their own loot and does not support double chests. Gold means you have not opened it yet | Open both, each has its own loot. Chests you place yourself stay double |
| 25 | The game is slow on a laptop with 8 GB of memory and Intel graphics | The game needs about 6.7 GB with everything on; setting 6144 MB is too much for such a laptop | Set 4096 MB and switch off shaders, Distant Horizons and the moving foliage. A Light package that does this is prepared, not published |
| 26 | With Alacrity, leaves look like a few flat planes; with the normal look they are fine | Not a fault of the pack. Alacrity builds a leaf block from 4 to 10 large flat planes. Suspected: Interactive Foliage, which redraws leaves, cannot handle them. More Culling is ruled out, and the `dynamictrees` errors in the log are harmless | Switch off **wavingLeaves** in Interactive Foliage, or the whole mod; you can still join. Or use a small add-on pack that turns leaves into normal blocks with Alacrity's textures; not tried in the game yet |
| 27 | The goat horn or the Warden's heart does nothing in an Ancient City | The Sift and the Otherside share one frame. The horn claims it at once with an invisible portal, even before the melody is played | Use another city, or [close the open portal](MODS.md#the-otherside) |
| 30 | Many bee nests on trees near flowers | Dynamic Trees gives a tree a small chance of a nest each time it grows ([report](https://github.com/DynamicTreesTeam/DynamicTrees/issues/1202)) | None yet; we can switch nests on dynamic trees off |
| 31 | Dead trees have a few withered leaves | Our own fix for a crash, see [settings](MODS.md#settings-we-change) | None |
| 32 | Pines of Biomes O' Plenty grow oddly, and birch branches can show holes where they meet | Faults in Dynamic Trees and its add-on ([pines](https://github.com/DynamicTreesTeam/DynamicTrees-BOP/issues/142), [birches](https://github.com/DynamicTreesTeam/DynamicTrees/issues/1206)) | Wait for an update |
| 36 | The game starts although the mod update before it failed | The updater's error window offers to go on without the failed files or without the update. Found in a review of its code, not tried (T-036) | Don't choose **Continue** or **Ignore update**. Cancel the launch and start again |
| 34 | Woodcutting skills that raise axe speed do nothing on dynamic trees | Dynamic Felling sets its own pace and only counts the axe, Efficiency, sharpness and Haste | None yet; Feller works, because it gives Haste. Regular logs are not affected |
| 37 | Meals from Rustic, Ocean's, Barbeque's and Fruits Delight, Brewin' And Chewin' and Farmer's Spell 'n Spell Book earn no points in the Cooking tree | The tree lists each meal by name, and these are not on it yet | None yet; to be done with the rework of the skill trees (T-031) |

## Missing features

Parts of mods that do not work in these versions.

| # | What is missing | Cause | Status |
|---|---|---|---|
| 11 | Some MCA: Quests features that depend on the size of buildings | MCA: Quests 1.7.1 looks for something MCA Reborn 7.8.4 no longer has, and disables them | Open; needs an update of MCA: Quests |
| 12 | Maps from wandering traders (Dungeons and Taverns) | The mod calls a function it does not include | Cannot be fixed by us; the stub is off |
| 13 | 11 items of Cataclysm: Spellbooks, such as the Murasama, and one archaeology find | The items are not in version 1.1.15, a beta | Wait for an update; the recipes are off |
| 14 | Two rooms of Archaion's Ancient Keep | Their files are empty in version 1.4.5 | Wait for an update; the rest of the keep is built |

## Not checked yet

| # | What | Why it might be a problem |
|---|---|---|
| 16 | The trusted players' extra commands | They were set up for a permissions mod that has no NeoForge version |
| 17 | Frame rate and looks of Streams Reflowing, Iron's Spells, L_Ender's Cataclysm, Archaion and Shippy Ships | Only tested on a server, which draws nothing |
| 18 | Shippy Ships with MCA villagers as crew, and with wood from other mods | The mod's page says other woods need an extra data pack |
| 19 | Oases from Scorched | They should appear in deserts but were not seen in the land generated for tests |
| 20 | How close together buildings feel | Thinned out on 2026-12-16; still about one in every 150 blocks in the busiest area measured |
| 21 | The Philosopher skill with Iron's Spells | The damage types are recognised; not tried with a real kill |
| 28 | Going through The Sift's portal and back with Deeper and Darker installed | On a test server the portal opened, but the stand-in player could not travel through it |
| 29 | Frame rate and looks of Deeper and Darker, its Spellbooks and Resonant Synthesis | Only tested on a server, which draws nothing |
| 33 | Dynamic Trees in the game: frame rate, looks, and felling a dead tree next to a living one | Only tested on a server, which draws nothing |
| 35 | Dynamic Felling: two players chopping one tree, trunks wider than one block, sharpening, and how a swing looks to others | Tried in the game by one player on normal trees only; there it works with Better Combat |
| 38 | The mods new in 4.4.0 in the game: frame rate and memory beside Distant Horizons, Traveler's Titles, and the backpack and horse keys | Tested on servers and up to the title screen only |
| 39 | Improved Mobs and Dungeon Difficulty with several players online | Tested on a server without players; the average level and the boost for each extra player need real players |

## Harmless log messages

You can ignore these in the server's log.

| Message | Cause |
|---|---|
| `Attempted to load class net/minecraft/client/Minecraft for invalid dist DEDICATED_SERVER` | Shield API looks for a part only players have |
| `Error loading class` and `@Mixin target ... was not found` | Mods check for other mods that we do not have |
| `Failed fixing Level-Data` (BCLib) | Only when a new world is first created |
| `Block-attached entity at invalid position` | Paintings and item frames in generated buildings |
| `Ignoring unknown attribute 'forge:...'` | Old data on creatures in Ember's buildings |
| `No starting jigsaw archaion:arena_mainhall found` | One of two starting pieces cannot start a keep, so that attempt is skipped |
| `Couldn't find template pool reference` | A building has no piece for one of its ends |
| `Error whilst loading type "Species" with name "dtbop:aspen"` | Dynamic Trees for Biomes O' Plenty does not link one of two aspen saplings to its dynamic tree |
| `Parsing error loading recipe farmersknives:...` and `Failed to parse resource conditions ... farmersknives:...` (50 lines) | Farmer's Knives has recipes for ten mods that we do not have; our five knives are not affected |
| `Parsing error loading recipe brewinandchewin:hamburger_with_cheese` and `toast_with_cheese` | More Delight has recipes for two meals that it does not add itself |
| `Parsing error loading recipe botanypots:farmers_spell/...` (4 lines) | Farmer's Spell 'n Spell Book has recipes for Botany Pots, which we do not have |
| `Couldn't get patreon file` (TenshiLib) | TenshiLib fetches its author's supporter list from GitHub at every start; on a server without internet access it fails |
| `Error during default entity config for EntityType ... cataclysm...` (Improved Mobs, 44 lines) | Improved Mobs cannot read Cataclysm's monsters or Traveler's Backpack's placed backpack and leaves them unchanged |
| `Can't keep up!` while exploring | New land is being created; a problem only if it continues |

## Fixed

| Fixed on | Problem | Solution |
|---|---|---|
| 2026-12-16 | Buildings of other mods stood in villages | They keep 9 chunks away; see 23 for what remains |
| 2026-12-16 | The Shiraz Palace hung in the air (63% of its base more than 10 blocks up) | Ground check in the `unimatrix-fixes` data pack; see 22 for other buildings |
| 2026-12-16 | "Invalid player data" when joining the server | LuckPerms 5.4.150 instead of 5.4.140 ([details](DEVELOPMENT.md#luckperms-on-1211)). A player has joined the live server since (was 15) |
| 2026-12-16 | Tavern quest villagers did not offer their maps | [Link between Dungeons and Taverns and MCA Reborn](MODS.md#links-between-mods) |
| 2026-12-16 | Bastion chests had no My Nether's Delight loot (was 10) | `unimatrix-fixes` data pack: its loot files use a name that our Farmer's Delight no longer reads |
| 2026-12-16 | Two When Dungeons Arise advancements could not be earned | `unimatrix-fixes` data pack |
| 2026-12-16 | Ember's Desert Tower and Villager Keep never appeared | `unimatrix-fixes` data pack |
| 2026-12-16 | Scorched's features were missing from deserts and badlands | [Link between Terralith and Scorched](MODS.md#links-between-mods) |
| 2026-12-16 | Mineshafts ran into each other, and small buildings crowded the land | Lower frequencies in `moogs_structures.json` |
| 2026-12-15 | Beautify's trellises, hanging pots and lamp jars dropped nothing | `unimatrix-fixes` data pack |
