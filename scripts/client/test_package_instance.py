"""Offline tests for package_instance.py. Run: python3 -m unittest test_package_instance"""

import configparser
import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

import package_instance as pkg
from package_instance import PackagingError

PACK = b'name = "x"\nversion = "1.0.0"\n[versions]\nminecraft = "1.21.1"\nneoforge = "21.1.268"\n'


def mmc(minecraft="1.21.1", neoforge="21.1.268"):
    return json.dumps({"components": [
        {"uid": "net.minecraft", "version": minecraft},
        {"uid": "net.neoforged", "version": neoforge},
    ], "formatVersion": 1}).encode()


class InstanceConfigTest(unittest.TestCase):
    def test_pre_launch_command_uses_stable_selector(self):
        text = pkg.instance_cfg()
        parser = configparser.ConfigParser(interpolation=None)
        parser.optionxform = str
        parser.read_string(text)
        general = parser["General"]
        self.assertEqual(general["OverrideCommands"], "true")
        command = general["PreLaunchCommand"]
        self.assertTrue(command.startswith('"\\"$INST_JAVA\\" -jar \\"$INST_MC_DIR/release-selector.jar\\"'))
        self.assertIn(pkg.STABLE_SELECTOR, command)
        self.assertIn("stable-1.21.1.txt?ref=main", command)

    def test_light_package_switches_mods_off(self):
        def mod(text, optional="true"):
            return f'name = "x"\n[option]\noptional = {optional}\ndescription = "{text}"\n'.encode()
        mods = {"mods/a.pw.toml": mod("Pretty."), "mods/b.pw.toml": mod("Needed to join Unimatrix Zero. B."),
                "mods/c.pw.toml": b'name = "server only"\n'}
        files = json.loads(pkg.switched_off(mods, ("a",)))["cachedFiles"]
        self.assertEqual(files, {"mods/a.pw.toml": {"isOptional": True, "optionValue": False},
                                 "mods/b.pw.toml": {"isOptional": True, "optionValue": True}})
        for wrong in ("b", "c", "gone"):
            with self.assertRaises(PackagingError):
                pkg.switched_off(mods, (wrong,))
        text = pkg.instance_cfg(memory_mb=4096)
        self.assertIn("\nOverrideMemory=true\nMinMemAlloc=512\nMaxMemAlloc=4096\n", text)
        self.assertNotIn("Mem", pkg.instance_cfg())

    def test_server_list_is_what_minecraft_writes(self):
        # The same bytes Minecraft 1.21.1 saves for one server added by hand, apart from its "hidden" flag.
        self.assertEqual(pkg.server_list("A", "b.c"),
                         b"\x0a\x00\x00\x09\x00\x07servers\x0a\x00\x00\x00\x01"
                         b"\x08\x00\x02ip\x00\x03b.c\x08\x00\x04name\x00\x01A\x00\x00")
        self.assertIn(b"mc.unimatrixzero.world", pkg.server_list())

    def test_no_machine_specific_settings(self):
        text = pkg.instance_cfg()
        for key in ("JavaPath", "OverrideJavaLocation", "uuid", "InstanceAccountId", "totalTimePlayed"):
            self.assertNotIn(key, text)

    def test_unsafe_selector_rejected(self):
        with self.assertRaises(PackagingError):
            pkg.instance_cfg('https://example.invalid/"x')


class RuntimeTest(unittest.TestCase):
    def test_matching_runtime(self):
        self.assertEqual(pkg.check_runtime(PACK, mmc()), {"minecraft": "1.21.1", "neoforge": "21.1.268"})

    def test_mismatch_rejected(self):
        with self.assertRaisesRegex(PackagingError, "net.neoforged"):
            pkg.check_runtime(PACK, mmc(neoforge="21.1.1"))
        with self.assertRaisesRegex(PackagingError, "net.minecraft"):
            pkg.check_runtime(PACK, mmc(minecraft="1.21"))


class PinnedTest(unittest.TestCase):
    def test_wrong_bytes_rejected(self):
        with self.assertRaisesRegex(PackagingError, "pinned SHA-256"):
            pkg.verify_pinned("packwiz-installer.jar", b"not the installer")

    def test_corrupt_cache_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            name = "packwiz-installer-bootstrap.jar"
            (Path(tmp) / f"{pkg.PINNED[name][1]}.jar").write_bytes(b"tampered")
            with self.assertRaises(PackagingError):
                pkg.fetch_pinned(name, Path(tmp))


class ZipTest(unittest.TestCase):
    def test_deterministic_and_sorted(self):
        entries = {"minecraft/b.jar": b"b", "instance.cfg": b"cfg", "a.txt": b"a"}
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "1.zip", Path(tmp) / "2.zip"
            pkg.write_zip(first, entries)
            pkg.write_zip(second, dict(reversed(list(entries.items()))))
            self.assertEqual(hashlib.sha256(first.read_bytes()).digest(), hashlib.sha256(second.read_bytes()).digest())
            with zipfile.ZipFile(first) as archive:
                self.assertEqual(archive.namelist(), sorted(entries))
                self.assertTrue(all(i.date_time == pkg.ZIP_DATE for i in archive.infolist()))
                self.assertEqual(archive.read("instance.cfg"), b"cfg")


if __name__ == "__main__":
    unittest.main()
