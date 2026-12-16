#!/usr/bin/env python3
"""Keep other mods' buildings away from villages.

Reads the structure sets below from a staged artifact's mods and writes copies to
the `unimatrix-fixes` data pack, with Moog's Structure Lib's placement, which can
keep clear of several sets at once. Spacing, separation, salt and contents stay
the mods' own. Run it again when one of these mods is added, updated or removed:

    python3 scripts/server/village_zones.py --mods ARTIFACT/mods
"""

import argparse
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

PACK = Path(__file__).resolve().parents[2] / "server/datapacks/unimatrix-fixes/data"
VILLAGES = ["minecraft:villages", "terralith:rare_village"]
CHUNKS = 9  # from the village's first chunk; the largest villages reach about 8
SETS = {
    "ati_structures": "aboveground_large aboveground_medium aboveground_small rare",
    "beautify": "botanist_house_desert botanist_house_plains botanist_house_savanna botanist_house_snowy botanist_house_taiga",
    "castles_and_keeps": "castles desert_tower pillager_tower towers",
    "dungeons_arise": "major_structures minor_structures",
    "epic": "epic_temple epic_temple_ruin large_dungeons large_dungeons_obelisks large_igloo medium_dungeons small_dungeons "
            "small_igloo witch_hut",
    "grim_kingdoms": "plains",
    "irons_spellbooks": "evoker_fort mangrove_hut mountain_tower",
    "nova_structures": "badlands_miner_outpost bunker desert_ruins firewatch_towers illager_camp jungle_ruins remnants ruin_town "
                       "stray_fort taverns wells wild_ruin",
    "scorched": "pyramids wells",
    "totw_modded": "overworld",
}


def zoned(structure_set: dict) -> dict:
    """The same set with a village zone; fails on placements it does not understand."""
    placement = dict(structure_set["placement"])
    if placement.get("type") != "minecraft:random_spread":
        raise ValueError(f"unexpected placement {placement.get('type')}")
    if placement.pop("exclusion_zone", {}).get("other_set", "minecraft:villages") != "minecraft:villages":
        raise ValueError("already keeps clear of something else")
    placement["type"] = "moogs_structures:advanced_random_spread"
    placement["super_exclusion_zone"] = {"other_set": VILLAGES, "chunk_count": CHUNKS}
    return {"structures": structure_set["structures"], "placement": placement}


def parse(data: bytes) -> dict:
    text = re.sub(r"(?m)(^|\s)//.*$", "", data.decode())  # some mods comment their files
    return json.loads(text, strict=False)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--mods", type=Path, required=True, help="directory with the server's JARs")
    args = parser.parse_args()
    found = {}
    for jar in sorted(args.mods.glob("*.jar")):
        with zipfile.ZipFile(jar) as archive:
            names = set(archive.namelist())
            for namespace, sets in SETS.items():
                for name in sets.split():
                    path = f"data/{namespace}/worldgen/structure_set/{name}.json"
                    if path in names:
                        found[namespace, name] = parse(archive.read(path))
    missing = [f"{n}:{s}" for n, sets in SETS.items() for s in sets.split() if (n, s) not in found]
    if missing:
        print("error: not found: " + ", ".join(missing), file=sys.stderr)
        return 1
    for namespace in SETS:
        shutil.rmtree(PACK / namespace / "worldgen/structure_set", ignore_errors=True)
    for (namespace, name), data in found.items():
        target = PACK / namespace / "worldgen/structure_set" / f"{name}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(zoned(data), indent=1) + "\n")
    print(f"{len(found)} structure sets keep {CHUNKS} chunks away from {' and '.join(VILLAGES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
