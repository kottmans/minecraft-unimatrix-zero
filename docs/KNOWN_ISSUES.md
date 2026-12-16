# Unimatrix Zero — Known issues

Every problem we know about in pack version 4.0.0 (Minecraft 1.21.1 on NeoForge).
Last checked: 2026-12-16.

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
| 1 | One key does several things, see [key clashes](#key-clashes) | Mods choose the same default keys | Change them under **Options → Controls → Key Binds** |
| 2 | Low frame rate with shaders on a laptop: about 35 on average, with dips to 15 | Shaders. Measured on 2026-12-15, before the mods added on 2026-12-16 | Shader preset **Low**, or shaders off. In the launcher, switch off visual mods you don't need |
| 3 | The game does not start after you switch off a mod | Another mod needs it | Read the error screen, or the text beside the mod under **Optional mods...**, and switch it back on |
| 4 | In the End, stars and the sky are drawn over the terrain | BetterEnd's custom End sky; a clash with Distant Horizons is suspected (T-021) | Off by default. To check: **Mods → BetterEnd → Config**, **Custom Sky** off |
| 5 | In the End, distant islands look like walls or flat sheets | Distant Horizons treats the sunless End as underground (T-021) | **Mods → Distant Horizons → Config → Advanced options → Graphics**: under **Culling** turn **Cave Culling** off; under **Quality** set **Vertical Quality** to **High** |
| 6 | With the Alacrity resource pack, some bushes, hanging signs and other blocks look wrong | Version 39 uses models that 1.21.1 cannot read (T-013) | An older Alacrity may fit better; not tried |
| 7 | Macaw's framed windows show no rain, snow or frost | Weather Glass only supports full glass blocks and panes | None; mosaic and one-way glass do work |
| 8 | Distant Horizons warns about a "G1 garbage collector" at the start | Advice only: it cost about 1% of the time when measured | Ignore it, or set `showGarbageCollectorWarning = false` in `config/DistantHorizons.toml` |
| 9 | A villager in a mineshaft dies in a wall | Seen once on a test server: Moog's mineshafts spawn villagers in tight spots | None |

### Key clashes

Read from a player's settings with every mod on its default keys:

| Key | Used by |
|---|---|
| **V** | Iron's Spells (cast), two Cataclysm gear abilities, Icy's Better Horses (gear), Shippy Ships |
| **R** | Combat Roll (dodge), Iron's Spells (spell wheel), Icy's Better Horses (menu) |
| **Left Alt** | Spell Engine, Iron's Spells (scroll spells), Icy's Better Horses (cart), Cinematic Interactions (look) |
| **Y, Z, U, B** | Xaero's maps, with Cataclysm (Y), MCA (U) and Icy's Better Horses (Z, B) |
| **G, H, J, C, P, E** | Curios and horses (G), Cinematic Interactions and horses (H), MCA: Quests and Jacaranda (J), Cataclysm and the creative toolbar (C), horses with the social screen (P) and the inventory (E) |

New players start with the shader keys moved: **F7** turns shaders on and off, **F8**
reloads them, and **K** only opens the skill trees. Whatever a player changes later
is kept. In an instance made before 2026-12-16, change them by hand: shaders still
share K and R there.

Do a Barrel Roll sharing W, A and D is normal: it only uses them while flying.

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
| 15 | Joining the live server since LuckPerms was replaced | Works on a small test server; nobody has joined the real one yet |
| 16 | The trusted players' extra commands | They were set up for a permissions mod that has no NeoForge version |
| 17 | Frame rate and looks of Streams Reflowing, Iron's Spells, L_Ender's Cataclysm, Archaion and Shippy Ships | Only tested on a server, which draws nothing |
| 18 | Shippy Ships with MCA villagers as crew, and with wood from other mods | The mod's page says other woods need an extra data pack |
| 19 | Oases from Scorched | They should appear in deserts but were not seen in the land generated for tests |
| 20 | How close together buildings feel | Thinned out on 2026-12-16; still about one in every 150 blocks in the busiest area measured |
| 21 | The Philosopher skill with Iron's Spells | The damage types are recognised; not tried with a real kill |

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
| `Can't keep up!` while exploring | New land is being created; a problem only if it continues |

## Fixed

| Fixed on | Problem | Solution |
|---|---|---|
| 2026-12-16 | "Invalid player data" when joining the server | LuckPerms 5.4.150 instead of 5.4.140 ([details](DEVELOPMENT.md#luckperms-on-1211)); see 15 |
| 2026-12-16 | Tavern quest villagers did not offer their maps | [Link between Dungeons and Taverns and MCA Reborn](MODS.md#links-between-mods) |
| 2026-12-16 | Bastion chests had no My Nether's Delight loot (was 10) | `unimatrix-fixes` data pack: its loot files use a name that our Farmer's Delight no longer reads |
| 2026-12-16 | Two When Dungeons Arise advancements could not be earned | `unimatrix-fixes` data pack |
| 2026-12-16 | Ember's Desert Tower and Villager Keep never appeared | `unimatrix-fixes` data pack |
| 2026-12-16 | Scorched's features were missing from deserts and badlands | [Link between Terralith and Scorched](MODS.md#links-between-mods) |
| 2026-12-16 | Mineshafts ran into each other, and small buildings crowded the land | Lower frequencies in `moogs_structures.json` |
| 2026-12-15 | Beautify's trellises, hanging pots and lamp jars dropped nothing | `unimatrix-fixes` data pack |
