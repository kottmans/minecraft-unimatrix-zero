"""Capstone abilities: the server functions behind the skill trees' capstones.

A capstone with an ability adds the player tag `unimatrix.<name>` (a Pufferfish's
Skills reward, removed again when the skill is reset). Functions here act on
tagged players: a fast loop twice a second, a slow loop every five seconds, one
each minute, and advancement triggers for events such as a kill or a meal.
Effects are short and renewed, so death or milk only interrupts them.
Abilities that are plain stats live in `trees.py` and need nothing here.
"""

from __future__ import annotations

TAG = "unimatrix."
HERE = "unimatrix:capstones/"


def effect(name: str, seconds: int, level: int = 1, who: str = "@s") -> str:
    name = name if ":" in name else f"minecraft:{name}"
    return f"effect give {who} {name} {seconds} {level - 1} true"


def tagged(name: str, scores: str = "") -> str:
    return f"@a[tag={TAG}{name}" + (f",scores={{{scores}}}" if scores else "") + "]"


def while_(name: str, condition: str, *commands: str, scores: str = "") -> list[str]:
    start = f"execute as {tagged(name, scores)} at @s {condition}".rstrip()
    return [f"{start} run {c}" for c in commands]


def holding(tag: str) -> str:
    return f"if items entity @s weapon.mainhand {tag}"


def when(predicate: str) -> str:
    return f"if predicate {HERE}{predicate}"


HOE_FORTUNE = "attribute @s puffish_attributes:fortune modifier"

# Twice a second.
FAST = [
    f"schedule function {HERE}fast 10t replace",
    "scoreboard players remove @a[scores={um.undying=1..}] um.undying 1",
    "scoreboard players remove @a[scores={um.void=1..}] um.void 1",
    *while_("undying", "unless score @s um.undying matches 1..", f"function {HERE}undying", scores="um.health=1..6"),
    *while_("berserker", "", effect("strength", 2), scores="um.health=1..10"),
    *while_("feast", "", effect("haste", 2), scores="um.food=18.."),
    *while_("sea_king", when("in_water"), effect("dolphins_grace", 2)),
    *while_("merfolk", when("in_water"), effect("water_breathing", 3)),
    *while_("leviathan", when("in_water"), effect("resistance", 2)),
    *while_("tunneller", f"{when('underground')} {holding('#minecraft:pickaxes')}", effect("haste", 2)),
    *while_("feller", holding("#minecraft:axes"), effect("haste", 2)),
    *while_("excavator", holding("#minecraft:shovels"), effect("haste", 2)),
    *while_("canopy_runner", when("gliding"), effect("slow_falling", 1)),
    *while_("phantom", when("sneaking"), effect("invisibility", 2)),
    *while_("globetrotter", when("open_sky_by_day"), effect("speed", 2)),
    f"execute as {tagged('cavalier')} on vehicle run {effect('speed', 2)}",
    *while_("conqueror", "if dimension minecraft:the_nether", effect("resistance", 2)),
    *while_("conqueror", "if dimension minecraft:the_end", effect("resistance", 2)),
    *while_("starfarer", f"if dimension minecraft:the_end {when('in_the_void')} unless score @s um.void matches 1..",
            f"function {HERE}starfarer"),
    *while_("evergreen", "", "effect clear @s minecraft:poison", "effect clear @s minecraft:hunger"),
    *while_("ironblood", "", "effect clear @s minecraft:wither", "effect clear @s minecraft:weakness"),
    # Fortune only while a hoe is in hand; taken off as soon as it is not.
    f"execute as @a unless entity @s[tag={TAG}master_farmer] run {HOE_FORTUNE} remove unimatrix:hoe",
    *while_("master_farmer", f"unless items entity @s weapon.mainhand #minecraft:hoes", f"{HOE_FORTUNE} remove unimatrix:hoe"),
    *while_("master_farmer", holding("#minecraft:hoes"), f"{HOE_FORTUNE} add unimatrix:hoe 1 add_value"),
]
# Every five seconds. Night vision lasts longer than the loop, or it would flicker.
SLOW = [
    f"schedule function {HERE}slow 100t replace",
    *while_("spelunker", when("dark_cave"), effect("night_vision", 18)),
    *while_("beastmaster", "", effect("regeneration", 6, who="@e[type=#unimatrix:pets,distance=..16]")),
]
MINUTE = [
    f"schedule function {HERE}minute 1200t replace",
    *while_("master_smith", holding("*[minecraft:damage~{damage:{min:1}}]"),
            f"item modify entity @s weapon.mainhand {HERE}mend"),
]


def if_tag(name: str, *commands: str, extra: str = "") -> list[str]:
    return [" ".join(f"execute if entity @s[tag={TAG}{name}] {extra} run {c}".split()) for c in commands]


# Advancement trigger, its conditions, and what each capstone does when it fires.
EVENTS: dict[str, tuple[str, dict, list[str]]] = {
    "kill": ("minecraft:player_killed_entity", {},
             if_tag("assassin", effect("critical_strike:chance", 5, 2))
             + if_tag("lumber_lord", effect("absorption", 10), extra=holding("#minecraft:axes"))),
    "kill_with_projectile": ("minecraft:player_killed_entity",
                             {"killing_blow": {"tags": [{"id": "#minecraft:is_projectile", "expected": True}]}},
                             if_tag("deadeye", effect("speed", 4, 2))),
    "kill_with_magic": ("minecraft:player_killed_entity",
                        {"killing_blow": {"tags": [{"id": "#unimatrix:magic", "expected": True}]}},
                        if_tag("philosopher", effect("regeneration", 3, 2))),
    "consume": ("minecraft:consume_item", {},
                if_tag("head_chef", effect("absorption", 30))
                + if_tag("glutton", effect("regeneration", 4))
                + if_tag("banquet", effect("regeneration", 5, who="@a[distance=..8]"))),
    "drink_potion": ("minecraft:consume_item", {"item": {"items": "minecraft:potion", "predicates": {
                        "minecraft:potion_contents": "#minecraft:tradeable"}}},
                     if_tag("apothecary", effect("instant_health", 1))),
    "fish": ("minecraft:fishing_rod_hooked", {"item": {"count": {"min": 1}}},
             if_tag("master_angler", "loot give @s loot minecraft:gameplay/fishing/treasure", extra=when("one_in_ten"))),
    "enchant": ("minecraft:enchanted_item", {}, if_tag("archivist", "experience add @s 1 levels")),
    # The game starts the parents' wait after this trigger, so act a moment later.
    "breed": ("minecraft:bred_animals", {},
              if_tag("rancher", f"tag @s add {TAG}bred", f"schedule function {HERE}bred 5t replace")),
}

OTHER = {
    "load": [
        "scoreboard objectives add um.health health", "scoreboard objectives add um.food food",
        "scoreboard objectives add um.undying dummy", "scoreboard objectives add um.void dummy",
        "scoreboard objectives add um.age dummy",
        f"schedule function {HERE}fast 10t replace", f"schedule function {HERE}slow 100t replace",
        f"schedule function {HERE}minute 1200t replace"],
    "undying": [effect("regeneration", 6, 3), effect("absorption", 10), "scoreboard players set @s um.undying 240",
                "playsound minecraft:item.totem.use player @s ~ ~ ~ 0.4"],
    "starfarer": [effect("levitation", 4, 31), effect("slow_falling", 20), "scoreboard players set @s um.void 600"],
    "bred": [f"execute as @a[tag={TAG}bred] at @s as @e[type=!minecraft:player,distance=..10] run function {HERE}tend",
             f"tag @a remove {TAG}bred"],
    "tend": ["scoreboard players set @s um.age 0", "execute store result score @s um.age run data get entity @s Age",
             "execute if score @s um.age matches 3001.. run data modify entity @s Age set value 3000",
             "execute if score @s um.age matches ..-12001 run data modify entity @s Age set value -12000"],
}


def me(**predicate) -> dict:
    return {"condition": "minecraft:entity_properties", "entity": "this", "predicate": predicate}


PREDICATES = {
    "in_water": me(flags={"is_in_water": True}),
    "sneaking": me(flags={"is_sneaking": True}),
    "gliding": me(flags={"is_sneaking": True, "is_on_ground": False}),
    "underground": me(location={"can_see_sky": False, "position": {"y": {"max": 40}}}),
    "dark_cave": me(location={"can_see_sky": False, "light": {"light": {"max": 7}}, "position": {"y": {"max": 55}}}),
    "open_sky_by_day": {"condition": "minecraft:all_of", "terms": [
        me(location={"can_see_sky": True, "dimension": "minecraft:overworld"}),
        {"condition": "minecraft:time_check", "period": 24000, "value": {"min": 0, "max": 12500}}]},
    "in_the_void": me(location={"position": {"y": {"max": -10}}}),
    "one_in_ten": {"condition": "minecraft:random_chance", "chance": 0.1},
}
MEND = {"function": "minecraft:set_damage", "damage": 0.002, "add": True}
PETS = [f"minecraft:{n}" for n in ("wolf", "cat", "parrot", "horse", "donkey", "mule", "camel", "llama", "trader_llama",
                                   "skeleton_horse", "zombie_horse", "nautilus")]


# Mods label magic damage differently: Spell Power (RPG Series) uses the first tag, Iron's Spells and potions the
# second, and Ace's Spell Utils (Cataclysm: Spellbooks) only tags of its own.
MAGIC = ["#c:is_magic", "#neoforge:is_magic",
         *(f"#aces_spell_utils:{n}_magic" for n in ("hydro", "ritual", "technomancy"))]


def files() -> dict[str, object]:
    """Paths under `data/` mapped to JSON data or lists of commands."""
    out: dict[str, object] = {"minecraft/tags/function/load.json": {"values": [f"{HERE}load"]},
                              "unimatrix/tags/entity_type/pets.json": {"values": [{"id": p, "required": False} for p in PETS]},
                              "unimatrix/tags/damage_type/magic.json": {"values": [{"id": m, "required": False} for m in MAGIC]},
                              "unimatrix/item_modifier/capstones/mend.json": MEND}
    for name, lines in {"fast": FAST, "slow": SLOW, "minute": MINUTE, **OTHER}.items():
        out[f"unimatrix/function/capstones/{name}.mcfunction"] = lines
    for name, (trigger, conditions, lines) in EVENTS.items():
        criterion = {"trigger": trigger, **({"conditions": conditions} if conditions else {})}
        out[f"unimatrix/advancement/capstones/{name}.json"] = {
            "criteria": {"event": criterion}, "rewards": {"function": f"{HERE}on_{name}"}}
        out[f"unimatrix/function/capstones/on_{name}.mcfunction"] = [
            f"advancement revoke @s only {HERE}{name}", *lines]
    for name, data in PREDICATES.items():
        out[f"unimatrix/predicate/capstones/{name}.json"] = data
    return out


def used_tags() -> set[str]:
    import re
    text = "\n".join(line for value in files().values() if isinstance(value, list) for line in value)
    return set(re.findall(r"tag=unimatrix\.(\w+)", text)) - {"bred"}
