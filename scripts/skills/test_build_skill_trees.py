"""Offline tests for the skill trees. Run: python3 -m unittest discover -s scripts/skills"""

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_skill_trees as gen
import capstones
import trees as design


class SkillTreeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trees = design.trees()
        cls.built = [(t, gen.build(t)) for t in cls.trees]

    def test_generated_files_match_the_designs(self):
        for path, text in gen.outputs().items():
            with self.subTest(path=path.name):
                self.assertEqual(path.read_text(encoding="utf-8"), text, "run build_skill_trees.py")

    def test_every_skill_can_be_reached_from_the_root(self):
        for tree, b in self.built:
            links = {}
            for a, c in b.connections["normal"]["bidirectional"]:
                links.setdefault(a, set()).add(c)
                links.setdefault(c, set()).add(a)
            seen, todo = {"root"}, ["root"]
            while todo:
                for n in links[todo.pop()] - seen:
                    seen.add(n)
                    todo.append(n)
            self.assertEqual(seen, set(b.skills), tree.id)

    def test_a_player_can_afford_a_capstone_but_not_everything(self):
        for tree, b in self.built:
            total = sum(n.cost for n in b.nodes.values())
            shortest = 1 + tree.lead + tree.segments * (2 + 4 + 2) + 3
            self.assertLess(shortest, tree.points, tree.id)
            self.assertLess(tree.points, total * 0.75, tree.id)

    def test_crossroads_and_capstones_exclude_each_other(self):
        for tree, b in self.built:
            pairs = {frozenset(p) for p in b.connections["exclusive"]["bidirectional"]}
            self.assertEqual(len(b.crossroads), len(tree.branches) * tree.segments)
            for p in b.crossroads:
                self.assertIn(frozenset(p), pairs)
            self.assertEqual(len(pairs), len(b.crossroads) + len(b.capstones) * (len(b.capstones) - 1) // 2)

    def test_progress_is_slow_but_starts_quickly(self):
        for tree in self.trees:
            costs = gen.level_costs(tree)
            self.assertEqual(costs, sorted(costs), tree.id)
            self.assertLess(gen.hours_to(tree, 10), 1.5, tree.id)
            self.assertGreaterEqual(tree.hours, 60, tree.id)
            self.assertAlmostEqual(sum(costs) / tree.rate, tree.hours, delta=1)

    def test_every_capstone_tag_has_a_function(self):
        text = json.dumps([json.loads(t) for p, t in gen.outputs().items() if p.suffix == ".json"])
        given = set(re.findall(r'"unimatrix\.(\w+)"', text))
        self.assertTrue(given)
        self.assertEqual(given, capstones.used_tags())

    def test_limits_are_enforced(self):
        with self.assertRaisesRegex(ValueError, "above the limit"):
            gen.check_design(self.trees, design.ATTRIBUTES, {**design.LIMITS, "minecraft:generic.max_health": 1})

    def test_no_free_points(self):
        tags = {k: set(v) for k, v in design.ITEM_TAGS.items()}
        for cheap in ("wooden_shovel", "stone_sword", "golden_boots", "leather_helmet"):
            self.assertIn(f"minecraft:{cheap}", tags["crafting/basic"])
        # Things that can be taken apart and made again.
        for item in ("minecraft:cake", "minecraft:pumpkin_pie", "farmersdelight:apple_pie", "minecraft:dried_kelp"):
            for name in ("cooking/crafted_meals", "cooking/cooked", "alchemy/ingredients"):
                self.assertNotIn(item, tags[name])
        by_id = {t.id: json.dumps(t.sources) for t in self.trees}
        self.assertNotIn("brewed_potion", by_id["alchemy"])
        self.assertNotIn("ancient_debris", by_id["nether_end"])
        for tree in ("mining", "nether_end"):
            self.assertIn("!silk", by_id[tree])

    def test_kills_are_protected_from_farms(self):
        for tree in self.trees:
            for s in tree.sources:
                if s["type"] == "puffish_skills:kill_entity":
                    self.assertEqual(s["data"]["anti_farming"], design.ANTI_FARM, tree.id)


if __name__ == "__main__":
    unittest.main()
