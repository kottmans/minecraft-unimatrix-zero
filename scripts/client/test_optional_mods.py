"""Offline check that players can switch every mod off and can read what it does (DEC-014)."""

import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
NEEDED = "Needed to join Unimatrix Zero."  # also read by ReleaseSelector.java


class OptionalModsTest(unittest.TestCase):
    def test_every_player_mod_can_be_switched_off(self):
        files = [*REPO.glob("mods/*.pw.toml"), *REPO.glob("resourcepacks/*.pw.toml")]
        self.assertTrue(files)
        for path in files:
            mod = tomllib.loads(path.read_text())
            with self.subTest(path.name):
                if mod["side"] == "server":
                    self.assertNotIn("option", mod)
                    continue
                option = mod.get("option", {})
                self.assertTrue(option.get("optional"), "players cannot switch it off")
                self.assertTrue(option.get("default"), "it must be on until a player switches it off")
                description = option.get("description", "")
                self.assertTrue(description.removeprefix(NEEDED).strip(), "no description")
                if mod["side"] == "client":
                    self.assertFalse(description.startswith(NEEDED), "the server does not have this mod")

    def test_updates_never_manage_player_options(self):
        index = tomllib.loads((REPO / "index.toml").read_text())
        files = [entry["file"] for entry in index["files"]]
        self.assertNotIn("options.txt", files)
        self.assertNotIn("servers.dat", files)

    def test_starting_keys_are_set_once_each(self):
        lines = (REPO / "launcher/prism/options.txt").read_text().splitlines()
        self.assertEqual(lines[0], "version:3955")  # Minecraft 1.21.1; without it the game converts old keys
        keys = [line.partition(":")[2] for line in lines[1:]]
        self.assertTrue(all(line.startswith("key_") for line in lines[1:]))
        bound = [key for key in keys if key != "key.keyboard.unknown"]  # unbinding may repeat
        self.assertEqual(len(bound), len(set(bound)))
        self.assertNotIn("key.keyboard.k", keys)  # the skill trees' key

    def test_key_list_matches_the_package(self):
        names = {"`": "grave.accent", "-": "minus", "=": "equal", "none": "unknown"}
        text = (REPO / "docs/KEYBINDINGS.md").read_text().split("## Keys we change")[1].split("\n## ")[0]
        listed = set()
        for line in text.splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) == 6 and cells[5].startswith("`"):
                key = cells[2].split(" (")[0]
                listed.add(f"key_{cells[5].strip('`')}:key.keyboard.{names.get(key, key.lower())}")
        self.assertEqual(listed, set((REPO / "launcher/prism/options.txt").read_text().splitlines()[1:]))

    def test_selector_uses_the_same_words(self):
        source = (REPO / "launcher/release-selector/ReleaseSelector.java").read_text()
        self.assertIn(f'"{NEEDED}"', source)


if __name__ == "__main__":
    unittest.main()
