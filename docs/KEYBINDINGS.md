# Unimatrix Zero — Key bindings

The keys a new player starts with in pack version 4.4.0. Change any of them under
**Options → Controls → Key Binds**: your changes stay, and updates never reset them.

**How it works:** the keys under [Keys we change](#keys-we-change) are in
[`launcher/prism/options.txt`](../launcher/prism/options.txt), which is only in the zip
that players import. All other keys are the mods' own defaults. An instance made from
an older zip keeps the keys it has.

## Keys we change

| Action | Mod | Key | Mod's default | Why | Setting |
|---|---|---|---|---|---|
| Shaders on and off | Iris | F7 | K | K opens the skill trees | `iris.keybind.toggleShaders` |
| Reload shaders | Iris | F8 | R | R is the dodge roll | `iris.keybind.reload` |
| Spell wheel | Iron's Spells | ` (left of 1) | R | R is the dodge roll | `key.irons_spellbooks.spell_wheel` |
| Weapon ability | L_Ender's Cataclysm | Z | V | V casts Iron's spells | `key.cataclysm.ability` |
| Boots ability | L_Ender's Cataclysm | X | V | V casts Iron's spells | `key.cataclysm.boots_ability` |
| Minimap settings | Xaero's Minimap | F9 | Y | Y is Cataclysm's chestplate ability | `gui.xaero_minimap_settings` |
| New waypoint | Xaero's Minimap | - | B | B is the horse's charge | `gui.xaero_new_waypoint` |
| Large minimap | Xaero's Minimap | = | Z | Z is now Cataclysm's weapon ability | `gui.xaero_enlarge_map` |
| Social screen | Minecraft | none | P | P calls your horse; the screen is also in the pause menu | `key.socialInteractions` |
| Skin library | MCA Reborn | F10 | U | U lists the waypoints | `key.mca.skin_library` |
| Jacaranda's menu | Jacaranda | F6 | J | J shows or hides the quests | `key.jacaranda.open` |
| Horse charge | Icy's Better Horses | C | B | B opens the backpack | `key.icys-better-horses.charge` |
| Helmet ability | L_Ender's Cataclysm | F4 | C | C is the horse's charge | `key.cataclysm.helmet_ability` |
| Save hotbar (creative mode) | Minecraft | none | C | C is the horse's charge | `key.saveToolbarActivator` |
| Swap tool, hose mode | Traveler's Backpack | none | Z | Z is Cataclysm's weapon ability | `key.travelersbackpack.cycle_tool` |

## All mod keys

| Group | Keys |
|---|---|
| **Fighting** | R dodge roll · V cast an Iron's spell · ` Iron's spell wheel · Left Alt with the mouse wheel: scroll through Iron's spells · Left Alt: use the hotbar instead of RPG Series spells |
| **Cataclysm gear** | Z weapon · X boots · Y chestplate · F4 helmet |
| **Character** | K skill trees · G accessories · J quests on screen · H sit · B backpack · F10 skin library |
| **Horses** | R menu · P call · G manage · V and Z gears · C charge · H rear · Left Ctrl look around · Left Alt cart · Ctrl+E rider panel |
| **Ships** | V ship control · Page Up put passengers off · Up and Down zoom |
| **Flying** | W, A and D steer with an elytra · I turns Do a Barrel Roll on and off |
| **Maps** | M world map · U waypoints · - new waypoint · = large minimap · Keypad + instant waypoint · ] world map settings · F9 minimap settings |
| **Screen** | F7 shaders on and off · F8 reload shaders · O shader menu · F6 Jacaranda |
| **Building** | N chisel |
| **Workstations** | Left Alt look around |

Many more actions have no key, such as 15 quick-cast slots for Iron's Spells, a hotbar
for RPG Series spells, and the quest log. You can give them one yourself.

## Keys that are still shared

We left these alone, because the actions should not come up at the same time. This is
judged by what they do, not tested in the game.

| Key | Shared by |
|---|---|
| R, V, Z, G, H, Left Ctrl | Horse actions with actions on foot; V also with ships |
| Left Alt | Iron's Spells, RPG Series spells, horse carts and workstations. The one to watch if you use both magic systems |
| W, A, D | Walking, and flying with an elytra |
| X | Cataclysm's boots ability, and loading a saved hotbar in creative mode |
| Left Shift | Sneaking, and longer item descriptions from The Leveling |
| B | Traveler's Backpack, and Deeper and Darker's Soul Elytra boost. In games installed from a zip older than 4.4.0, also the horse's charge: set **Toggle Horse Charge** to C yourself |
| Z | Cataclysm's weapon ability. In games installed from a zip older than 4.4.0, also Traveler's Backpack's tool swap |
| V | Deeper and Darker's Sculk Transmitter, and casting Iron's spells. Only matters while you carry a transmitter |

## Keeping this page right

When a mod with keys is added or removed, start the game once, look for new clashes in
`options.txt`, and update `launcher/prism/options.txt` and this page together.
`scripts/client/test_optional_mods.py` fails if the two do not match. Only new zips carry
a change, and existing players keep their keys.
