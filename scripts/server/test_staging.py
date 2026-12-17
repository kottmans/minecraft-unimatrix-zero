"""Offline tests for staging.py. Run: python3 -m unittest discover -s scripts/server"""

import argparse
import contextlib
import hashlib
import io
import json
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import staging
from staging import StagingError

H512 = "a" * 128


def metadata(filename, side="both", url=None, project="P1", hash_value=H512):
    url = url or f"https://cdn.modrinth.com/data/{project}/versions/V/{filename}"
    return (f'name = "{filename}"\nfilename = "{filename}"\nside = "{side}"\n\n'
            f'[download]\nurl = "{url}"\nhash-format = "sha512"\nhash = "{hash_value}"\n\n'
            f'[update.modrinth]\nmod-id = "{project}"\nversion = "V"\n').encode()


def cf_metadata(filename, side="both", project=11, file_id="9345442", fmt="sha1", hash_value="b" * 40,
                mode="metadata:curseforge"):
    """packwiz's CurseForge form: no URL, the file pinned by ID and SHA-1."""
    return (f'name = "{filename}"\nfilename = "{filename}"\nside = "{side}"\n\n'
            f'[download]\nhash-format = "{fmt}"\nhash = "{hash_value}"\nmode = "{mode}"\n\n'
            f'[update]\n[update.curseforge]\nfile-id = {file_id}\nproject-id = {project}\n').encode()


def pack(files, extra_index="", tree_extra=(), versions='minecraft = "1.21.1"\nneoforge = "21.1.268"\n'):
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


def jar(*mod_ids, depends="", nested=None, manifest="", extra=None):
    """A NeoForge JAR; `depends` is the TOML of its [[dependencies]] entries."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        if manifest:
            archive.writestr("META-INF/MANIFEST.MF", f"Manifest-Version: 1.0\r\n{manifest}\r\n")
        if nested:
            archive.writestr("META-INF/jarjar/inner.jar", nested)
        if mod_ids:
            mods = "".join(f'[[mods]]\nmodId = "{m}"\nversion = "1.0"\n' for m in mod_ids)
            archive.writestr("META-INF/neoforge.mods.toml", f'modLoader = "javafml"\n{mods}{depends}')
        if extra:
            archive.writestr(extra, "{}")
    return buffer.getvalue()


def needs(owner, mod_id, kind="required", side="BOTH"):
    return f'[[dependencies.{owner}]]\nmodId = "{mod_id}"\ntype = "{kind}"\nversionRange = "[1,)"\nside = "{side}"\n'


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
        self.assertEqual(plan["runtime"], {"minecraft": "1.21.1", "neoforge": "21.1.268"})

    def test_client_resource_pack_excluded(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar", project="A"),
                           "resourcepacks/r.pw.toml": metadata("r.zip", "client", project="R")})
        plan = staging.plan_release(read, tree)
        self.assertEqual([r["filename"] for r in plan["server"]], ["a.jar"])
        self.assertEqual([r["filename"] for r in plan["excluded"]], ["r.zip"])

    def test_rejects_server_side_pack_and_other_directories(self):
        read, tree = pack({"resourcepacks/r.pw.toml": metadata("r.zip", "both")})
        with self.assertRaisesRegex(StagingError, "must be client-side"):
            staging.plan_release(read, tree)
        read, tree = pack({"config/x.pw.toml": metadata("x.jar")})
        with self.assertRaisesRegex(StagingError, "only mods/, resourcepacks/"):
            staging.plan_release(read, tree)

    def test_rejects_tampered_index(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")})
        files = {"pack.toml": read("pack.toml"), "index.toml": read("index.toml") + b"\n"}
        with self.assertRaisesRegex(StagingError, "does not match the hash in pack.toml"):
            staging.plan_release(lambda p: files.get(p) or read(p), tree)

    def test_rejects_tampered_metadata(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")})
        with self.assertRaisesRegex(StagingError, "does not match index.toml"):
            staging.plan_release(lambda p: metadata("b.jar") if p == "mods/a.pw.toml" else read(p), tree)

    def test_curseforge_metadata_resolves_pinned_cdn_url(self):
        name = "Cinematic Interaction-NeoForge-1.21.1-0.18.30.jar"
        read, tree = pack({"mods/c.pw.toml": cf_metadata(name, project=1743441),
                           "mods/w.pw.toml": cf_metadata("w.jar", "client", project=1757481, file_id="9613436")})
        plan = staging.plan_release(read, tree)
        [record] = plan["server"]
        self.assertEqual(record["url"], "https://mediafilez.forgecdn.net/files/9345/442/"
                                        "Cinematic%20Interaction-NeoForge-1.21.1-0.18.30.jar")
        self.assertEqual((record["hash_format"], record["hash"]), ("sha1", "b" * 40))
        self.assertEqual((record["curseforge_project"], record["curseforge_file"]), (1743441, 9345442))
        self.assertIsNone(record["modrinth_project"])
        self.assertEqual([r["filename"] for r in plan["excluded"]], ["w.jar"])

    def test_rejects_malformed_curseforge_metadata(self):
        cases = {
            "numeric project-id and file-id": [cf_metadata("a.jar", file_id='"9345442"'),
                                               cf_metadata("a.jar", file_id="0"),
                                               cf_metadata("a.jar", project="true")],
            "hash format 'sha512' for a CurseForge": [cf_metadata("a.jar", fmt="sha512", hash_value=H512)],
            "malformed sha1": [cf_metadata("a.jar", hash_value="b" * 39)],
            "unsupported download mode": [cf_metadata("a.jar", mode="metadata:other")],
        }
        for message, entries in cases.items():
            for entry in entries:
                read, tree = pack({"mods/a.pw.toml": entry})
                with self.assertRaisesRegex(StagingError, message):
                    staging.plan_release(read, tree)

    def test_url_downloads_still_need_modrinth_and_a_strong_hash(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar", url="https://mediafilez.forgecdn.net/files/1/2/a.jar")})
        with self.assertRaisesRegex(StagingError, "allowed HTTPS host"):
            staging.plan_release(read, tree)
        weak = metadata("a.jar").replace(b'"sha512"', b'"sha1"').replace(H512.encode(), b"b" * 40)
        read, tree = pack({"mods/a.pw.toml": weak})
        with self.assertRaisesRegex(StagingError, "hash format 'sha1' for a URL"):
            staging.plan_release(read, tree)

    def test_rejects_duplicate_curseforge_projects(self):
        read, tree = pack({"mods/a.pw.toml": cf_metadata("a.jar", project=7),
                           "mods/b.pw.toml": cf_metadata("b.jar", "client", project=7)})
        with self.assertRaisesRegex(StagingError, "duplicate CurseForge project 7"):
            staging.plan_release(read, tree)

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

    def test_client_config_files_checked_and_excluded(self):
        config = b'{"enable_telemetry": false}\n'
        extra = ('[[files]]\nfile = "config/x.json"\nhash = "' + hashlib.sha256(config).hexdigest()
                 + '"\npreserve = true\n')
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")}, extra_index=extra)
        files = {"config/x.json": config}
        plan = staging.plan_release(lambda p: files.get(p) or read(p), tree)
        self.assertEqual([r["filename"] for r in plan["server"]], ["a.jar"])
        with self.assertRaisesRegex(StagingError, "does not match index.toml"):
            staging.plan_release(lambda p: b"tampered" if p == "config/x.json" else read(p), tree)

    def test_tree_files_are_listed_for_the_server_and_must_be_indexed(self):
        tree_file = b'{"tree": 1}'
        extra = f'[[files]]\nfile = "trees/a/x.json"\nhash = "{hashlib.sha256(tree_file).hexdigest()}"\n'
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")}, extra_index=extra, tree_extra=["trees/a/x.json"])
        files = {"trees/a/x.json": tree_file}
        self.assertEqual(staging.plan_release(lambda p: files.get(p) or read(p), tree)["trees"], ["trees/a/x.json"])
        with self.assertRaisesRegex(StagingError, "trees/ files missing from the index"):
            staging.plan_release(lambda p: files.get(p) or read(p), [*tree, "trees/a/forgotten.json"])

    def test_rejects_non_metadata_entries_outside_config(self):
        extra = '[[files]]\nfile = "options.txt"\nhash = "' + "0" * 64 + '"\n'
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")}, extra_index=extra)
        with self.assertRaisesRegex(StagingError, "only config/ files"):
            staging.plan_release(read, tree)

    def test_rejects_duplicate_projects(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar", project="X"),
                           "mods/b.pw.toml": metadata("b.jar", project="X")})
        with self.assertRaisesRegex(StagingError, "duplicate Modrinth project"):
            staging.plan_release(read, tree)

    def test_rejects_other_loaders(self):
        read, tree = pack({"mods/a.pw.toml": metadata("a.jar")},
                          versions='minecraft = "1.21.1"\nfabric = "0.16.0"\n')
        with self.assertRaisesRegex(StagingError, "exactly minecraft and neoforge"):
            staging.plan_release(read, tree)


class ModSetTest(unittest.TestCase):
    def test_nested_mods_and_builtins_satisfy_dependencies(self):
        outer = staging.inspect_jar(jar("outer", depends=needs("outer", "minecraft") + needs("outer", "neoforge")
                                        + needs("outer", "inner_lib"), nested=jar("inner_lib")), "o")
        self.assertEqual(outer["provides"], {"outer", "inner_lib"})
        self.assertEqual(staging.check_mod_set([("outer.jar", outer)]), [])

    def test_reports_missing_dependency_duplicates_and_fabric_mods(self):
        a = staging.inspect_jar(jar("a", depends=needs("a", "absent")), "a")
        b = staging.inspect_jar(jar("a"), "b")
        c = staging.inspect_jar(jar(extra="fabric.mod.json"), "c")
        self.assertIsNone(c)
        errors = staging.check_mod_set([("a.jar", a), ("b.jar", b), ("c.jar", c)])
        self.assertTrue(any("missing mod IDs absent" in e for e in errors))
        self.assertTrue(any("duplicate mod ID a" in e for e in errors))
        self.assertTrue(any("not a NeoForge mod" in e for e in errors))

    def test_optional_and_client_only_dependencies_are_not_required(self):
        info = staging.inspect_jar(jar("a", depends=needs("a", "x", kind="optional") + needs("a", "y", side="CLIENT")), "a")
        self.assertEqual(info["depends"], [])

    def test_library_jars_are_accepted_without_mod_ids(self):
        library = staging.inspect_jar(jar(manifest="FMLModType: LIBRARY"), "kotlin")
        self.assertEqual((library["ids"], staging.check_mod_set([("kotlin.jar", library)])), ([], []))

    def test_several_mods_in_one_jar(self):
        info = staging.inspect_jar(jar("fabric_api", "forgified_fabric_api"), "f")
        self.assertEqual(info["ids"], ["fabric_api", "forgified_fabric_api"])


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

    def test_mod_listing_parsing(self):
        listing = ("Mod List: \n\x1b[0m• runes-neoforge-1.3.2+1.21.1.jar : runes (1.3.2+1.21.1) - 1 [locator: {mods folder "
                   "locator at /data/mods}, reader: mod manifest]\n\x1b[0m• api.jar : fabric_api (0.1+x) - 2 [parent: a.jar, "
                   "locator: jarinjar, reader: mod manifest]\n\x1b[0m")
        self.assertEqual(staging.loaded_mod_ids(listing), (2, {"runes", "fabric_api"}))
        self.assertEqual(staging.loaded_mod_ids("Unknown command"), (0, set()))


class RestoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def archive(self, members, name="backup.tar.gz", mode="w:gz"):
        path = self.root / name
        with tarfile.open(path, mode) as tar:
            for member, data in members.items():
                info = tarfile.TarInfo(member)
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        (self.root / f"{name}.sha256").write_text(f"{digest}  {name}\n")
        return path

    def test_checksum_verified_and_tampering_rejected(self):
        path = self.archive({"./world/level.dat": b"x"})
        self.assertEqual(len(staging.verify_archive_checksum(path)), 64)
        with path.open("ab") as handle:
            handle.write(b"tampered")
        with self.assertRaisesRegex(StagingError, "does not match its checksum"):
            staging.verify_archive_checksum(path)

    def test_missing_checksum_rejected(self):
        path = self.archive({"./world/level.dat": b"x"})
        (self.root / "backup.tar.gz.sha256").unlink()
        with self.assertRaisesRegex(StagingError, "checksum file not found"):
            staging.verify_archive_checksum(path)

    def test_extract_rejects_path_traversal(self):
        path = self.archive({"../escape.txt": b"x"})
        target = self.root / "data"
        target.mkdir()
        with self.assertRaises(StagingError):
            staging.extract_archive(path, target)
        self.assertFalse((self.root / "escape.txt").exists())

    def test_extract_and_read_properties(self):
        path = self.archive({"./world/level.dat": b"x", "./server.properties": b"level-name=a\nlevel-name=world\n"})
        target = self.root / "data"
        target.mkdir()
        staging.extract_archive(path, target)
        self.assertTrue((target / "world" / "level.dat").is_file())
        self.assertEqual(staging.server_property(target, "level-name"), "world")
        self.assertIsNone(staging.server_property(target, "missing"))

    @unittest.skipUnless("zst" in tarfile.TarFile.OPEN_METH, "tarfile has no zstd support")
    def test_extract_nested_zstd_archive(self):
        prefix = "/mnt/user/appdata/minecraft"
        path = self.archive({f"{prefix}/server.properties": b"level-name=world\n",
                             f"{prefix}/world/level.dat": b"x"}, "minecraft.tar.zst", "w:zst")
        staging.verify_archive_checksum(path)
        target = self.root / "extracted"
        target.mkdir()
        staging.extract_archive(path, target)
        root = staging.find_data_root(target)
        self.assertEqual(root.relative_to(target).as_posix(), prefix.lstrip("/"))
        self.assertTrue((root / "world" / "level.dat").is_file())

    def test_join_pattern(self):
        log = ("[12:00:00] [Server thread/INFO]: System Chat: Steve joined the game\n"
               "[12:00:01] [Server thread/INFO]: Alex joined the game\n"
               "[12:00:02] [Server thread/INFO]: <Steve> we joined the game\n"
               "[12:00:03] [Server thread/INFO]: System Chat: Steve left the game\n")
        self.assertEqual(len(staging.JOINED.findall(log)), 2)

    def test_find_data_root(self):
        for relative in ("a/server.properties", "a/backups/old/server.properties"):
            (self.root / relative).parent.mkdir(parents=True, exist_ok=True)
            (self.root / relative).write_text("level-name=world\n")
        self.assertEqual(staging.find_data_root(self.root), self.root / "a")
        (self.root / "b").mkdir()
        (self.root / "b" / "server.properties").write_text("")
        with self.assertRaisesRegex(StagingError, "more than one"):
            staging.find_data_root(self.root)
        with self.assertRaisesRegex(StagingError, "no server.properties"):
            staging.find_data_root(self.root / "a" / "backups" / "missing")


class StageTest(unittest.TestCase):
    """`stage` on a small repository with two releases."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo, self.cache = self.root / "repo", self.root / "cache"
        self.repo.mkdir()
        staging.git(self.repo, "init", "-q")
        self.first = self.release("1.0.0", {"a.jar": jar("a"), "gone.jar": jar("gone")}, {
            "trees/t.json": b"old", "server/config/same.toml": b"same", "server/config/x.toml": b"1",
            "server/datapacks/fixes/pack.mcmeta": b"{}"})
        self.second = self.release("1.1.0", {"a.jar": jar("a"), "b.jar": jar("b")}, {
            "trees/t.json": b"new", "server/config/same.toml": b"same", "server/config/x.toml": b"2",
            "server/config/new/y.toml": b"3", "server/datapacks/fixes/pack.mcmeta": b"{ }"})

    def release(self, version, jars, files, versions='minecraft = "1.21.1"\nneoforge = "21.1.268"\n'):
        staging.git(self.repo, "rm", "-rq", "--ignore-unmatch", ".")
        metafiles = {}
        for name, data in jars.items():
            value = hashlib.sha512(data).hexdigest()
            target = self.cache / "sha512" / value
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            metafiles[f"mods/{name}.pw.toml"] = metadata(name, project=name, hash_value=value)
        index = "".join(f'[[files]]\nfile = "{path}"\nhash = "{hashlib.sha256(data).hexdigest()}"\n'
                        for path, data in files.items() if path.startswith("trees/"))
        read, _ = pack(metafiles, extra_index=index, versions=versions)
        manifest = read("pack.toml").replace(b'version = "1"', f'version = "{version}"'.encode())
        for path, data in {**metafiles, **files, "index.toml": read("index.toml"), "pack.toml": manifest}.items():
            (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / path).write_bytes(data)
        staging.git(self.repo, "add", ".")
        staging.git(self.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", version)
        return staging.git(self.repo, "rev-parse", "HEAD").decode().strip()

    def stage(self, commit, previous=None, name="artifact"):
        output = self.root / name
        with mock.patch.object(staging, "repository_root", lambda: self.repo), contextlib.redirect_stdout(io.StringIO()):
            staging.command_stage(argparse.Namespace(commit=commit, previous=previous, output=output, cache=self.cache))
        return output

    def names(self, artifact):
        return {p.relative_to(artifact).as_posix() for p in artifact.rglob("*") if p.is_file()}

    def test_artifact_holds_trees_and_data_packs(self):
        artifact = self.stage(self.second)
        self.assertEqual(self.names(artifact), {"mods/a.jar", "mods/b.jar", "trees/t.json", "datapacks/fixes/pack.mcmeta",
                                                "server-manifest.json", "SHA512SUMS"})
        manifest = staging.load_manifest(artifact / "server-manifest.json")
        self.assertEqual(staging.expected_extras(manifest, "trees"), {"trees/t.json": hashlib.sha512(b"new").hexdigest()})
        staging.check_extras(manifest, artifact)
        (artifact / "trees" / "t.json").write_bytes(b"changed")
        with self.assertRaisesRegex(StagingError, "trees/ does not match"):
            staging.check_extras(manifest, artifact)

    def test_package_describes_both_releases_and_only_changed_settings(self):
        artifact = self.stage(self.second, self.first)
        self.assertEqual(self.names(artifact) - self.names(self.stage(self.second, name="plain")),
                         {"config/x.toml", "config/new/y.toml", "PREVIOUS_SHA512SUMS", "VERSIONS", "deploy.sh"})
        self.assertEqual((artifact / "VERSIONS").read_text(), "1.0.0 1.1.0\n")
        def listed(name):
            return {path: value for value, path in (line.split("  ", 1) for line in (artifact / name).read_text().splitlines())}
        self.assertEqual(set(listed("PREVIOUS_SHA512SUMS")),
                         {"mods/a.jar", "mods/gone.jar", "trees/t.json", "datapacks/fixes/pack.mcmeta"})
        self.assertEqual(listed("PREVIOUS_SHA512SUMS")["trees/t.json"], hashlib.sha512(b"old").hexdigest())
        for path, value in listed("SHA512SUMS").items():
            self.assertEqual(hashlib.sha512((artifact / path).read_bytes()).hexdigest(), value)
        self.assertEqual(set(listed("SHA512SUMS")), self.names(artifact) - {"SHA512SUMS", "server-manifest.json"})

    def test_package_rejects_the_same_release_and_another_platform(self):
        with self.assertRaisesRegex(StagingError, "same commit"):
            self.stage(self.second, self.second)
        other = self.release("2.0.0", {"a.jar": jar("a")}, {}, 'minecraft = "1.21.1"\nneoforge = "21.1.300"\n')
        with self.assertRaisesRegex(StagingError, "cannot change that"):
            self.stage(other, self.second)
        self.assertFalse((self.root / "artifact").exists())


class DatapackTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        self.data = Path(self.temp.name) / "data"
        pack_dir = self.repo / "server" / "datapacks" / "demo"
        (pack_dir / "data" / "minecraft" / "worldgen" / "noise").mkdir(parents=True)
        (pack_dir / "pack.mcmeta").write_text('{"pack": {"pack_format": 48}}')
        (pack_dir / "data" / "minecraft" / "worldgen" / "noise" / "temperature.json").write_text('{"base_octave": -11}')
        (self.repo / "server" / "datapacks" / "nopack").mkdir()
        (self.repo / "server" / "datapacks" / "nopack" / "readme.txt").write_text("x")
        # an uncommitted file must not be copied: datapacks come from the commit
        for args in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "t"]):
            staging.git(self.repo, *args)
        (pack_dir / "untracked.json").write_text("{}")
        self.commit = staging.git(self.repo, "rev-parse", "HEAD").decode().strip()

    def tearDown(self):
        self.temp.cleanup()

    def test_copies_tracked_files_into_world_datapacks(self):
        names = staging.apply_datapacks(self.repo, self.commit, self.data, ["server/datapacks/demo/"])
        self.assertEqual(names, ["demo"])
        root = self.data / "world" / "datapacks" / "demo"
        self.assertTrue((root / "pack.mcmeta").is_file())
        self.assertEqual((root / "data/minecraft/worldgen/noise/temperature.json").read_text(), '{"base_octave": -11}')
        self.assertFalse((root / "untracked.json").exists())

    def test_rejects_paths_outside_datapacks_and_missing_pack_mcmeta(self):
        for path in ["server/config", "server/datapacks", "server/datapacks/demo/data", "../demo"]:
            with self.assertRaises(StagingError):
                staging.apply_datapacks(self.repo, self.commit, self.data, [path])
        with self.assertRaises(StagingError):
            staging.apply_datapacks(self.repo, self.commit, self.data, ["server/datapacks/nopack"])

    def test_level_type_pattern(self):
        for good in ["wover:normal", "unimatrix:spaced", "minecraft:large_biomes"]:
            self.assertTrue(staging.LEVEL_TYPE.fullmatch(good))
        for bad in ["normal", "wover:normal;rm", "Wover:Normal", "a:b c"]:
            self.assertFalse(staging.LEVEL_TYPE.fullmatch(bad))


if __name__ == "__main__":
    unittest.main()
