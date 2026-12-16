#!/usr/bin/env python3
"""Build the Prism Launcher instance package that players import.

Development tooling. The package is a deterministic zip holding:

  instance.cfg      Prism settings whose only override is the pre-launch
                    command: run the release selector on the stable channel.
  mmc-pack.json     Minecraft and NeoForge, from launcher/prism/.
  minecraft/        The pinned Packwiz bootstrap and installer, and the
                    release selector built from the tracked source, the
                    starting key bindings, and a server list with our server.
                    Only the zip holds the last two: Packwiz must never manage
                    options.txt or servers.dat, or an update could replace or
                    delete a player's own settings.

It holds no mods: Packwiz installs them before every launch. Inputs are read
from one Git commit, so the same commit and pins give the same bytes.

Requires Python 3.11+ (standard library only), Git, and a JDK 21 or newer
(javac and jar). See docs/RELEASE.md.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
import zipfile
from pathlib import Path

STABLE_SELECTOR = ("https://api.github.com/repos/kottmans/minecraft-unimatrix-zero/contents/"
                   "launcher/stable-1.21.1.txt?ref=main")
PINNED = {
    "packwiz-installer-bootstrap.jar": (
        "https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/"
        "packwiz-installer-bootstrap.jar",
        "a8fbb24dc604278e97f4688e82d3d91a318b98efc08d5dbfcbcbcab6443d116c"),
    "packwiz-installer.jar": (
        "https://github.com/packwiz/packwiz-installer/releases/download/v0.5.14/packwiz-installer.jar",
        "c9f646908d340d84773948a9a7d98bc1dae250d35e1016dc6e2b8459760b5598"),
}
INSTANCE_NAME = "Unimatrix Zero"
SERVER_ADDRESS = "mc.unimatrixzero.world"
ZIP_DATE = (2020, 1, 1, 0, 0, 0)
JAR_DATE = "2020-01-01T00:00:02Z"
USER_AGENT = "Unimatrix-Zero-Packaging/1.0"


class PackagingError(Exception):
    pass


def git(repo: Path, *args: str) -> bytes:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if result.returncode != 0:
        raise PackagingError(f"git {' '.join(args)}: {result.stderr.decode().strip()}")
    return result.stdout


def instance_cfg(selector: str = STABLE_SELECTOR, name: str = INSTANCE_NAME) -> str:
    """Prism settings: defaults everywhere except the pre-launch command."""
    if re.search(r'["\\\s]', selector):
        raise PackagingError("selector URL must not contain quotes, backslashes or spaces")
    command = f'"$INST_JAVA" -jar "$INST_MC_DIR/release-selector.jar" "$INST_MC_DIR" "{selector}"'
    quoted = '"' + command.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return "\n".join([
        "[General]",
        "ConfigVersion=1.3",
        "InstanceType=OneSix",
        f"name={name}",
        "iconKey=default",
        "AutomaticJava=true",
        "OverrideCommands=true",
        f"PreLaunchCommand={quoted}",
        "PostExitCommand=",
        "WrapperCommand=",
        "",
    ])


def server_list(name: str = INSTANCE_NAME, address: str = SERVER_ADDRESS) -> bytes:
    """Minecraft's servers.dat (uncompressed NBT) with one server in it."""
    def text(value: str) -> bytes:
        data = value.encode()
        return len(data).to_bytes(2, "big") + data
    server = b"".join(b"\x08" + text(key) + text(value) for key, value in (("ip", address), ("name", name))) + b"\x00"
    servers = b"\x09" + text("servers") + b"\x0a" + (1).to_bytes(4, "big") + server
    return b"\x0a" + text("") + servers + b"\x00"


def check_runtime(pack_toml: bytes, mmc_pack: bytes) -> dict[str, str]:
    """The Prism components must match the pack's Minecraft and NeoForge versions."""
    versions = tomllib.loads(pack_toml.decode())["versions"]
    components = {c["uid"]: c["version"] for c in json.loads(mmc_pack)["components"]}
    wanted = {"net.minecraft": versions["minecraft"], "net.neoforged": versions["neoforge"]}
    for uid, version in wanted.items():
        if components.get(uid) != version:
            raise PackagingError(f"mmc-pack.json has {uid} {components.get(uid)}, pack.toml wants {version}")
    return {"minecraft": versions["minecraft"], "neoforge": versions["neoforge"]}


def verify_pinned(name: str, data: bytes) -> bytes:
    expected = PINNED[name][1]
    if hashlib.sha256(data).hexdigest() != expected:
        raise PackagingError(f"{name} does not match its pinned SHA-256")
    return data


def fetch_pinned(name: str, cache: Path | None) -> bytes:
    url, expected = PINNED[name]
    cached = cache / f"{expected}.jar" if cache else None
    if cached and cached.is_file():
        return verify_pinned(name, cached.read_bytes())
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = verify_pinned(name, response.read())
    except OSError as error:
        raise PackagingError(f"cannot download {url}: {error}") from error
    if cached:
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(data)
    return data


def build_selector(source: bytes) -> bytes:
    """Compile ReleaseSelector.java into a JAR with fixed timestamps."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "src").mkdir()
        (root / "src" / "ReleaseSelector.java").write_bytes(source)
        steps = [
            ["javac", "--release", "21", "-d", str(root / "classes"), str(root / "src" / "ReleaseSelector.java")],
            ["jar", "--create", f"--date={JAR_DATE}", "--file", str(root / "release-selector.jar"),
             "--main-class", "ReleaseSelector", "-C", str(root / "classes"), "."],
        ]
        for step in steps:
            try:
                result = subprocess.run(step, capture_output=True, text=True)
            except FileNotFoundError as error:
                raise PackagingError(f"{step[0]} not found; install a JDK 21 or newer") from error
            if result.returncode != 0:
                raise PackagingError(f"{step[0]} failed: {result.stderr.strip()}")
        return (root / "release-selector.jar").read_bytes()


def write_zip(path: Path, entries: dict[str, bytes]) -> None:
    """Sorted entries, fixed timestamps and permissions: same input, same bytes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name in sorted(entries):
            info = zipfile.ZipInfo(name, ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            archive.writestr(info, entries[name])
    path.write_bytes(buffer.getvalue())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--output", type=Path, required=True, help="new directory for the package")
    parser.add_argument("--commit", default="HEAD", help="Git commit to read inputs from (default HEAD)")
    parser.add_argument("--cache", type=Path, help="directory caching the pinned downloads")
    args = parser.parse_args(argv)
    try:
        repo = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").decode().strip())
        commit = git(repo, "rev-parse", "--verify", f"{args.commit}^{{commit}}").decode().strip()
        output = args.output.expanduser().resolve()
        if output.exists():
            raise PackagingError(f"{output} already exists")
        if output.is_relative_to(repo):
            raise PackagingError("write the package outside the repository")

        def show(path: str) -> bytes:
            return git(repo, "show", f"{commit}:{path}")

        pack_toml = show("pack.toml")
        version = tomllib.loads(pack_toml.decode())["version"]
        mmc_pack = show("launcher/prism/mmc-pack.json")
        runtime = check_runtime(pack_toml, mmc_pack)
        selector = build_selector(show("launcher/release-selector/ReleaseSelector.java"))
        entries = {
            "instance.cfg": instance_cfg().encode(),
            "mmc-pack.json": mmc_pack,
            "THIRD-PARTY-NOTICES.txt": show("launcher/prism/THIRD-PARTY-NOTICES.txt"),
            "minecraft/release-selector.jar": selector,
            "minecraft/options.txt": show("launcher/prism/options.txt"),
            "minecraft/servers.dat": server_list(),
        }
        for name in PINNED:
            entries[f"minecraft/{name}"] = fetch_pinned(name, args.cache)

        output.mkdir(parents=True)
        package = output / f"unimatrix-zero-{version}-prism.zip"
        write_zip(package, entries)
        digest = hashlib.sha256(package.read_bytes()).hexdigest()
        (output / f"{package.name}.sha256").write_text(f"{digest}  {package.name}\n")
        manifest = {
            "package": package.name,
            "sha256": digest,
            "source_commit": commit,
            "pack_version": version,
            "runtime": runtime,
            "selector": STABLE_SELECTOR,
            "files": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(entries.items())},
        }
        (output / "package-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    except PackagingError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"{package}\nsha256 {digest}\nsource {commit}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
