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

PACK = b'name = "x"\nversion = "1.0.0"\n[versions]\nminecraft = "26.3"\nfabric = "0.20.1"\n'


def mmc(minecraft="26.3", fabric="0.20.1"):
    return json.dumps({"components": [
        {"uid": "net.minecraft", "version": minecraft},
        {"uid": "net.fabricmc.intermediary", "version": minecraft},
        {"uid": "net.fabricmc.fabric-loader", "version": fabric},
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
        self.assertIn("stable-commit.txt?ref=main", command)

    def test_no_machine_specific_settings(self):
        text = pkg.instance_cfg()
        for key in ("JavaPath", "OverrideJavaLocation", "uuid", "InstanceAccountId", "totalTimePlayed"):
            self.assertNotIn(key, text)

    def test_unsafe_selector_rejected(self):
        with self.assertRaises(PackagingError):
            pkg.instance_cfg('https://example.invalid/"x')


class RuntimeTest(unittest.TestCase):
    def test_matching_runtime(self):
        self.assertEqual(pkg.check_runtime(PACK, mmc()), {"minecraft": "26.3", "fabric": "0.20.1"})

    def test_mismatch_rejected(self):
        with self.assertRaisesRegex(PackagingError, "fabric-loader"):
            pkg.check_runtime(PACK, mmc(fabric="0.20.0"))
        with self.assertRaisesRegex(PackagingError, "net.minecraft"):
            pkg.check_runtime(PACK, mmc(minecraft="26.2"))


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
