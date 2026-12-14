"""Offline tests for staging.py. Run: python3 -m unittest discover -s scripts/server"""

import hashlib
import io
import json
import unittest
import zipfile

import staging
from staging import StagingError

H512 = "a" * 128


def metadata(filename, side="both", url=None, project="P1", hash_value=H512):
    url = url or f"https://cdn.modrinth.com/data/{project}/versions/V/{filename}"
    return (f'name = "{filename}"\nfilename = "{filename}"\nside = "{side}"\n\n'
            f'[download]\nurl = "{url}"\nhash-format = "sha512"\nhash = "{hash_value}"\n\n'
            f'[update.modrinth]\nmod-id = "{project}"\nversion = "V"\n').encode()


def pack(files, extra_index="", tree_extra=(), versions='minecraft = "26.3"\nfabric = "0.20.1"\n'):
    """Build a read() callable and tree listing for a synthetic commit."""
    contents = dict(files)
    lines = ['hash-format = "sha256"\n']
    for path, data in files.items():
        lines.append(f'[[files]]\nfile = "{path}"\nhash = "{hashlib.sha256(data).hexdigest()}"\nmetafile = true\n')
    index = ("".join(lines) + extra_index).encode()
    contents["index.toml"] = index
    contents["pack.toml"] = (f'name = "T"\nversion = "1"\n[index]\nfile = "index.toml"\nhash-format = "sha256"\n'
                             f'hash = "{hashlib.sha256(index).hexdigest()}"\n[versions]\n{versions}').encode()
    return contents.__getitem__, [*files, *tree_extra]


def jar(mod, nested=None):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        if nested:
            mod = {**mod, "jars": [{"file": "META-INF/jars/inner.jar"}]}
            archive.writestr("META-INF/jars/inner.jar", nested)
        archive.writestr("fabric.mod.json", json.dumps(mod))
    return buffer.getvalue()


class PlanReleaseTest(unittest.TestCase):
    def test_selects_server_side_and_excludes_client(self):
        read, tree = pack({
            "mods/a.pw.toml": metadata("a.jar", "both", project="A"),
            "mods/b.pw.toml": metadata("b.jar", "server", project="B"),
            "mods/c.pw.toml": metadata("c.jar", "client", project="C"),
        })
        plan = staging.plan_release(read, tree)
        self.assertEqual([r["filename"] for r in plan["server"]], ["a.jar", "b.jar"])
        self.assertEqual([r["filename"] for r in plan["excluded"]], ["c.jar"])
        self.assertEqual(plan["runtime"], {"minecraft": "26.3", "fabric": "0.20.1"})

    def test_rejects_tampered_index(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")})
        files = {"pack.toml": read("pack.toml"), "index.toml": read("index.toml") + b"\n"}
        with self.assertRaisesRegex(StagingError, "does not match the hash in pack.toml"):
            staging.plan_release(lambda p: files.get(p) or read(p), tree)

    def test_rejects_tampered_metadata(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")})
        with self.assertRaisesRegex(StagingError, "does not match index.toml"):
            staging.plan_release(lambda p: metadata("b.jar") if p == "mods/a.pw.toml" else read(p), tree)

    def test_rejects_disallowed_download_urls(self):
        for url in ("https://example.com/a.jar", "http://cdn.modrinth.com/a.jar",
                    "https://user@cdn.modrinth.com/a.jar", "https://cdn.modrinth.com:8443/a.jar"):
            read, tree = pack({"mods/a.pw.toml": metadata("a.jar", url=url)})
            with self.assertRaisesRegex(StagingError, "allowed HTTPS host"):
                staging.plan_release(read, tree)

    def test_rejects_unsafe_filenames(self):
        for name in ("../a.jar", "sub/a.jar", "a.zip", ".hidden.jar"):
            read, tree = pack({"mods/a.pw.toml": metadata(name)})
            with self.assertRaisesRegex(StagingError, "unsafe or non-JAR"):
                staging.plan_release(read, tree)

    def test_rejects_unindexed_metadata(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")}, tree_extra=["mods/z.pw.toml"])
        with self.assertRaisesRegex(StagingError, "missing from the index"):
            staging.plan_release(read, tree)

    def test_rejects_non_metadata_entries(self):
        extra = '[[files]]\nfile = "config/x.json"\nhash = "' + "0" * 64 + '"\n'
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")}, extra_index=extra)
        with self.assertRaisesRegex(StagingError, "non-metadata"):
            staging.plan_release(read, tree)

    def test_rejects_duplicate_projects(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar", project="X"),
                           "mods/b.pw.toml": metadata("b.jar", project="X")})
        with self.assertRaisesRegex(StagingError, "duplicate Modrinth project"):
            staging.plan_release(read, tree)

    def test_rejects_other_loaders(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")},
                          versions='minecraft = "26.3"\nfabric = "0.20.1"\nquilt = "1"\n')
        with self.assertRaisesRegex(StagingError, "exactly minecraft and fabric"):
            staging.plan_release(read, tree)


class ModSetTest(unittest.TestCase):
    def test_nested_provides_and_builtins_satisfy_dependencies(self):
        inner = jar({"id": "inner-lib"})
        outer = staging.inspect_jar(jar({"id": "outer", "depends": {"minecraft": "*", "inner-lib": "*"}}, inner), "o")
        self.assertIn("inner-lib", outer["provides"])
        self.assertEqual(staging.check_mod_set([("outer.jar", outer)]), ([], []))

    def test_reports_missing_dependency_and_duplicates(self):
        a = staging.inspect_jar(jar({"id": "a", "depends": {"absent": "*"}}), "a")
        b = staging.inspect_jar(jar({"id": "a"}), "b")
        errors, _ = staging.check_mod_set([("a.jar", a), ("b.jar", b), ("c.jar", None)])
        self.assertTrue(any("missing mod IDs absent" in e for e in errors))
        self.assertTrue(any("duplicate Fabric mod ID a" in e for e in errors))
        self.assertTrue(any("not a Fabric mod" in e for e in errors))

    def test_client_environment_is_warning_and_ignored_for_dependencies(self):
        client = staging.inspect_jar(jar({"id": "c", "environment": "client", "depends": {"x": "*"}}), "c")
        errors, warnings = staging.check_mod_set([("c.jar", client)])
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)


class VerifyTest(unittest.TestCase):
    def test_parses_runbook_listing_and_compares(self):
        listing = (f"{'1' * 128}  /mnt/user/appdata/minecraft/mods/a.jar\n"
                   f"{'2' * 128}  /mnt/user/appdata/minecraft/mods/b.jar\n"
                   f"\\{'3' * 128}  /data/mods/odd\\\\name.jar\n")
        actual = staging.parse_sha512sum(listing)
        self.assertEqual(set(actual), {"a.jar", "b.jar", "odd\\name.jar"})
        expected = {"a.jar": "1" * 128, "b.jar": "f" * 128, "c.jar": "4" * 128}
        self.assertEqual(staging.compare(expected, actual), (["c.jar"], ["odd\\name.jar"], ["b.jar"]))

    def test_rejects_malformed_listing(self):
        with self.assertRaisesRegex(StagingError, "not sha512sum output"):
            staging.parse_sha512sum("abc  mods/a.jar\n")

    def test_fabric_log_parsing(self):
        log = ("[main/INFO]: Loading 4 mods:\n\t- fabricloader 0.20.1\n\t- outer 1.0\n"
               "\t   \\-- inner-lib 2.0\n\t- java 25\n[main/INFO]: next\n")
        self.assertEqual(staging.loaded_mod_ids(log), (4, {"fabricloader", "outer", "inner-lib", "java"}))


if __name__ == "__main__":
    unittest.main()
