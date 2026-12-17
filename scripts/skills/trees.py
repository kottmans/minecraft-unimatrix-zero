"""Skill tree designs for `build_skill_trees.py`: stats, limits, sources and trees.

`LIMITS` caps every stat over all trees together, for a player who has every
point and always picks that stat. The build fails if a design goes above it.
Stats above 100% (such as knockback resistance) come from one capstone that
grants an immunity; only one capstone can be taken in each tree.
"""

from __future__ import annotations

from build_skill_trees import Bonus, Branch, Node, Tree

PA, MC = "puffish_attributes:", "minecraft:"
# Minecraft 1.21.1 still prefixes its attributes; 1.21.2 dropped the prefixes.
GENERIC, PLAYER = "minecraft:generic.", "minecraft:player."

# The most any player can get from all trees together.
LIMITS = {
    # Fighting
    PA + "melee_damage": 0.30, PA + "ranged_damage": 0.30, PA + "magic_damage": 0.35,
    PA + "sword_damage": 0.45, PA + "axe_damage": 0.55, PA + "trident_damage": 0.60, PA + "mace_damage": 0.45,
    GENERIC + "attack_speed": 0.15, PLAYER + "sweeping_damage_ratio": 0.70, PLAYER + "entity_interaction_range": 0.5, PA + "armor_shred": 0.45,
    PA + "toughness_shred": 0.20, PA + "knockback": 0.20, PA + "life_steal": 0.06,
    PA + "bow_projectile_speed": 0.20, PA + "crossbow_projectile_speed": 0.20,
    # Critical Strike gives everyone a 5% chance for +50% damage; these come on top.
    "critical_strike:chance": 0.10, "critical_strike:damage": 0.30,
    "spell_engine:evasion_chance": 0.05, "combat_roll:recharge": 0.25, "combat_roll:distance": 0.20, "combat_roll:count": 1,
    # Staying alive: five hearts and 15% resistance in all
    GENERIC + "max_health": 10, PA + "resistance": 0.15, PA + "melee_resistance": 0.10, PA + "ranged_resistance": 0.10,
    PA + "magic_resistance": 0.35, GENERIC + "armor": 4, GENERIC + "armor_toughness": 3, GENERIC + "knockback_resistance": 1.20,
    GENERIC + "explosion_knockback_resistance": 0.40, GENERIC + "burning_time": 1.50, PA + "healing": 0.60,
    PA + "natural_regeneration": 1.0,
    # Working
    PA + "pickaxe_speed": 0.75, PA + "axe_speed": 0.70, PA + "shovel_speed": 0.70, PA + "breaking_speed": 0.25,
    PLAYER + "submerged_mining_speed": 1.30, PLAYER + "block_interaction_range": 2.4, PA + "fortune": 2.2, GENERIC + "luck": 6,
    PA + "experience": 0.90, PA + "repair_cost": 0.35,
    # Moving
    GENERIC + "movement_speed": 0.10, PA + "sprinting_speed": 0.30, PA + "jump": 0.40, GENERIC + "step_height": 0.4,
    GENERIC + "safe_fall_distance": 10, GENERIC + "fall_damage_multiplier": 0.50, PA + "fall_reduction": 0.65, PA + "stamina": 1.5, PA + "stealth": 0.40,
    PLAYER + "sneaking_speed": 0.40, GENERIC + "movement_efficiency": 1.30, GENERIC + "water_movement_efficiency": 0.60,
    GENERIC + "oxygen_bonus": 5, PA + "mount_speed": 0.40, PA + "consuming_speed": 0.60,
    PA + "tamed_damage": 0.45, PA + "tamed_resistance": 0.30,
}
ATTRIBUTES = set(LIMITS)


# --- Small builders -------------------------------------------------------------


def pct(attribute: str, percent: float, stat: str) -> Bonus:
    """A percentage of the stat's current value."""
    return Bonus(attribute, round(percent / 100, 5), "multiply_base", stat, True)


def share(attribute: str, percent: float, stat: str) -> Bonus:
    """For vanilla stats that are themselves a fraction from 0 to 1."""
    return Bonus(attribute, round(percent / 100, 5), "addition", stat, True)


def add(attribute: str, value: float, stat: str) -> Bonus:
    return Bonus(attribute, value, "addition", stat, False)


def small(title: str, icon: str, *b: Bonus) -> Node:
    return Node(title, MC + icon, b)


def large(title: str, icon: str, *b: Bonus) -> Node:
    return Node(title, MC + icon, b, "goal", 2)


def cap(title: str, icon: str, does: str, *b: Bonus, tag: str = "") -> Node:
    """A capstone: `does` describes its ability, `tag` names its functions in capstones.py."""
    return Node(title, MC + icon, b, "challenge", 3, does, tag)


def melee(v): return pct(PA + "melee_damage", v, "melee damage")
def ranged(v): return pct(PA + "ranged_damage", v, "ranged damage")
def magic(v): return pct(PA + "magic_damage", v, "magic damage")
def sword(v): return pct(PA + "sword_damage", v, "sword damage")
def axe(v): return pct(PA + "axe_damage", v, "axe damage")
def trident(v): return pct(PA + "trident_damage", v, "trident damage")
def mace(v): return pct(PA + "mace_damage", v, "mace damage")
def attack_speed(v): return pct(GENERIC + "attack_speed", v, "attack speed")
def attack_reach(v): return add(PLAYER + "entity_interaction_range", v, "blocks of attack reach")
def fall_damage(v): return pct(GENERIC + "fall_damage_multiplier", -v, "fall damage")
def sweep(v): return share(PLAYER + "sweeping_damage_ratio", v, "sweep damage")
def shred(v): return pct(PA + "armor_shred", v, "of the target's armour ignored")
def tough_shred(v): return pct(PA + "toughness_shred", v, "of the target's toughness ignored")
def knockback(v): return pct(PA + "knockback", v, "knockback")
def life_steal(v): return pct(PA + "life_steal", v, "of damage dealt healed")
def arrow(v): return pct(PA + "bow_projectile_speed", v, "arrow speed")
def bolt(v): return pct(PA + "crossbow_projectile_speed", v, "bolt speed")
def health(v): return add(GENERIC + "max_health", v, "max health (2 is one heart)")
def resist(v): return pct(PA + "resistance", v, "damage resistance")
def melee_resist(v): return pct(PA + "melee_resistance", v, "melee resistance")
def ranged_resist(v): return pct(PA + "ranged_resistance", v, "projectile resistance")
def magic_resist(v): return pct(PA + "magic_resistance", v, "magic resistance")
def armor(v): return add(GENERIC + "armor", v, "armour")
def toughness(v): return add(GENERIC + "armor_toughness", v, "armour toughness")
def steady(v): return share(GENERIC + "knockback_resistance", v, "knockback resistance")
def blast(v): return share(GENERIC + "explosion_knockback_resistance", v, "explosion knockback resistance")
def burning(v): return pct(GENERIC + "burning_time", -v, "time on fire")
def crit(v): return pct("critical_strike:chance", v, "critical hit chance")
def crit_damage(v): return pct("critical_strike:damage", v, "critical hit damage")
def evade(v): return pct("spell_engine:evasion_chance", v, "chance to evade an attack")
def roll_recharge(v): return pct("combat_roll:recharge", v, "roll recharge speed")
def roll_distance(v): return pct("combat_roll:distance", v, "roll distance")
def extra_roll(v): return add("combat_roll:count", v, "extra roll")
def healing(v): return pct(PA + "healing", v, "healing")
def regen(v): return pct(PA + "natural_regeneration", v, "natural regeneration")
def pickaxe(v): return pct(PA + "pickaxe_speed", v, "pickaxe speed")
def axe_speed(v): return pct(PA + "axe_speed", v, "axe speed")
def shovel(v): return pct(PA + "shovel_speed", v, "shovel speed")
def breaking(v): return pct(PA + "breaking_speed", v, "block breaking speed")
def wet_mining(v): return add(PLAYER + "submerged_mining_speed", v, "underwater mining speed")
def reach(v): return add(PLAYER + "block_interaction_range", v, "blocks of reach")
def fortune(v): return add(PA + "fortune", v, "Fortune")
def luck(v): return add(GENERIC + "luck", v, "luck")
def orbs(v): return pct(PA + "experience", v, "experience from orbs")
def repair(v): return pct(PA + "repair_cost", -v, "anvil cost")
def move(v): return pct(GENERIC + "movement_speed", v, "movement speed")
def sprint(v): return pct(PA + "sprinting_speed", v, "sprint speed")
def jump(v): return pct(PA + "jump", v, "jump height")
def step(v): return add(GENERIC + "step_height", v, "step height (walk up full blocks)")
def safe_fall(v): return add(GENERIC + "safe_fall_distance", v, "blocks of safe fall")
def soft_fall(v): return pct(PA + "fall_reduction", v, "shorter falls")
def stamina(v): return pct(PA + "stamina", v, "stamina")
def stealth(v): return pct(PA + "stealth", v, "harder to notice")
def sneak(v): return pct(PLAYER + "sneaking_speed", v, "sneaking speed")
def footing(v): return share(GENERIC + "movement_efficiency", v, "speed on slow ground")
def swim(v): return share(GENERIC + "water_movement_efficiency", v, "speed in water")
def oxygen(v): return add(GENERIC + "oxygen_bonus", v, "breath")
def mount(v): return pct(PA + "mount_speed", v, "mount speed")
def eating(v): return pct(PA + "consuming_speed", v, "eating speed")
def pet_damage(v): return pct(PA + "tamed_damage", v, "pet damage")
def pet_resist(v): return pct(PA + "tamed_resistance", v, "pet resistance")


# --- Earning points -------------------------------------------------------------
# Every matching rule counts, so conditions exclude each other where needed, and
# each event is rounded to a whole number.


def var(*steps: dict) -> dict:
    return {"operations": list(steps)}


def op(kind: str) -> dict:
    return {"type": kind}


def test(**data) -> dict:
    return {"type": "puffish_skills:test", "data": data}


def source(kind: str, variables: dict, rules: list[tuple[str, str]] | str, **extra) -> dict:
    experience = rules if isinstance(rules, str) else [{"condition": c, "expression": e} for c, e in rules]
    return {"type": f"puffish_skills:{kind}", "data": {"variables": variables, "experience": experience, **extra}}


# Silk Touch gives back the same block, which could be placed and mined forever.
SILK = {"silk": var(op("get_tool_item_stack"), test(predicates={"minecraft:enchantments": [
    {"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}))}
KILL = {"orbs": var(op("get_dropped_experience")),
        "health": var(op("get_killed_living_entity"), op("get_max_health"))}
ANTI_FARM = {"limit_per_chunk": 15, "reset_after_seconds": 300}


def mined(**tests) -> dict:
    return {k: var(op("get_mined_block_state"), test(**v)) for k, v in tests.items()}


def broken(**tests) -> dict:
    return {k: var(op("get_broken_block_state"), test(**v)) for k, v in tests.items()}


def items(getter: str, **names) -> dict:
    return {k: var(op(getter), test(item=v)) for k, v in names.items()}


def stats(rules: list[tuple[str, str, str]]) -> dict:
    variables = {"amount": var(op("get_increase_amount"))}
    variables |= {name: var(op("get_stat"), test(stat=stat)) for name, stat, _ in rules}
    return source("increase_stat", variables, [(name, exp) for name, _, exp in rules])


def distance(kind: str) -> str:
    return f"minecraft.custom:minecraft.{kind}_one_cm"


CROPS = {"wheat": "7", "carrots": "7", "potatoes": "7", "beetroots": "3", "nether_wart": "3", "cocoa": "2"}

# Meals from Farmer's Delight's cooking pot. It records them as crafted items in
# the statistics; Pufferfish's crafting source does not see the pot.
POT_MEALS = {
    "farmersdelight": "baked_cod_stew beef_stew bone_broth cabbage_rolls chicken_soup dumplings fish_stew fried_rice "
                      "glow_berry_custard mushroom_rice noodle_soup onion_soup pasta_with_meatballs pasta_with_mutton_chop "
                      "pumpkin_soup ratatouille squid_ink_pasta stuffed_pumpkin_block vegetable_noodles vegetable_soup",
    "moredelight": "carrot_soup cooked_rice_with_beef cooked_rice_with_chicken_cuts cooked_rice_with_porkchop "
                   "creamy_pasta_with_chicken_cuts creamy_pasta_with_ham diced_potatoes_with_beef "
                   "diced_potatoes_with_chicken_cuts diced_potatoes_with_egg_and_tomato diced_potatoes_with_porkchop "
                   "mashed_potatoes potato_salad",
    "mynethersdelight": "chilidog crimson_stroganoff deviled_egg egg_soup fried_hoglin_chop fries_ghasta giant_takoyaki "
                        "roast_stuffed_hoglin sausage_and_potatoes scotch_eggs spicy_curry spicy_hoglin_stew "
                        "spicy_noodle_soup strider_stew strider_with_grilled_fungus twisted_ghasta",
}


def named(namespace: str, names: str) -> list[str]:
    return [f"{namespace}:{n}" for n in names.split()]


TOOLS, ARMOR = "pickaxe axe shovel hoe sword spear".split(), "helmet chestplate leggings boots".split()
ITEM_TAGS = {
    # Cheap gear earns nothing, or a tree could be filled with wooden shovels.
    "crafting/basic": [f"minecraft:{m}_{t}" for m in ("wooden", "stone", "golden", "copper") for t in TOOLS]
    + [f"minecraft:{m}_{a}" for m in ("leather", "golden", "copper") for a in ARMOR]
    + named("minecraft", "bow fishing_rod shears flint_and_steel brush carrot_on_a_stick warped_fungus_on_a_stick "
                         "leather_horse_armor shield crossbow"),
    "crafting/iron_tools": [f"minecraft:iron_{t}" for t in TOOLS],
    "crafting/iron_armor": [f"minecraft:iron_{a}" for a in ARMOR],
    "crafting/diamond_tools": [f"minecraft:diamond_{t}" for t in TOOLS],
    "crafting/diamond_armor": [f"minecraft:diamond_{a}" for a in ARMOR],
    # No pies, cakes or crates: those can be taken apart and made again.
    "cooking/crafted_meals":
        named("farmersdelight", "bacon_and_eggs bacon_sandwich chicken_sandwich egg_sandwich hamburger mutton_wrap "
                                "stuffed_potato mixed_salad nether_salad grilled_salmon roasted_mutton_chops "
                                "steak_and_potatoes barbecue_stick")
        + named("moredelight", "hamburger_with_cheese toast_with_cheese chicken_salad chicken_sandwich_with_egg_and_tomato "
                               "egg_with_bacon_sandwich hamburger_with_egg loaded_hamburger porkchop_sandwich "
                               "simple_hamburger steak_sandwich toast_with_egg tomato_sandwich")
        + named("mynethersdelight", "breakfast_sampler bleeding_tartar blue_tenderloin_steak hotdog hotdog_with_mixed_salad "
                                    "hotdog_with_nether_salad nether_burger ghast_salad sizzling_pudding spicy_skewer "
                                    "stuffed_pepper"),
    "cooking/cooked": named("minecraft", "cooked_beef cooked_porkchop cooked_mutton cooked_chicken cooked_rabbit "
                                         "cooked_cod cooked_salmon baked_potato"),
    "alchemy/ingredients": named("minecraft", "fermented_spider_eye glistering_melon_slice magma_cream golden_carrot"),
}
OWN = "#unimatrix:"

BACKGROUNDS = "textures/gui/advancements/backgrounds/"


def trees() -> list[Tree]:
    return [
        Tree(
            "combat", "Combat", MC + "diamond_sword", BACKGROUNDS + "adventure.png",
            "General fighting: damage, critical hits, dodging and defence, with a branch for each kind of weapon.",
            ["Defeating creatures: more for tougher ones. After 15 in one area, kills there stop counting for a few minutes."],
            [source("kill_entity", KILL, "orbs + health / 20", anti_farming=ANTI_FARM)],
            points=230, hours=120, rate=2700, segments=3, lead=4,
            root=small("Fighter", "iron_sword", melee(1)),
            branches=[
                Branch("Melee", "hit harder and faster",
                       small("Strength", "iron_sword", melee(0.5)), small("Power", "iron_ingot", melee(0.5)),
                       small("Tempo", "sugar", attack_speed(0.4)), small("Shove", "slime_ball", knockback(1)),
                       large("Brawler", "iron_chestplate", melee(1.5)),
                       (large("Heavy Hand", "anvil", melee(2)), large("Quick Hand", "feather", attack_speed(2))),
                       cap("Warlord", "netherite_sword", "Your blows reach half a block further.",
                           melee(5), attack_reach(0.5))),
                Branch("Ranged", "bows and crossbows",
                       small("Aim", "bow", ranged(0.5)), small("Draw", "string", ranged(0.5)),
                       small("Fletching", "arrow", arrow(0.5), bolt(0.5)), small("Waxed String", "honeycomb", arrow(0.5), bolt(0.5)),
                       large("Sharpshooter", "target", ranged(1.5)),
                       (large("Longbow", "bow", ranged(2)), large("Swift Shot", "spectral_arrow", arrow(2), bolt(2))),
                       cap("Deadeye", "ender_eye", "Killing with an arrow or bolt gives a burst of speed.",
                           ranged(5), tag="deadeye")),
                Branch("Precision", "critical hits",
                       small("Focus", "spyglass", crit(0.15)), small("Weak Spot", "target", crit(0.15)),
                       small("Follow Through", "flint", crit_damage(0.8)), small("Sharpen", "iron_nugget", crit_damage(0.6)),
                       large("Eagle Eye", "ender_eye", crit(0.4)),
                       (large("Opportunist", "clock", crit(0.8)), large("Ruthless", "wither_rose", crit_damage(3))),
                       cap("Assassin", "netherite_sword", "Each kill raises your critical hit chance by 10% for five seconds.",
                           crit_damage(6), tag="assassin")),
                Branch("Evasion", "roll clear, or not be there at all",
                       small("Light Feet", "feather", roll_recharge(0.6)), small("Recover", "sugar", roll_recharge(0.6)),
                       small("Sidestep", "rabbit_foot", evade(0.08)), small("Momentum", "leather_boots", roll_distance(0.6)),
                       large("Blur", "phantom_membrane", evade(0.3)),
                       (large("Long Roll", "wind_charge", roll_distance(3)), large("Slippery", "slime_ball", evade(0.5))),
                       cap("Untouchable", "chorus_fruit", "You can roll twice in a row.",
                           extra_roll(1), evade(1))),
                Branch("Defence", "shrug off blows",
                       small("Guard", "shield", resist(0.2)), small("Plating", "iron_chestplate", armor(0.08)),
                       small("Parry", "iron_bars", melee_resist(0.3)), small("Stance", "iron_boots", steady(0.5)),
                       large("Toughened", "golden_apple", health(1)),
                       (large("Bulwark", "shield", resist(1)), large("Tempered", "netherite_scrap", toughness(0.5))),
                       cap("Juggernaut", "netherite_chestplate", "Nothing knocks you back.",
                           resist(2), steady(100))),
                Branch("Sustain", "recover while you fight",
                       small("Mending", "apple", healing(0.4)), small("Second Wind", "golden_carrot", regen(0.6)),
                       small("Leech", "fermented_spider_eye", life_steal(0.1)), small("Bandage", "paper", healing(0.4)),
                       large("Thirst", "redstone", life_steal(0.4)),
                       (large("Field Medic", "glistering_melon_slice", healing(2)), large("Vampire", "nether_wart", life_steal(0.5))),
                       cap("Undying", "totem_of_undying", "Near death you recover quickly, once every two minutes.",
                           healing(4), tag="undying")),
                Branch("Sword", "mastery of the sword",
                       small("Edge", "iron_sword", sword(0.7)), small("Whetstone", "flint", sword(0.6)),
                       small("Arc", "golden_sword", sweep(1)), small("Balance", "stick", sword(0.6)),
                       large("Duelist", "diamond_sword", sword(2)),
                       (large("Lunge", "iron_sword", sword(2.5)), large("Whirlwind", "wind_charge", sweep(4))),
                       cap("Blademaster", "netherite_sword", "Sweeping strikes hit everyone around you much harder.",
                           sword(5), sweep(40))),
                Branch("Axe", "cleave through armour",
                       small("Hew", "iron_axe", axe(0.7)), small("Heft", "iron_ingot", axe(0.6)),
                       small("Sunder", "chainmail_chestplate", shred(0.6)), small("Crack", "cracked_stone_bricks", shred(0.6)),
                       large("Executioner", "diamond_axe", axe(1.5)),
                       (large("Overhead", "iron_axe", axe(2)), large("Can Opener", "iron_chestplate", shred(3))),
                       cap("Berserker", "netherite_axe", "Below half health you grow stronger.",
                           axe(5), tag="berserker")),
                Branch("Trident", "fight on land and at sea",
                       small("Prongs", "trident", trident(0.7)), small("Barbs", "prismarine_shard", trident(0.6)),
                       small("Current", "kelp", swim(0.8)), small("Deep Breath", "pufferfish", oxygen(0.03)),
                       large("Tidecaller", "prismarine_crystals", trident(1.5)),
                       (large("Harpooner", "trident", trident(2)), large("Riptide", "nautilus_shell", swim(3))),
                       cap("Sea King", "heart_of_the_sea", "You swim like a dolphin.",
                           trident(5), tag="sea_king")),
                Branch("Mace", "come down hard",
                       small("Weight", "heavy_core", mace(0.7)), small("Swing", "breeze_rod", mace(0.6)),
                       small("Landing", "hay_block", safe_fall(0.15)), small("Tuck", "leather_boots", soft_fall(0.4)),
                       large("Meteor", "mace", mace(2)),
                       (large("Crusher", "mace", mace(2.5)), large("Shatter", "cracked_deepslate_bricks", tough_shred(4))),
                       cap("Earthshaker", "mace", "Falls hurt half as much.",
                           mace(5), fall_damage(50))),
            ]),
        Tree(
            "mining", "Mining", MC + "diamond_pickaxe", BACKGROUNDS + "stone.png",
            "Faster picks, richer ore and safer caves.",
            ["Mining stone (1) and deepslate (2).", "Mining ores (15). A Silk Touch tool earns nothing, since the ore could be placed and mined again."],
            [source("mine_block", SILK | mined(ore={"block": "#c:ores"}, stone={"block": "#minecraft:base_stone_overworld"},
                                               deep={"block": "minecraft:deepslate"}),
                    [("ore & !silk", "15"), ("stone & !silk", "1"), ("deep & !silk", "1")])],
            points=150, hours=90, rate=4100,
            root=small("Miner", "iron_pickaxe", pickaxe(2)),
            branches=[
                Branch("Speed", "dig faster",
                       small("Swing", "iron_pickaxe", pickaxe(0.8)), small("Rhythm", "stone", pickaxe(0.8)),
                       small("Leverage", "stick", breaking(0.2)), small("Grip", "leather", pickaxe(0.8)),
                       large("Quarrying", "golden_pickaxe", pickaxe(3)),
                       (large("Pickmaster", "diamond_pickaxe", pickaxe(4)), large("All Hands", "crafter", breaking(1.2))),
                       cap("Tunneller", "netherite_pickaxe", "You mine faster with a pickaxe underground.",
                           pickaxe(5), tag="tunneller")),
                Branch("Prospecting", "more from every ore",
                       small("Keen Eye", "raw_iron", fortune(0.01)), small("Rich Vein", "raw_gold", fortune(0.015)),
                       small("Insight", "experience_bottle", orbs(0.4)), small("Hunch", "rabbit_foot", luck(0.02)),
                       large("Lucky Strike", "diamond", fortune(0.06)),
                       (large("Motherlode", "diamond_ore", fortune(0.08)), large("Geologist", "book", orbs(2))),
                       cap("Prospector", "emerald", "Half of another Fortune level on everything you mine.",
                           fortune(0.5))),
                Branch("Spelunking", "reach further and land softer",
                       small("Footholds", "ladder", safe_fall(0.08)), small("Long Arm", "scaffolding", reach(0.02)),
                       small("Tumble", "hay_block", soft_fall(0.3)), small("Scramble", "rabbit_hide", jump(0.4)),
                       large("Climber", "vine", reach(0.08)),
                       (large("Overreach", "lightning_rod", reach(0.1)), large("Rope", "lead", safe_fall(0.4))),
                       cap("Spelunker", "lantern", "You see in the dark in deep caves.",
                           reach(0.2), tag="spelunker")),
                Branch("Depths", "work underwater",
                       small("Wet Stone", "prismarine_shard", wet_mining(0.006)), small("Aqua Miner", "prismarine", wet_mining(0.01)),
                       small("Lungs", "turtle_scute", oxygen(0.04)), small("Wade", "kelp", swim(0.5)),
                       large("Diver", "turtle_helmet", oxygen(0.15)),
                       (large("Waterworks", "sponge", wet_mining(0.035)), large("Air Pocket", "glass_bottle", oxygen(0.2))),
                       cap("Deep Delver", "conduit", "You mine as fast underwater as on land.",
                           wet_mining(0.8))),
            ]),
        Tree(
            "woodcutting", "Woodcutting", MC + "iron_axe", BACKGROUNDS + "husbandry.png",
            "Fell trees faster, fight with the axe, and move like a squirrel.",
            ["Chopping logs with an axe (2 each).",
             "Felling a whole tree with one cut (2 to 24, by the thickness of the trunk)."],
            # Dynamic Trees: the whole tree falls at once, so a thick trunk counts for more than one log. It counts for
            # less than the wood it gives, because a trunk can also be cut slice by slice from the top.
            [source("mine_block", mined(
                log={"block": "#minecraft:logs"},
                thin={"block": "#dynamictrees:branches", "state": {"radius": {"min": "5", "max": "6"}}},
                medium={"block": "#dynamictrees:branches", "state": {"radius": "7"}},
                thick={"block": "#dynamictrees:branches", "state": {"radius": "8"}},
                giant={"block": "#dynamictrees:branches", "state": {"radius": {"min": "9"}}}),
                [("log", "2"), ("thin", "4"), ("medium", "6"), ("thick", "10"), ("giant", "22")])],
            points=120, hours=70, rate=3000,
            root=small("Woodsman", "stone_axe", axe_speed(2)),
            branches=[
                Branch("Lumberjack", "chop faster",
                       small("Chop", "iron_axe", axe_speed(0.8)), small("Notch", "oak_log", axe_speed(0.8)),
                       small("Pace", "bread", stamina(0.5)), small("Sharp Edge", "flint", axe_speed(0.8)),
                       large("Timber", "stripped_oak_log", axe_speed(3)),
                       (large("Forester", "diamond_axe", axe_speed(4)), large("Packed Lunch", "cooked_beef", stamina(2))),
                       cap("Feller", "netherite_axe", "You work faster with an axe in hand.",
                           axe_speed(5), tag="feller")),
                Branch("Axe Fighting", "a tool is also a weapon",
                       small("Swing", "iron_axe", axe(0.3)), small("Follow Through", "stick", axe(0.3)),
                       small("Splinter", "oak_planks", shred(0.4)), small("Wedge", "iron_nugget", tough_shred(0.3)),
                       large("Woodsplitter", "diamond_axe", axe(0.75)),
                       (large("Hatchetman", "golden_axe", axe(1)), large("Pry", "iron_bars", shred(1.5))),
                       cap("Lumber Lord", "netherite_axe", "Kills with an axe give two extra hearts for ten seconds.",
                           axe(2), tag="lumber_lord")),
                Branch("Canopy", "at home in the treetops",
                       small("Spring", "oak_sapling", jump(0.4)), small("Branch Hop", "oak_leaves", jump(0.4)),
                       small("Leaf Fall", "dried_kelp", soft_fall(0.3)), small("Bark Grip", "vine", safe_fall(0.08)),
                       large("Treetop", "bee_nest", safe_fall(0.2)),
                       (large("Squirrel", "dark_oak_sapling", jump(1.5)), large("Dasher", "sugar", sprint(0.5))),
                       cap("Canopy Runner", "feather", "Sneak in mid-air to float down.",
                           jump(3), tag="canopy_runner")),
            ]),
        Tree(
            "excavation", "Excavation", MC + "iron_shovel", BACKGROUNDS + "stone.png",
            "Dig faster, find more, and keep your footing.",
            ["Digging dirt, sand, gravel, clay, snow and other shovel blocks (1 each)."],
            [source("mine_block", mined(dig={"block": "#minecraft:mineable/shovel"}), [("dig", "1")])],
            points=120, hours=70, rate=4000,
            root=small("Digger", "stone_shovel", shovel(2)),
            branches=[
                Branch("Speed", "dig faster",
                       small("Scoop", "iron_shovel", shovel(0.8)), small("Shift", "dirt", shovel(0.8)),
                       small("Leverage", "stick", breaking(0.15)), small("Clean Cut", "flint", shovel(0.8)),
                       large("Earthmover", "golden_shovel", shovel(3)),
                       (large("Spadework", "diamond_shovel", shovel(4)), large("Trencher", "coarse_dirt", breaking(0.6))),
                       cap("Excavator", "netherite_shovel", "You work faster with a shovel in hand.",
                           shovel(5), tag="excavator")),
                Branch("Treasure", "what lies beneath",
                       small("Hunch", "rabbit_foot", luck(0.02)), small("Sift", "gravel", fortune(0.006)),
                       small("Old Coin", "gold_nugget", luck(0.02)), small("Study", "book", orbs(0.2)),
                       large("Archaeologist", "brush", luck(0.06)),
                       (large("Fine Sieve", "suspicious_sand", fortune(0.03)), large("Charm", "gold_ingot", luck(0.08))),
                       cap("Treasure Hunter", "decorated_pot", "Fortune favours you: much better luck with loot and catches.",
                           luck(1), fortune(0.1))),
                Branch("Footwork", "keep moving",
                       small("Stride", "leather_boots", sprint(0.2)), small("Dash", "sugar", sprint(0.2)),
                       small("Wind", "bread", stamina(0.5)), small("Mud Boots", "mud", footing(2)),
                       large("Runner", "iron_boots", sprint(0.6)),
                       (large("Sprinter", "golden_boots", sprint(0.8)), large("Plodder", "cooked_porkchop", stamina(2))),
                       cap("Trailbreaker", "soul_sand", "Soul sand and honey no longer slow you down.",
                           sprint(2), footing(100))),
            ]),
        Tree(
            "farming", "Farming", MC + "iron_hoe", BACKGROUNDS + "husbandry.png",
            "Better harvests, hearty meals and good health.",
            ["Harvesting fully grown wheat, carrots, potatoes, beetroot, nether wart and cocoa (2 each). Unripe crops earn nothing."],
            [source("break_block", broken(**{k: {"block": MC + k, "state": {"age": v}} for k, v in CROPS.items()}),
                    [(k, "2") for k in CROPS])],
            points=120, hours=70, rate=3600,
            root=small("Farmhand", "wheat_seeds", luck(0.05)),
            branches=[
                Branch("Harvest", "more from every field",
                       small("Green Thumb", "bone_meal", luck(0.015)), small("Bountiful", "wheat", fortune(0.008)),
                       small("Almanac", "book", orbs(0.2)), small("Four-Leaf", "short_grass", luck(0.015)),
                       large("Abundance", "hay_block", fortune(0.03)),
                       (large("Good Soil", "farmland", fortune(0.04)), large("Lucky Field", "sunflower", luck(0.08))),
                       cap("Master Farmer", "golden_hoe", "A hoe in your hand counts as Fortune I.",
                           luck(0.2), tag="master_farmer")),
                Branch("Nourishment", "eat well",
                       small("Appetite", "bread", eating(0.5)), small("Quick Bite", "cookie", eating(0.5)),
                       small("Wholesome", "apple", healing(0.2)), small("Steady", "baked_potato", stamina(0.4)),
                       large("Well Fed", "pumpkin_pie", healing(0.6)),
                       (large("Big Eater", "cake", eating(2)), large("Balanced Diet", "beetroot_soup", healing(1))),
                       cap("Glutton", "golden_apple", "Everything you eat or drink also heals you for a few seconds.",
                           eating(5), tag="glutton")),
                Branch("Vigour", "country air",
                       small("Fresh Air", "dandelion", regen(0.5)), small("Early Riser", "clock", regen(0.5)),
                       small("Calloused", "leather", steady(0.2)), small("Stamina", "carrot", stamina(0.4)),
                       large("Sturdy", "pumpkin", health(0.5)),
                       (large("Restful", "red_bed", regen(2)), large("Thick Skin", "rabbit_hide", melee_resist(0.5))),
                       cap("Evergreen", "golden_carrot", "Poison and hunger wear off at once.",
                           health(1), regen(3), tag="evergreen")),
            ]),
        Tree(
            "fishing", "Fishing", MC + "fishing_rod", BACKGROUNDS + "husbandry.png",
            "Better catches and a life on the water.",
            ["Catching fish (10) or anything else on a line (8). Works with Go Fish."],
            [source("fish_item", items("get_fished_item_stack", fish="#minecraft:fishes"), [("fish", "10"), ("!fish", "8")])],
            points=120, hours=70, rate=1300,
            root=small("Angler", "fishing_rod", luck(0.1)),
            branches=[
                Branch("Angling", "better catches",
                       small("Patience", "clock", luck(0.03)), small("Bait", "spider_eye", luck(0.025)),
                       small("Tall Tale", "writable_book", orbs(0.3)), small("Lure", "feather", luck(0.025)),
                       large("Lucky Line", "string", luck(0.08)),
                       (large("Big Fish", "salmon", luck(0.12)), large("Storyteller", "experience_bottle", orbs(1.5))),
                       cap("Master Angler", "tropical_fish", "One catch in ten brings up a treasure as well.",
                           luck(0.3), tag="master_angler")),
                Branch("Diving", "below the surface",
                       small("Lungs", "turtle_scute", oxygen(0.04)), small("Deep Breath", "pufferfish", oxygen(0.04)),
                       small("Strokes", "kelp", swim(0.8)), small("Pressure", "prismarine_shard", wet_mining(0.004)),
                       large("Freediver", "turtle_helmet", oxygen(0.15)),
                       (large("Bubble", "bubble_coral", oxygen(0.2)), large("Flippers", "ink_sac", swim(3))),
                       cap("Merfolk", "nautilus_shell", "You breathe underwater.",
                           swim(5), tag="merfolk")),
                Branch("Seafaring", "hold your own at sea",
                       small("Harpoon", "trident", trident(0.3)), small("Spear Arm", "stick", trident(0.3)),
                       small("Salt Skin", "dried_kelp_block", ranged_resist(0.15)), small("Sea Legs", "oak_boat", steady(0.3)),
                       large("Whaler", "cod", trident(0.75)),
                       (large("Barbed", "iron_nugget", trident(1)), large("Anchor", "chain", steady(0.8))),
                       cap("Leviathan", "heart_of_the_sea", "Water protects you: less damage while you are in it.",
                           trident(3), tag="leviathan")),
            ]),
        Tree(
            "exploration", "Exploration", MC + "compass", BACKGROUNDS + "adventure.png",
            "Go further, faster, higher and quieter.",
            ["Time spent travelling: walking, sprinting, swimming, by boat or gliding. Moving faster does not earn more, so a boat on ice is no shortcut."],
            [stats([("walk", distance("walk"), "min(amount / 12, 1)"), ("run", distance("sprint"), "min(amount / 12, 1)"),
                    ("swimming", distance("swim"), "min(amount / 8, 1)"), ("boat", distance("boat"), "min(amount / 20, 1)"),
                    ("glide", distance("aviate"), "min(amount / 40, 1)")])],
            points=150, hours=80, rate=65000,
            root=small("Wanderer", "compass", move(0.5)),
            branches=[
                Branch("Travel", "cover ground",
                       small("Pace", "leather_boots", move(0.1)), small("Stride", "map", move(0.1)),
                       small("Dash", "sugar", sprint(0.15)), small("Trail Mix", "sweet_berries", stamina(0.4)),
                       large("Trailblazer", "spyglass", move(0.4)),
                       (large("Wayfarer", "recovery_compass", move(0.5)), large("Courier", "paper", sprint(0.6))),
                       cap("Globetrotter", "filled_map", "You travel faster under the open sky by day.",
                           sprint(1), tag="globetrotter")),
                Branch("Agility", "up and down",
                       small("Foothold", "ladder", safe_fall(0.06)), small("Spring", "slime_ball", jump(0.3)),
                       small("Roll", "hay_block", soft_fall(0.4)), small("Brace", "leather", safe_fall(0.06)),
                       large("Acrobat", "wind_charge", soft_fall(1.5)),
                       (large("High Jump", "rabbit_foot", jump(1)), large("Soft Landing", "white_wool", soft_fall(2))),
                       cap("Mountaineer", "goat_horn", "You walk up full blocks without jumping.",
                           step(0.4), soft_fall(4))),
                Branch("Endurance", "long journeys",
                       small("Second Breath", "bread", stamina(0.6)), small("Rations", "cooked_mutton", stamina(0.6)),
                       small("Rough Ground", "gravel", footing(0.8)), small("Calm", "honey_bottle", regen(0.3)),
                       large("Long Haul", "cooked_beef", stamina(2)),
                       (large("Marathon", "golden_boots", stamina(3)), large("Campfire", "campfire", regen(1.5))),
                       cap("Tireless", "golden_carrot", "Running and jumping barely make you hungry.",
                           stamina(60))),
                Branch("Stealth", "pass unseen",
                       small("Hush", "gray_wool", stealth(0.4)), small("Shade", "black_dye", stealth(0.5)),
                       small("Creep", "leather_boots", sneak(0.8)), small("Stillness", "cobweb", stealth(0.4)),
                       large("Shadow", "coal", stealth(1.5)),
                       (large("Unseen", "ender_pearl", stealth(2)), large("Prowler", "ocelot_spawn_egg", sneak(3))),
                       cap("Phantom", "phantom_membrane", "You turn invisible while sneaking. Armour still shows.",
                           stealth(6), tag="phantom")),
            ]),
        Tree(
            "husbandry", "Husbandry", MC + "lead", BACKGROUNDS + "husbandry.png",
            "Strong companions, fast mounts and a way with animals.",
            ["Taming animals (by far the most) and breeding them.", "Time spent riding.", "Creatures your pets defeat."],
            [{"type": "puffish_skills:criterion", "data": {"criterion": {"trigger": "minecraft:bred_animals"}, "experience": "800"}},
             {"type": "puffish_skills:criterion", "data": {"criterion": {"trigger": "minecraft:tame_animal"}, "experience": "4000"}},
             stats([("ride", distance("horse"), "min(amount / 20, 1)")]),
             source("kill_entity", KILL, "(orbs + health / 20) * 60", tamed="only", anti_farming=ANTI_FARM)],
            points=120, hours=70, rate=60000,
            root=small("Herder", "lead", pet_damage(1)),
            branches=[
                Branch("Companions", "your pets fight harder and live longer",
                       small("Loyalty", "bone", pet_damage(0.6)), small("Fangs", "wolf_armor", pet_damage(0.6)),
                       small("Thick Fur", "white_wool", pet_resist(0.5)), small("Shelter", "oak_planks", pet_resist(0.5)),
                       large("Pack Leader", "cooked_beef", pet_damage(2)),
                       (large("Alpha", "bone_block", pet_damage(2.5)), large("Guardian", "shield", pet_resist(2))),
                       cap("Beastmaster", "name_tag", "Pets and mounts near you slowly heal.",
                           pet_damage(8), tag="beastmaster")),
                Branch("Riding", "faster in the saddle",
                       small("Trot", "saddle", mount(0.5)), small("Canter", "iron_horse_armor", mount(0.5)),
                       small("Firm Seat", "leather", steady(0.2)), small("Spurs", "iron_nugget", mount(0.4)),
                       large("Horse Whisperer", "golden_carrot", mount(1.5)),
                       (large("Gallop", "golden_horse_armor", mount(2)), large("Dismount", "hay_block", safe_fall(0.25))),
                       cap("Cavalier", "diamond_horse_armor", "Anything you ride runs faster.",
                           mount(5), tag="cavalier")),
                Branch("Animal Care", "patience rewarded",
                       small("Gentle Hands", "wheat", orbs(0.4)), small("Bond", "carrot", orbs(0.4)),
                       small("Good Omen", "rabbit_foot", luck(0.015)), small("Remedy", "honey_bottle", healing(0.2)),
                       large("Stockman", "hay_block", orbs(1)),
                       (large("Breeder", "egg", orbs(1.5)), large("Blessed Herd", "golden_apple", luck(0.08))),
                       cap("Rancher", "bell", "Animals near you can breed again in half the time, and their young grow up twice as fast.",
                           luck(0.1), tag="rancher")),
            ]),
        Tree(
            "cooking", "Cooking", MC + "cooked_beef", BACKGROUNDS + "husbandry.png",
            "Meals that heal more and keep you standing.",
            ["Cooking pot meals from Farmer's Delight, More Delight and My Nether's Delight (12).",
             "Sandwiches, burgers, salads and plates made at a crafting table (5).",
             "Meat, fish and potatoes cooked in a furnace or smoker (1)."],
            [stats([(f"pot_{i}", f"minecraft.crafted:{ns}.{meal}", "amount * 12") for i, (ns, meal) in enumerate(
                (ns, meal) for ns, meals in POT_MEALS.items() for meal in meals.split())]),
             source("craft_item", items("get_crafted_item_stack", meal=OWN + "cooking/crafted_meals"), [("meal", "5")]),
             source("smelt_item", items("get_smelted_item_stack", cooked=OWN + "cooking/cooked"), [("cooked", "1")])],
            points=120, hours=70, rate=2200,
            root=small("Cook", "bread", healing(0.5)),
            branches=[
                Branch("Chef", "food that restores",
                       small("Seasoning", "sugar", healing(0.3)), small("Stock", "bone_meal", healing(0.3)),
                       small("Quick Bite", "cookie", eating(0.6)), small("Garnish", "beetroot", healing(0.3)),
                       large("Gourmet", "rabbit_stew", healing(0.8)),
                       (large("Comfort Food", "mushroom_stew", healing(1)), large("Fast Food", "cooked_chicken", eating(2))),
                       cap("Head Chef", "cake", "Everything you eat or drink gives two extra hearts for half a minute.",
                           eating(5), tag="head_chef")),
                Branch("Hearty", "slow and steady",
                       small("Simmer", "campfire", regen(0.6)), small("Broth", "bowl", regen(0.6)),
                       small("Second Helping", "cooked_porkchop", stamina(0.4)), small("Warmth", "furnace", regen(0.6)),
                       large("Stew Pot", "cauldron", regen(2)),
                       (large("Slow Cooked", "smoker", regen(2)), large("Packed Lunch", "bundle", stamina(1.5))),
                       cap("Feast", "golden_apple", "While you are well fed, you work and strike faster.",
                           regen(4), tag="feast")),
                Branch("Provisions", "built to last",
                       small("Salted", "cooked_cod", resist(0.08)), small("Protein", "cooked_beef", armor(0.04)),
                       small("Herbs", "fern", magic_resist(0.25)), small("Ballast", "melon", steady(0.2)),
                       large("Full Belly", "pumpkin_pie", health(0.5)),
                       (large("Iron Stomach", "iron_ingot", resist(0.4)), large("Larder", "barrel", armor(0.15))),
                       cap("Banquet", "enchanted_golden_apple", "When you eat, everyone around you heals a little.",
                           health(1), tag="banquet")),
            ]),
        Tree(
            "crafting", "Crafting", MC + "anvil", BACKGROUNDS + "stone.png",
            "Cheaper repairs, deeper knowledge and steadier hands.",
            ["Making diamond gear (30 a tool, 90 an armour piece), iron gear (2 and 6) and other lasting gear (5). Wooden, stone, copper, golden and leather gear earn nothing.",
             "Enchanting (15 for each level spent).", "Smelting ingots (1)."],
            [source("craft_item", items("get_crafted_item_stack", basic=OWN + "crafting/basic", iron_tool=OWN + "crafting/iron_tools",
                                        iron_armor=OWN + "crafting/iron_armor", diamond_tool=OWN + "crafting/diamond_tools",
                                        diamond_armor=OWN + "crafting/diamond_armor", durable="#minecraft:enchantable/durability"),
                    [("iron_tool", "2"), ("iron_armor", "6"), ("diamond_tool", "30"), ("diamond_armor", "90"),
                     ("durable & !basic & !iron_tool & !iron_armor & !diamond_tool & !diamond_armor", "5")]),
             source("enchant_item", {"levels": var(op("get_levels"))}, "levels * 15"),
             source("smelt_item", items("get_smelted_item_stack", ingot="#c:ingots"), [("ingot", "1")])],
            points=120, hours=70, rate=1200,
            root=small("Apprentice", "crafting_table", repair(1)),
            branches=[
                Branch("Smithing", "kinder anvils",
                       small("Temper", "iron_ingot", repair(0.4)), small("Quench", "water_bucket", repair(0.4)),
                       small("Rivets", "iron_nugget", armor(0.04)), small("Polish", "flint", repair(0.3)),
                       large("Blacksmith", "smithing_table", repair(1)),
                       (large("Forge Fire", "blast_furnace", repair(1.5)), large("Layered Steel", "iron_chestplate", toughness(0.15))),
                       cap("Master Smith", "netherite_ingot", "The tool or weapon in your hand slowly repairs itself.",
                           repair(5), tag="master_smith")),
                Branch("Enchanting", "the bookish path",
                       small("Study", "book", orbs(0.4)), small("Glyphs", "lapis_lazuli", orbs(0.4)),
                       small("Spark", "blaze_powder", magic(0.2)), small("Notes", "writable_book", orbs(0.3)),
                       large("Scholar", "bookshelf", orbs(1)),
                       (large("Librarian", "lectern", orbs(1.5)), large("Channelling", "amethyst_shard", magic(0.6))),
                       cap("Archivist", "enchanting_table", "Each time you enchant something, you get one level back.",
                           orbs(4), tag="archivist")),
                Branch("Tinkering", "steady hands",
                       small("Handy", "crafting_table", breaking(0.2)), small("Knack", "redstone", breaking(0.2)),
                       small("Tongs", "shears", reach(0.01)), small("Practice", "clay_ball", breaking(0.2)),
                       large("Artisan", "crafter", breaking(0.5)),
                       (large("Machinist", "piston", breaking(0.6)), large("Extension", "lightning_rod", reach(0.04))),
                       cap("Engineer", "observer", "You can build and reach from most of a block further away.",
                           reach(0.75))),
            ]),
        Tree(
            "alchemy", "Alchemy", MC + "brewing_stand", BACKGROUNDS + "nether.png",
            "Resist magic, wield it, and recover from it.",
            ["Using potions: drinking (12), throwing a splash potion (6) or a lingering one (10). Taking potions out of the stand earns nothing, since they could be put back.",
             "Preparing ingredients: fermented spider eyes, glistering melon, magma cream and golden carrots (6)."],
            [{"type": "puffish_skills:criterion", "data": {"criterion": {"trigger": "minecraft:consume_item", "conditions": {
                "item": {"items": "minecraft:potion", "predicates": {"minecraft:potion_contents": "#minecraft:tradeable"}}}},
                "experience": "12"}},
             stats([("splash", "minecraft.used:minecraft.splash_potion", "amount * 6"),
                    ("lingering", "minecraft.used:minecraft.lingering_potion", "amount * 10")]),
             source("craft_item", items("get_crafted_item_stack", reagent=OWN + "alchemy/ingredients"), [("reagent", "6")])],
            points=120, hours=60, rate=850,
            root=small("Brewer", "glass_bottle", magic_resist(0.5)),
            branches=[
                Branch("Warding", "shrug off magic",
                       small("Antidote", "milk_bucket", magic_resist(0.35)), small("Tolerance", "spider_eye", magic_resist(0.35)),
                       small("Cooling Salve", "snowball", burning(0.4)), small("Filter", "paper", magic_resist(0.3)),
                       large("Hardened", "potion", magic_resist(1)),
                       (large("Immunity", "golden_apple", magic_resist(1.2)), large("Fire Ward", "magma_cream", burning(1.5))),
                       cap("Ironblood", "totem_of_undying", "Wither and weakness wear off at once.",
                           magic_resist(4), tag="ironblood")),
                Branch("Arcana", "sharper spells",
                       small("Volatile", "gunpowder", magic(0.3)), small("Distil", "blaze_powder", magic(0.3)),
                       small("Aftertaste", "glowstone_dust", regen(0.1)), small("Residue", "redstone", magic(0.3)),
                       large("Catalyst", "blaze_rod", magic(1)),
                       (large("Amplify", "glowstone", magic(1.2)), large("Extend", "redstone_block", regen(1))),
                       cap("Philosopher", "dragon_breath", "Killing with magic heals you.",
                           magic(5), tag="philosopher")),
                Branch("Remedies", "back on your feet",
                       small("Tonic", "glistering_melon_slice", healing(0.15)), small("Salve", "honeycomb", healing(0.15)),
                       small("Elixir", "ghast_tear", regen(0.4)), small("Balm", "honey_bottle", healing(0.15)),
                       large("Restorative", "potion", healing(0.4)),
                       (large("Panacea", "golden_carrot", healing(0.4)), large("Vitality", "glow_berries", regen(1.5))),
                       cap("Apothecary", "enchanted_golden_apple", "Every potion you drink also heals two hearts.",
                           healing(2), tag="apothecary")),
            ]),
        Tree(
            "nether_end", "Nether & End", MC + "end_portal_frame", BACKGROUNDS + "end.png",
            "Survive fire, falls and what lives beyond the portals.",
            ["Defeating any creature in the Nether or the End. After 15 in one area, kills there stop counting for a few minutes.",
             "Mining Nether stone and End stone (1).", "Smelting netherite scrap (40). Ancient debris itself earns nothing, since it could be placed and mined again."],
            [source("kill_entity", KILL | {d: var(op("get_player"), op("get_world"), test(dimension=MC + w))
                                           for d, w in (("nether", "the_nether"), ("end", "the_end"))},
                    [("nether | end", "orbs + health / 20 + 3")], anti_farming=ANTI_FARM),
             source("mine_block", SILK | mined(nether={"block": "#minecraft:base_stone_nether"}, end={"block": "minecraft:end_stone"}),
                    [("(nether | end) & !silk", "1")]),
             source("smelt_item", items("get_smelted_item_stack", scrap="minecraft:netherite_scrap"), [("scrap", "40")])],
            points=120, hours=70, rate=3200,
            root=small("Expeditioner", "flint_and_steel", burning(1)),
            branches=[
                Branch("Infernal", "fire and explosions",
                       small("Heatproof", "magma_block", burning(0.5)), small("Ash", "gunpowder", burning(0.5)),
                       small("Blast Ward", "obsidian", blast(0.8)), small("Cinder", "basalt", burning(0.4)),
                       large("Firewalker", "blaze_rod", burning(1.5)),
                       (large("Coolheaded", "blue_ice", burning(2)), large("Bomb Suit", "tnt", blast(3))),
                       cap("Salamander", "fire_charge", "Fire goes out the moment you step away from it.",
                           burning(100))),
                Branch("Voidwalker", "the art of not falling",
                       small("Drift", "chorus_fruit", safe_fall(0.06)), small("Levity", "shulker_shell", jump(0.3)),
                       small("Feather Step", "feather", soft_fall(0.4)), small("Balance", "end_rod", safe_fall(0.06)),
                       large("Void Sense", "ender_pearl", soft_fall(1.5)),
                       (large("Leap of Faith", "popped_chorus_fruit", jump(0.8)), large("Glider", "elytra", soft_fall(2))),
                       cap("Starfarer", "end_crystal", "Fall into the End's void and it throws you back up, once every five minutes.",
                           soft_fall(4), tag="starfarer")),
                Branch("Conqueror", "hold hostile ground",
                       small("Grit", "netherrack", resist(0.08)), small("Scars", "iron_chestplate", melee_resist(0.1)),
                       small("Dodge", "bow", ranged_resist(0.25)), small("Anchored", "crying_obsidian", steady(0.2)),
                       large("Survivor", "netherite_scrap", resist(0.3)),
                       (large("Plated", "netherite_ingot", armor(0.15)), large("Hexproof", "wither_rose", magic_resist(0.8))),
                       cap("Conqueror", "dragon_head", "You take less damage in the Nether and the End.",
                           health(1), tag="conqueror")),
            ]),
    ]
