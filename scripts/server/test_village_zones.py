"""Offline tests for village_zones.py. Run: python3 -m unittest discover -s scripts/server"""

import json
import unittest

import village_zones as vz


class VillageZonesTest(unittest.TestCase):
    def test_only_the_zone_is_added(self):
        before = {"structures": [{"structure": "a:b", "weight": 1}], "placement": {
            "type": "minecraft:random_spread", "salt": 5, "spacing": 40, "separation": 15,
            "exclusion_zone": {"other_set": "minecraft:villages", "chunk_count": 5}}}
        after = vz.zoned(before)
        self.assertEqual(after["structures"], before["structures"])
        self.assertEqual({k: after["placement"][k] for k in ("salt", "spacing", "separation")},
                         {"salt": 5, "spacing": 40, "separation": 15})
        self.assertEqual(after["placement"]["super_exclusion_zone"], {"other_set": vz.VILLAGES, "chunk_count": vz.CHUNKS})

    def test_unknown_placements_are_refused(self):
        for placement in ({"type": "x:other"}, {"type": "minecraft:random_spread", "exclusion_zone": {"other_set": "a:b"}}):
            with self.assertRaises(ValueError):
                vz.zoned({"structures": [], "placement": placement})

    def test_every_listed_set_is_in_the_data_pack(self):
        listed = {f"{n}/worldgen/structure_set/{s}.json" for n, sets in vz.SETS.items() for s in sets.split()}
        present = {str(p.relative_to(vz.PACK)) for p in vz.PACK.glob("*/worldgen/structure_set/*.json")}
        self.assertEqual(listed, present)
        for path in listed:
            zone = json.loads((vz.PACK / path).read_text())["placement"]["super_exclusion_zone"]
            self.assertEqual(zone, {"other_set": vz.VILLAGES, "chunk_count": vz.CHUNKS}, path)


if __name__ == "__main__":
    unittest.main()
