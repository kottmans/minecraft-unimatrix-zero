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

    def test_selector_uses_the_same_words(self):
        source = (REPO / "launcher/release-selector/ReleaseSelector.java").read_text()
        self.assertIn(f'"{NEEDED}"', source)


if __name__ == "__main__":
    unittest.main()
