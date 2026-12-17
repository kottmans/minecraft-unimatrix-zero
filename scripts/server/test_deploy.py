"""Offline tests for deploy.sh against a pretend server. Run: python3 -m unittest discover -s scripts/server

Every failure must leave the mods, settings and world of the old version, and the
world from before the update must still exist somewhere, whatever goes wrong.
"""

import fcntl
import hashlib
import os
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("deploy.sh")

# A stand-in for docker. $FAKE holds its state; $MODE says what goes wrong.
DOCKER = r"""#!/bin/bash
new() { [ -e "$DATA/mods/new.jar" ]; }
log() { echo "$(date -u +%Y-%m-%dT%H:%M:%S.%N) $*" >> "$FAKE/log"; }
case "$1" in
inspect)
  case "$3" in *Running*) cat "$FAKE/running";; *StartedAt*) cat "$FAKE/started";; esac;;
stop)
  echo stop >> "$FAKE/calls"
  case "$MODE" in
    stop-fails) echo "cannot stop" >&2; exit 1;;
    stop-lies) exit 0;;
    new-cannot-stop) if new; then exit 1; fi;;
  esac
  [ "$MODE" = unsaved ] || log "[Server thread/INFO] [minecraft/MinecraftServer]: ThreadedAnvilChunkStorage: All dimensions are saved"
  echo false > "$FAKE/running";;
start)
  [ "$(cat "$FAKE/running")" = true ] && exit 0
  echo start >> "$FAKE/calls"
  if new && [ "$MODE" = no-start ]; then exit 1; fi
  echo true > "$FAKE/running"; echo "$(date -u +%Y-%m-%dT%H:%M:%S.%N)Z" > "$FAKE/started"
  if new; then
    echo "changed by the new version" > "$DATA/world/level.dat"
    echo "changed by the new version" > "$DATA/config/a.toml"
    case "$MODE" in
      never-done|new-cannot-stop) exit 0;;
      unrelated-done) log "[Worker/INFO] [some/Mod]: Unrelated task Done (1s)"; exit 0;;
      crash) echo false > "$FAKE/running"; exit 0;;
      mods-change) echo x > "$DATA/mods/surprise.jar";;
    esac
  fi
  log '[Server thread/INFO] [minecraft/DedicatedServer]: Done (3.578s)! For help, type "help"';;
logs) awk -v since="${3%Z}" '$1 >= since { $1 = ""; print }' "$FAKE/log";;
exec)
  case "$*" in
    *mc-health*)
      if new && [ "$MODE" = unhealthy ]; then exit 1; fi
      if new && [ "$MODE" = crash-after-done ]; then echo false > "$FAKE/running"; fi;;
    *"datapack list enabled"*)
      echo -n "There are 2 data pack(s) enabled: [vanilla (built-in)]"
      for pack in "$DATA"/world/datapacks/*/; do
        if new && [ "$MODE" = pack-off ]; then continue; fi
        echo -n ", [file/$(basename "$pack") (world)]"
      done; echo;;
    *list*) echo "There are 0 of a max of 20 players online: ";;
  esac;;
esac
exit 0
"""

# Stand-ins for other commands that fail when asked to, and otherwise do the real work.
TOOLS = {
    "tar": r"""#!/bin/bash
[ "$MODE" = tar-fails ] && [ "$1" = -cf ] && { : > "$2"; exit 2; }
[ "$MODE" = tar-damaged ] && [ "$1" = -df ] && exit 1
[ -e "$DATA/mods/new.jar" ] && [ "$RESTORE" = fails ] && [ "$1" = -xpf ] && exit 2
exec REAL "$@"
""",
    "cp": r"""#!/bin/bash
[ "$MODE" = cp-fails ] && [ "$1" = -r ] && { echo "No space left on device" >&2; exit 1; }
exec REAL "$@"
""",
    "mv": r"""#!/bin/bash
[ "$MODE" = mv-fails ] && [ "${@: -1}" = "$DATA/trees" ] && [[ "$2" == *"/new/trees" ]] && exit 1
exec REAL "$@"
""",
    "df": r"""#!/bin/bash
[ "$MODE" = no-space ] && { echo header; echo "disk 100 99 1 99% /"; exit 0; }
exec REAL "$@"
""",
}


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def listing(files):
    return "".join(f"{hashlib.sha512(text.encode()).hexdigest()}  {name}\n" for name, text in sorted(files.items()))


def snapshot(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


class DeployTest(unittest.TestCase):
    old = {"mods/same mod+1.jar": "same", "mods/gone.jar": "gone", "mods/updated.jar": "old build",
           "trees/a.json": "old tree", "datapacks/fixes/pack.mcmeta": "{}", "datapacks/fixes/data/x.json": "old",
           "datapacks/retired/pack.mcmeta": "{}"}
    new = {"mods/same mod+1.jar": "same", "mods/new.jar": "new", "mods/updated.jar": "new build",
           "trees/b.json": "new tree", "datapacks/fixes/pack.mcmeta": "{}", "datapacks/fixes/data/y.json": "new",
           "config/sub/new.toml": "setting = 2"}

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.data, self.fake, self.package = root / "minecraft", root / "fake", root / "releases" / "new"
        write(self.data, {(f"world/{n}" if n.startswith("datapacks/") else n): t for n, t in self.old.items()})
        write(self.data, {"world/level.dat": "the world", "world/region/r.0.0.mca": "builds",
                          "world/datapacks/players-own/pack.mcmeta": "{}", "config/a.toml": "setting = 1",
                          "config/luckperms/luckperms-h2-v2.mv.db": "groups", "whitelist.json": "[]",
                          "mods/notes.txt": "not a mod"})
        self.before = snapshot(self.data)
        write(self.package, self.new)
        self.seal()
        write(self.fake, {"running": "true\n", "started": "2026-01-01T00:00:00.0Z\n", "calls": "",
                          "log": '2026-01-01T00:00:01.0 [minecraft/DedicatedServer]: Done (3.5s)! For help, type "help"\n'})
        bin_dir = root / "bin"
        write(bin_dir, {"docker": DOCKER, **{n: t.replace("REAL", shutil.which(n)) for n, t in TOOLS.items()}})
        for tool in bin_dir.iterdir():
            tool.chmod(0o755)
        self.env = {"PATH": f"{bin_dir}:{os.environ['PATH']}", "DATA": str(self.data), "FAKE": str(self.fake),
                    "WAIT": "0", "TRIES": "3", "MODE": "", "RESTORE": ""}

    def seal(self):
        """Write the package's own lists, as staging.py does."""
        write(self.package, {"PREVIOUS_SHA512SUMS": listing(self.old), "VERSIONS": "1.0.0 1.1.0\n",
                             "deploy.sh": SCRIPT.read_text()})
        names = {**self.new, **{n: (self.package / n).read_text() for n in ("PREVIOUS_SHA512SUMS", "VERSIONS", "deploy.sh")}}
        write(self.package, {"SHA512SUMS": listing(names)})

    def deploy(self, mode="", restore=""):
        result = subprocess.run(["bash", str(self.package / "deploy.sh")], text=True, capture_output=True,
                                env={**self.env, "MODE": mode, "RESTORE": restore}, timeout=60)
        self.output = result.stdout + result.stderr
        return result.returncode

    def kept(self):
        found = list(self.package.glob("kept-*"))
        self.assertEqual(len(found), 1, self.output)
        return found[0]

    def calls(self):
        return (self.fake / "calls").read_text().split()

    def assert_saved_world(self):
        with tarfile.open(self.kept() / "before.tar") as tar:
            self.assertEqual(tar.extractfile("world/level.dat").read(), b"the world")
            self.assertEqual(tar.extractfile("world/region/r.0.0.mca").read(), b"builds")

    def assert_as_before(self):
        self.assertEqual(snapshot(self.data), self.before, self.output)

    def test_update_installs_the_release_and_keeps_the_world(self):
        self.assertEqual(self.deploy(), 0, self.output)
        self.assertIn("SERVER IS UP with version 1.1.0", self.output)
        live = snapshot(self.data)
        for name, text in self.new.items():
            self.assertEqual(live[f"world/{name}" if name.startswith("datapacks/") else name], text.encode())
        for name in ("mods/gone.jar", "trees/a.json", "world/datapacks/fixes/data/x.json", "world/datapacks/retired/pack.mcmeta"):
            self.assertNotIn(name, live)
        for name in ("world/region/r.0.0.mca", "world/datapacks/players-own/pack.mcmeta", "mods/notes.txt",
                     "config/luckperms/luckperms-h2-v2.mv.db", "whitelist.json"):
            self.assertEqual(live[name], self.before[name])
        self.assert_saved_world()
        old = snapshot(self.kept() / "old")
        self.assertEqual(old["mods/gone.jar"], b"gone")
        self.assertEqual(old["mods/updated.jar"], b"old build")
        self.assertEqual(self.calls(), ["stop", "start"])

    def test_running_it_twice_changes_nothing(self):
        self.assertEqual(self.deploy(), 0, self.output)
        after = snapshot(self.data)
        self.assertEqual(self.deploy(), 1)
        self.assertIn("already installed", self.output)
        self.assertEqual(snapshot(self.data), after)
        self.assertEqual(self.calls(), ["stop", "start"])

    def test_refuses_before_touching_the_server(self):
        def damage(): (self.package / "mods/new.jar").write_text("damaged")
        def missing(): (self.package / "trees/b.json").unlink()
        def unlisted(): (self.package / "mods/extra.jar").write_text("x")
        def no_previous(): (self.package / "PREVIOUS_SHA512SUMS").unlink()
        def other_version(): (self.data / "mods/other.jar").write_text("x")
        def other_mod(): (self.data / "mods/gone.jar").write_text("another build")
        def other_pack(): (self.data / "world/datapacks/fixes/data/x.json").write_text("x")
        def other_trees(): (self.data / "trees/a.json").write_text("x")
        def no_world(): (self.data / "world/level.dat").unlink()
        def down(): (self.fake / "running").write_text("false\n")
        cases = {damage: "damaged", missing: "damaged", unlisted: "not in its list", no_previous: "not a complete",
                 other_version: "does not run version 1.0.0", other_mod: "does not run version 1.0.0",
                 other_pack: "data pack fixes", other_trees: "trees folder", no_world: "no server", down: "not running"}
        for change, message in cases.items():
            with self.subTest(change.__name__):
                self.setUp()
                change()
                live = snapshot(self.data)
                self.assertEqual(self.deploy(), 1, self.output)
                self.assertIn(message, self.output)
                self.assertIn("Nothing was changed.", self.output)
                self.assertEqual(snapshot(self.data), live)
                self.assertEqual(self.calls(), [])
                self.assertEqual(list(self.package.glob("kept-*")), [])

    def test_refuses_without_room_and_while_another_update_runs(self):
        self.assertEqual(self.deploy("no-space"), 1)
        self.assertIn("too little room", self.output)
        with (self.package.parent / ".deploy.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertEqual(self.deploy(), 1)
        self.assertIn("another update", self.output)
        self.assertEqual(self.calls(), [])
        self.assert_as_before()

    def test_failed_copy_of_the_new_files_leaves_the_server_running(self):
        self.assertEqual(self.deploy("cp-fails"), 1)
        self.assertIn("was not touched", self.output)
        self.assertEqual(self.calls(), [])
        self.assert_as_before()

    def test_failed_stop_or_backup_changes_no_file(self):
        cases = {"stop-fails": "did not stop", "stop-lies": "did not stop", "unsaved": "did not say that it saved",
                 "tar-fails": "could not be copied", "tar-damaged": "not the same as the world"}
        for mode, message in cases.items():
            with self.subTest(mode):
                self.setUp()
                self.assertEqual(self.deploy(mode), 1)
                self.assertIn(message, self.output)
                self.assertIn("Version 1.0.0 is running again. Nothing is lost.", self.output)
                self.assertNotIn("SERVER IS UP", self.output)
                self.assertEqual((self.fake / "running").read_text(), "true\n")
                self.assert_as_before()

    def test_failed_install_or_start_puts_the_old_version_back(self):
        for mode in ("mv-fails", "no-start", "never-done", "unrelated-done", "crash", "crash-after-done", "unhealthy",
                     "pack-off", "mods-change"):
            with self.subTest(mode):
                self.setUp()
                self.assertEqual(self.deploy(mode), 1)
                self.assertNotIn("SERVER IS UP", self.output)
                self.assertIn("Version 1.0.0 is running again, with the world as it was", self.output)
                self.assertEqual((self.fake / "running").read_text(), "true\n")
                self.assert_as_before()
                self.assert_saved_world()

    def test_failed_rollback_is_not_called_a_success(self):
        for mode, restore in (("new-cannot-stop", ""), ("never-done", "fails")):
            with self.subTest(mode):
                self.setUp()
                self.assertEqual(self.deploy(mode, restore), 1)
                self.assertIn("NOT running properly", self.output)
                self.assertNotIn("is running again", self.output)
                self.assert_saved_world()
                self.assertTrue((self.data / "world/region/r.0.0.mca").is_file())
                if mode == "new-cannot-stop":  # never move files under a running server
                    self.assertEqual((self.data / "world/level.dat").read_text(), "changed by the new version\n")
                    self.assertFalse((self.kept() / "failed").exists())

    def test_release_without_trees_moves_them_aside(self):
        self.new = {n: t for n, t in self.new.items() if not n.startswith("trees/")}
        shutil.rmtree(self.package)
        write(self.package, self.new)
        self.seal()
        self.assertEqual(self.deploy(), 0, self.output)
        self.assertFalse((self.data / "trees").exists())
        self.assertEqual((self.kept() / "old/trees/a.json").read_text(), "old tree")

    def test_script_never_deletes(self):
        code = [line.split("#")[0] for line in SCRIPT.read_text().splitlines()]
        self.assertFalse([line for line in code if " rm " in f" {line} " or "rmdir" in line or "-delete" in line])


if __name__ == "__main__":
    unittest.main()
