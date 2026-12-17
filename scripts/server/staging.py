#!/usr/bin/env python3
"""Stage, verify and boot-test Unimatrix Zero server artifacts.

Development tooling. It never connects to or modifies the production server.

  stage      Resolve the server-side JARs of one Git commit into a new artifact
             directory, with its trees/ and data packs, verifying every hash, and
             write a manifest. With --previous, make it a package for production.
  verify     Compare a mods directory, or a sha512sum listing, with a manifest.
  boot-test  Start an artifact in a disposable rootless Podman container.

Requires Python 3.11+ (standard library only) and Git; boot-test also needs
Podman. See docs/DEVELOPMENT.md#server-staging.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import tomllib
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import quote, urlsplit

MODRINTH_HOST = "cdn.modrinth.com"
# CurseForge files are resolved from their pinned file ID; edge.forgecdn.net redirects here.
CURSEFORGE_HOST = "mediafilez.forgecdn.net"
ALLOWED_DOWNLOAD_HOSTS = frozenset({MODRINTH_HOST, CURSEFORGE_HOST})
SUPPORTED_HASHES = {"sha1": 40, "sha256": 64, "sha512": 128}
# URL entries must use a strong hash; packwiz pins CurseForge files by the SHA-1 CurseForge publishes.
URL_HASHES = frozenset({"sha256", "sha512"})
CURSEFORGE_HASHES = frozenset({"sha1"})
SIDES = frozenset({"both", "server", "client"})
SERVER_SIDES = frozenset({"both", "server"})
# Mod IDs supplied by NeoForge itself rather than by a JAR in mods/.
LOADER_BUILTINS = frozenset({"neoforge", "minecraft"})
MOD_METADATA = "META-INF/neoforge.mods.toml"
MANIFEST_NAME = "server-manifest.json"
SUMS_NAME = "SHA512SUMS"
PREVIOUS_SUMS_NAME = "PREVIOUS_SHA512SUMS"
VERSIONS_NAME = "VERSIONS"
DEPLOY_SCRIPT = "deploy.sh"
USER_AGENT = "Unimatrix-Zero-ServerStaging/1.0"
MAX_DOWNLOAD_BYTES = 512 * 1024 * 1024
HEALTH_ATTEMPTS = 7
HEALTH_RETRY_SECONDS = 5
DEFAULT_IMAGE = "docker.io/itzg/minecraft-server:java21"
DATAPACK_ROOT = "server/datapacks/"
# LuckPerms keeps its data here on NeoForge (DEC-015); on Fabric it was mods/luckperms/.
LUCKPERMS_DATABASE = "config/luckperms/luckperms-h2-v2.mv.db"
EXTRA_FOLDERS = ("trees", "datapacks", "config")
HEX = re.compile(r"[0-9a-f]+")


class StagingError(Exception):
    """A check failed. Nothing is published or left half-written."""


# --- Pack metadata -----------------------------------------------------------


def safe_relative(path: object) -> PurePosixPath:
    if not isinstance(path, str) or not path or "\\" in path:
        raise StagingError(f"unsafe path in pack: {path!r}")
    result = PurePosixPath(path)
    if result.is_absolute() or ".." in result.parts or str(result) == ".":
        raise StagingError(f"unsafe path in pack: {path!r}")
    return result


CLIENT_PACK_DIRS = {"resourcepacks", "shaderpacks"}


def safe_filename(name: object, suffix: str = ".jar") -> str:
    if (not isinstance(name, str) or not name.endswith(suffix) or name.startswith(".")
            or "/" in name or "\\" in name):
        kind = "JAR" if suffix == ".jar" else suffix
        raise StagingError(f"unsafe or non-{kind} filename: {name!r}")
    return name


def digest(fmt: str, data: bytes) -> str:
    if fmt not in SUPPORTED_HASHES:
        raise StagingError(f"unsupported hash format {fmt!r}")
    return hashlib.new(fmt, data).hexdigest()


def expect_hash(value: object, fmt: str, label: str) -> str:
    if fmt not in SUPPORTED_HASHES:
        raise StagingError(f"{label}: unsupported hash format {fmt!r}")
    text = value.lower() if isinstance(value, str) else ""
    if len(text) != SUPPORTED_HASHES[fmt] or not HEX.fullmatch(text):
        raise StagingError(f"{label}: malformed {fmt} hash")
    return text


def load_toml(data: bytes, label: str) -> dict:
    try:
        return tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise StagingError(f"{label}: invalid TOML: {error}") from error


def check_download_url(url: object, hosts: frozenset[str] = ALLOWED_DOWNLOAD_HOSTS) -> str:
    try:
        parts = urlsplit(url) if isinstance(url, str) else None
        port = parts.port if parts else None
    except ValueError:
        parts = None
    if (parts is None or parts.scheme != "https" or parts.hostname not in hosts
            or parts.username or parts.password or port not in (None, 443)):
        raise StagingError(f"download URL is not an allowed HTTPS host: {url!r}")
    return url


def positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def curseforge_url(file_id: int, filename: str) -> str:
    """CurseForge's CDN path for a file: /files/<id // 1000>/<id % 1000>/<name>."""
    return f"https://{CURSEFORGE_HOST}/files/{file_id // 1000}/{file_id % 1000}/{quote(filename)}"


def parse_metadata(path: PurePosixPath, data: bytes, suffix: str = ".jar") -> dict:
    meta = load_toml(data, str(path))
    side = meta.get("side")
    if side not in SIDES:
        raise StagingError(f"{path}: unknown side {side!r}")
    filename = safe_filename(meta.get("filename"), suffix)
    download = meta.get("download") or {}
    fmt = download.get("hash-format")
    update = meta.get("update") or {}
    modrinth = update.get("modrinth") or {}
    curseforge = update.get("curseforge") or {}
    mode = download.get("mode", "url")
    if mode == "url":
        if fmt not in URL_HASHES:
            raise StagingError(f"{path}: unsupported hash format {fmt!r} for a URL download")
        url = check_download_url(download.get("url"), frozenset({MODRINTH_HOST}))
        curseforge = {}
    elif mode == "metadata:curseforge":
        if fmt not in CURSEFORGE_HASHES:
            raise StagingError(f"{path}: unsupported hash format {fmt!r} for a CurseForge download")
        if not (positive_int(curseforge.get("project-id")) and positive_int(curseforge.get("file-id"))):
            raise StagingError(f"{path}: CurseForge metadata needs a numeric project-id and file-id")
        url = curseforge_url(curseforge["file-id"], filename)
    else:
        raise StagingError(f"{path}: unsupported download mode {mode!r}")
    return {
        "metadata": str(path),
        "name": meta.get("name", ""),
        "filename": filename,
        "side": side,
        "url": url,
        "hash_format": fmt,
        "hash": expect_hash(download.get("hash"), fmt, str(path)),
        "modrinth_project": modrinth.get("mod-id"),
        "modrinth_version": modrinth.get("version"),
        "curseforge_project": curseforge.get("project-id"),
        "curseforge_file": curseforge.get("file-id"),
    }


def reject_duplicates(records: list[dict], key: str, label: str) -> None:
    seen: dict[str, str] = {}
    for record in records:
        value = record.get(key)
        if value is None:
            continue
        if value in seen:
            raise StagingError(f"duplicate {label} {value}: {seen[value]} and {record['metadata']}")
        seen[value] = record["metadata"]


def plan_release(read, tree_paths: list[str]) -> dict:
    """Validate the pack at one commit. read(path) returns that file's bytes."""
    pack = load_toml(read("pack.toml"), "pack.toml")
    index_info = pack.get("index") or {}
    index_path = safe_relative(index_info.get("file"))
    index_fmt = index_info.get("hash-format")
    index_bytes = read(str(index_path))
    if digest(index_fmt, index_bytes) != expect_hash(index_info.get("hash"), index_fmt, "pack.toml index"):
        raise StagingError(f"{index_path} does not match the hash in pack.toml")
    versions = pack.get("versions") or {}
    if set(versions) != {"minecraft", "neoforge"} or not all(isinstance(v, str) and v for v in versions.values()):
        raise StagingError(f"pack.toml must pin exactly minecraft and neoforge, found {sorted(versions)}")

    index = load_toml(index_bytes, str(index_path))
    default_fmt = index.get("hash-format")
    server: list[dict] = []
    excluded: list[dict] = []
    trees: list[str] = []
    indexed: set[str] = set()
    for entry in index.get("files", []):
        path = safe_relative(entry.get("file"))
        if str(path) in indexed:
            raise StagingError(f"{path} is indexed twice")
        indexed.add(str(path))
        if not entry.get("metafile"):
            # Client defaults (config/) are checked only; Dynamic Trees overrides (trees/) also go to the server.
            if path.parts[0] not in ("config", "trees") or path.name.endswith(".pw.toml"):
                raise StagingError(f"{path}: only config/ files and trees/ may be indexed without metadata")
            fmt = entry.get("hash-format", default_fmt)
            if digest(fmt, read(str(path))) != expect_hash(entry.get("hash"), fmt, str(path)):
                raise StagingError(f"{path} does not match {index_path}")
            if path.parts[0] == "trees":
                trees.append(str(path))
            continue
        is_mod = path.parent == PurePosixPath("mods")
        if not path.name.endswith(".pw.toml") or not (is_mod or str(path.parent) in CLIENT_PACK_DIRS):
            raise StagingError(f"{path}: only mods/, resourcepacks/ and shaderpacks/ metadata is supported")
        data = read(str(path))
        fmt = entry.get("hash-format", default_fmt)
        if digest(fmt, data) != expect_hash(entry.get("hash"), fmt, str(path)):
            raise StagingError(f"{path} does not match {index_path}")
        record = parse_metadata(path, data, ".jar" if is_mod else ".zip")
        if not is_mod and record["side"] != "client":
            raise StagingError(f"{path}: resource and shader packs must be client-side")
        (server if record["side"] in SERVER_SIDES else excluded).append(record)

    unindexed = sorted(p for p in tree_paths if p.endswith(".pw.toml") and p not in indexed)
    if unindexed:
        raise StagingError("metadata missing from the index (run packwiz refresh): " + ", ".join(unindexed))
    unindexed = sorted(p for p in tree_paths if p.startswith("trees/") and p not in indexed)
    if unindexed:
        raise StagingError("trees/ files missing from the index (run packwiz refresh): " + ", ".join(unindexed))
    reject_duplicates(server, "filename", "server filename")
    reject_duplicates(server + excluded, "modrinth_project", "Modrinth project")
    reject_duplicates(server + excluded, "curseforge_project", "CurseForge project")
    return {
        "pack": {
            "name": pack.get("name", ""),
            "version": pack.get("version", ""),
            "index": {"file": str(index_path), "hash-format": index_fmt, "hash": index_info["hash"].lower()},
        },
        "runtime": {"minecraft": versions["minecraft"], "neoforge": versions["neoforge"]},
        "server": sorted(server, key=lambda r: r["filename"]),
        "excluded": sorted(excluded, key=lambda r: r["metadata"]),
        "trees": sorted(trees),
    }


# --- JAR inspection ----------------------------------------------------------


def inspect_jar(data: bytes, label: str, depth: int = 0) -> dict | None:
    """Read neoforge.mods.toml, following Jar-in-Jar files for the IDs they provide.

    Returns None for a JAR NeoForge would not load: no metadata, no declared
    library type and nothing nested. A library JAR has no mod IDs of its own.
    """
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = set(archive.namelist())
            nested = [n for n in sorted(names) if n.startswith("META-INF/jarjar/") and n.endswith(".jar")]
            mods, requires, version = [], set(), ""
            if MOD_METADATA in names:
                try:
                    meta = tomllib.loads(archive.read(MOD_METADATA).decode("utf-8-sig"))
                except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
                    raise StagingError(f"{label}: invalid neoforge.mods.toml: {error}") from error
                for mod in meta.get("mods", []):
                    if not isinstance(mod.get("modId"), str):
                        raise StagingError(f"{label}: neoforge.mods.toml has a mod without an ID")
                    mods.append(mod["modId"])
                    version = version or str(mod.get("version", ""))
                if not mods:
                    raise StagingError(f"{label}: neoforge.mods.toml declares no mods")
                dependencies = meta.get("dependencies") or {}
                for entries in dependencies.values() if isinstance(dependencies, dict) else ():
                    for entry in entries if isinstance(entries, list) else ():
                        kind = entry.get("type", "required" if entry.get("mandatory", True) else "optional")
                        if str(kind).lower() == "required" and str(entry.get("side", "BOTH")).upper() != "CLIENT":
                            requires.add(entry.get("modId"))
            elif not nested and not declares_library(archive, names):
                return None
            provides = set(mods)
            for name in nested if depth < 8 else ():
                inner = inspect_jar(archive.read(name), f"{label}!{name}", depth + 1)
                if inner:
                    provides |= inner["provides"]
            return {"ids": mods, "version": version, "depends": sorted(r for r in requires if isinstance(r, str)),
                    "provides": provides}
    except zipfile.BadZipFile as error:
        raise StagingError(f"{label}: not a valid JAR: {error}") from error


def declares_library(archive: zipfile.ZipFile, names: set[str]) -> bool:
    manifest = archive.read("META-INF/MANIFEST.MF").decode(errors="replace") if "META-INF/MANIFEST.MF" in names else ""
    return re.search(r"(?m)^FMLModType: *(LIBRARY|GAMELIBRARY|MOD)\s*$", manifest) is not None


def check_mod_set(entries: list[tuple[str, dict | None]]) -> list[str]:
    """Static pre-check. NeoForge remains authoritative for version ranges."""
    errors: list[str] = []
    owners: dict[str, str] = {}
    for filename, info in entries:
        if info is None:
            errors.append(f"{filename}: no neoforge.mods.toml; not a NeoForge mod")
            continue
        for mod_id in info["ids"]:
            if mod_id in owners:
                errors.append(f"duplicate mod ID {mod_id}: {owners[mod_id]} and {filename}")
            owners[mod_id] = filename
    loaded = [(f, i) for f, i in entries if i]
    available = set(LOADER_BUILTINS).union(*(i["provides"] for _, i in loaded))
    for filename, info in loaded:
        missing = [d for d in info["depends"] if d not in available]
        if missing:
            errors.append(f"{filename}: requires missing mod IDs {', '.join(missing)}")
    return errors


# --- Downloads ---------------------------------------------------------------


class _AllowlistedRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_download_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_AllowlistedRedirects)


def download(url: str) -> bytes:
    request = urllib.request.Request(check_download_url(url), headers={"User-Agent": USER_AGENT})
    with _OPENER.open(request, timeout=60) as response:
        data = response.read(MAX_DOWNLOAD_BYTES + 1)
    if len(data) > MAX_DOWNLOAD_BYTES:
        raise StagingError(f"{url}: larger than {MAX_DOWNLOAD_BYTES} bytes")
    return data


def fetch(record: dict, cache: Path) -> bytes:
    """Return the pinned file, from the hash-keyed cache or a verified download."""
    fmt, expected = record["hash_format"], record["hash"]
    cached = cache / fmt / expected
    if cached.is_file():
        data = cached.read_bytes()
        if digest(fmt, data) == expected:
            return data
        cached.unlink()
    for attempt in range(1, 4):
        try:
            data = download(record["url"])
            break
        except (OSError, http.client.HTTPException) as error:
            permanent = isinstance(error, urllib.error.HTTPError) and error.code < 500
            if permanent or attempt == 3:
                raise StagingError(f"{record['filename']}: download failed: {error}") from error
            time.sleep(2 ** attempt)
    if digest(fmt, data) != expected:
        raise StagingError(f"{record['filename']}: download does not match the pinned {fmt} hash")
    cached.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=cached.parent, delete=False) as handle:
        handle.write(data)
    os.replace(handle.name, cached)
    return data


# --- Manifests and comparison ------------------------------------------------


def load_manifest(path: Path) -> dict:
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise StagingError(f"cannot read manifest {path}: {error}") from error
    if manifest.get("format") != 1:
        raise StagingError(f"{path}: unsupported manifest format")
    return manifest


def expected_mods(manifest: dict) -> dict[str, str]:
    result = {}
    for entry in manifest["files"]:
        path = safe_relative(entry["path"])
        if path.parent != PurePosixPath("mods"):
            raise StagingError(f"manifest path outside mods/: {path}")
        result[path.name] = entry["sha512"]
    return result


def expected_extras(manifest: dict, folder: str) -> dict[str, str]:
    """SHA-512 of the artifact's files below trees/, datapacks/ or config/."""
    result = {}
    for entry in manifest.get("extras", []):
        path = safe_relative(entry["path"])
        if path.parts[0] not in EXTRA_FOLDERS:
            raise StagingError(f"unexpected file in manifest: {path}")
        if path.parts[0] == folder:
            result[str(path)] = entry["sha512"]
    return result


def hash_tree(root: Path, folder: str) -> dict[str, str]:
    """SHA-512 of every file below root/folder, named from root."""
    return {p.relative_to(root).as_posix(): digest("sha512", p.read_bytes())
            for p in sorted((root / folder).rglob("*")) if p.is_file()}


def hash_mods_dir(directory: Path) -> dict[str, str]:
    if not directory.is_dir():
        raise StagingError(f"{directory} is not a directory")
    return {p.name: digest("sha512", p.read_bytes())
            for p in sorted(directory.iterdir()) if p.name.endswith(".jar") and p.is_file()}


SUM_LINE = re.compile(r"^(\\?)([0-9a-fA-F]{128}) [ *](.+)$")


def parse_sha512sum(text: str) -> dict[str, str]:
    """Parse sha512sum output; keeps file names only, as listed by the runbook."""
    result: dict[str, str] = {}
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        match = SUM_LINE.match(line)
        if not match:
            raise StagingError(f"listing line {number} is not sha512sum output")
        name = match.group(3)
        if match.group(1):
            name = re.sub(r"\\(.)", lambda m: "\n" if m.group(1) == "n" else m.group(1), name)
        name = PurePosixPath(name).name
        if not name.endswith(".jar"):
            continue
        if name in result:
            raise StagingError(f"listing names {name} more than once")
        result[name] = match.group(2).lower()
    return result


def compare(expected: dict[str, str], actual: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    missing = sorted(set(expected) - set(actual))
    unexpected = sorted(set(actual) - set(expected))
    mismatched = sorted(n for n in set(expected) & set(actual) if expected[n] != actual[n])
    return missing, unexpected, mismatched


def report_comparison(expected: dict[str, str], actual: dict[str, str], label: str) -> bool:
    missing, unexpected, mismatched = compare(expected, actual)
    for title, names in (("missing", missing), ("unexpected", unexpected), ("hash mismatch", mismatched)):
        for name in names:
            print(f"  {title}: {name}")
    matched = not (missing or unexpected or mismatched)
    print(f"{label}: {'MATCH' if matched else 'DIFFERENT'} "
          f"({len(actual)} JARs found, {len(expected)} expected)")
    return matched


# --- Repository helpers ------------------------------------------------------


def git(repo: Path, *args: str) -> bytes:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if result.returncode:
        raise StagingError(f"git {' '.join(args)}: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def repository_root() -> Path:
    return Path(git(Path(__file__).resolve().parent, "rev-parse", "--show-toplevel").decode().strip())


def resolve_commit(repo: Path, revision: str) -> str:
    return git(repo, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{revision}^{{commit}}").decode().strip()


def new_directory(repo: Path, path: Path, label: str) -> Path:
    """Resolve a directory that must not exist yet and must lie outside the repository."""
    path = path.expanduser().resolve()
    if path == repo or repo in path.parents:
        raise StagingError(f"{label} must be outside the repository: {path}")
    if path.exists() or path.is_symlink():
        raise StagingError(f"{label} already exists; choose a new directory: {path}")
    if not path.parent.is_dir():
        raise StagingError(f"parent directory does not exist: {path.parent}")
    return path


# --- stage -------------------------------------------------------------------


def plan_commit(repo: Path, commit: str) -> dict:
    tree = git(repo, "ls-tree", "-r", "--name-only", commit).decode().splitlines()
    plan = plan_release(lambda path: git(repo, "show", f"{commit}:{path}"), tree)
    plan["tree"] = tree
    return plan


def server_extras(repo: Path, commit: str, plan: dict) -> dict[str, bytes]:
    """The commit's trees/ and data packs, under their names in an artifact."""
    extras = {path: git(repo, "show", f"{commit}:{path}") for path in plan["trees"]}
    for path in plan["tree"]:
        if path.startswith(DATAPACK_ROOT):
            extras[str(safe_relative(path).relative_to("server"))] = git(repo, "show", f"{commit}:{path}")
    return extras


def changed_config(repo: Path, previous: str, commit: str) -> dict[str, bytes]:
    """Captured server settings that differ from the previous release.

    The others stay as the server has them: mods rewrite their own files.
    """
    changed = {}
    for line in git(repo, "diff", "--no-renames", "--name-status", previous, commit, "--", "server/config").decode().splitlines():
        status, path = line.split("\t", 1)
        if status == "D":
            print(f"note: {path} was removed; remove it from production by hand if needed")
        else:
            changed[str(safe_relative(path).relative_to("server"))] = git(repo, "show", f"{commit}:{path}")
    return changed


def sums(hashes: dict[str, str]) -> str:
    return "".join(f"{value}  {path}\n" for path, value in sorted(hashes.items()))


def command_stage(args: argparse.Namespace) -> int:
    repo = repository_root()
    commit = resolve_commit(repo, args.commit)
    previous = resolve_commit(repo, args.previous) if args.previous else None
    if previous == commit:
        raise StagingError("--previous is the same commit")
    output = new_directory(repo, args.output, "output")
    cache = args.cache.expanduser().resolve()
    if cache == repo or repo in cache.parents:
        raise StagingError(f"cache must be outside the repository: {cache}")
    plan = plan_commit(repo, commit)
    print(f"Commit {commit}: {len(plan['server'])} server JARs, {len(plan['excluded'])} client-only excluded")

    work = Path(tempfile.mkdtemp(prefix=f".{output.name}.", dir=output.parent))
    try:
        mods = work / "mods"
        mods.mkdir()
        files, entries = [], []
        for record in plan["server"]:
            data = fetch(record, cache)
            (mods / record["filename"]).write_bytes(data)
            info = inspect_jar(data, record["filename"])
            entries.append((record["filename"], info))
            files.append({
                "path": f"mods/{record['filename']}",
                "sha512": digest("sha512", data),
                "size": len(data),
                "metadata": record["metadata"],
                "name": record["name"],
                "side": record["side"],
                "url": record["url"],
                "modrinth_project": record["modrinth_project"],
                "modrinth_version": record["modrinth_version"],
                "curseforge_project": record["curseforge_project"],
                "curseforge_file": record["curseforge_file"],
                "mod_ids": info["ids"] if info else [],
            })
        errors = check_mod_set(entries)
        if errors:
            raise StagingError("server mod set failed checks:\n  " + "\n  ".join(errors))
        extras = server_extras(repo, commit, plan)
        if previous:
            extras.update(changed_config(repo, previous, commit))
        for path, data in extras.items():
            target = work / safe_relative(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        manifest = {
            "format": 1,
            "commit": commit,
            "pack": plan["pack"],
            "runtime": plan["runtime"],
            "files": files,
            "extras": [{"path": path, "sha512": digest("sha512", data), "size": len(data)}
                       for path, data in sorted(extras.items())],
            "excluded": [{"metadata": r["metadata"], "filename": r["filename"], "side": r["side"]}
                         for r in plan["excluded"]],
        }
        listed = {entry["path"]: entry["sha512"] for entry in files + manifest["extras"]}
        if previous:
            before = plan_commit(repo, previous)
            if before["runtime"] != plan["runtime"]:
                raise StagingError("the previous release runs another Minecraft or NeoForge version; "
                                   "deploy.sh cannot change that")
            manifest["previous"] = {"commit": previous, "version": before["pack"]["version"]}
            old = {f"mods/{r['filename']}": digest("sha512", fetch(r, cache)) for r in before["server"]}
            old |= {path: digest("sha512", data) for path, data in server_extras(repo, previous, before).items()}
            for name, data in {
                PREVIOUS_SUMS_NAME: sums(old).encode(),
                VERSIONS_NAME: f"{before['pack']['version']} {plan['pack']['version']}\n".encode(),
                DEPLOY_SCRIPT: Path(__file__).with_name(DEPLOY_SCRIPT).read_bytes(),
            }.items():
                (work / name).write_bytes(data)
                listed[name] = digest("sha512", data)
        (work / MANIFEST_NAME).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        (work / SUMS_NAME).write_text(sums(listed))
        if not report_comparison(expected_mods(manifest), hash_mods_dir(mods), "Staged files"):
            raise StagingError("staged files do not match the manifest")
        check_extras(manifest, work)
        os.rename(work, output)
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise
    sides = {s: sum(1 for f in files if f["side"] == s) for s in ("both", "server")}
    print(f"Staged {len(files)} JARs ({sides['both']} both, {sides['server']} server-only) "
          f"for Minecraft {plan['runtime']['minecraft']} / NeoForge {plan['runtime']['neoforge']}")
    print("Also: " + ", ".join(f"{len(expected_extras(manifest, folder))} {folder} files" for folder in EXTRA_FOLDERS))
    if previous:
        print(f"Package: updates {before['pack']['version']} to {plan['pack']['version']} with {DEPLOY_SCRIPT}")
    print(f"Artifact: {output}")
    return 0


def check_extras(manifest: dict, artifact: Path) -> None:
    for folder in EXTRA_FOLDERS:
        if expected_extras(manifest, folder) != hash_tree(artifact, folder):
            raise StagingError(f"{folder}/ does not match the manifest")


# --- verify ------------------------------------------------------------------


def command_verify(args: argparse.Namespace) -> int:
    expected = expected_mods(load_manifest(args.manifest))
    if args.mods_dir:
        actual, label = hash_mods_dir(args.mods_dir), str(args.mods_dir)
    else:
        actual, label = parse_sha512sum(args.listing.read_text(encoding="utf-8")), str(args.listing)
    return 0 if report_comparison(expected, actual, label) else 1


# --- boot-test ---------------------------------------------------------------

DONE = re.compile(r"\]: Done \(\d+(?:\.\d+)?s\)! For help")
# "/neoforge mods" lists one file a line, with its first mod and how many it holds:
# "• a.jar : modid (1.0) - 1 [locator: ...".
MOD_FILE = re.compile(r"^\W*\S.*?\.jar : ([a-z][a-z0-9_]{1,63}) \(.*?\) - \d+ \[", re.MULTILINE)
ANSI = re.compile(r"\x1b\[[0-9;]*m")
# Minecraft logs "Stopping server", "Saving players", "Saving worlds" on shutdown.
SAVED = re.compile(r"\]: Saving worlds")
DOWNLOAD_LINE = re.compile(r"download", re.IGNORECASE)
JOINED = re.compile(r"\]: (?:[\w ]+: )?\S+ joined the game\s*$", re.MULTILINE)  # some versions log "System Chat: NAME joined the game"


def podman(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(["podman", *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if check and result.returncode:
        raise StagingError(f"podman {args[0]} failed: {result.stdout.strip()}")
    return result


def container_logs(name: str) -> str:
    return podman("logs", name, check=False).stdout


def container_state(name: str) -> str:
    return podman("inspect", "--format", "{{.State.Status}}", name, check=False).stdout.strip()


def wait_ready(name: str, previous: int, timeout: int) -> float:
    start = time.monotonic()
    while time.monotonic() - start < timeout:
        if len(DONE.findall(container_logs(name))) > previous:
            return round(time.monotonic() - start, 1)
        if container_state(name) not in ("created", "initialized", "running"):
            raise StagingError(f"{name} stopped before the server was ready")
        time.sleep(5)
    raise StagingError(f"{name} was not ready within {timeout} seconds")


def loaded_mod_ids(listing: str) -> tuple[int, set[str]]:
    """Mod files, and each file's first mod ID, in the output of `/neoforge mods`."""
    first = MOD_FILE.findall(ANSI.sub("", listing))
    return len(first), set(first)


def memory_bytes(value: str) -> int:
    match = re.fullmatch(r"(\d+)([MG])", value.upper())
    if not match:
        raise StagingError(f"heap must look like 4G or 3072M: {value!r}")
    return int(match.group(1)) * (1 << (30 if match.group(2) == "G" else 20))


def available_memory() -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    except OSError:
        pass
    return None


def verify_archive_checksum(archive: Path) -> str:
    """Check a backup archive against `<archive>.sha256` beside it, in sha256sum format."""
    sidecar = archive.with_name(archive.name + ".sha256")
    try:
        value, _, name = sidecar.read_text(encoding="utf-8").strip().partition("  ")
    except OSError as error:
        raise StagingError(f"checksum file not found: {sidecar}") from error
    if name != archive.name:
        raise StagingError(f"{sidecar.name} describes {name!r}, not {archive.name}")
    hasher = hashlib.sha256()
    try:
        with archive.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                hasher.update(chunk)
    except OSError as error:
        raise StagingError(f"cannot read {archive}: {error}") from error
    if hasher.hexdigest() != value.lower():
        raise StagingError(f"{archive.name} does not match its checksum")
    return hasher.hexdigest()


def extract_archive(archive: Path, target: Path) -> None:
    """Extract a backup archive, refusing members that would escape the target.

    Compression is detected; zstd needs Python 3.14 or later.
    """
    try:
        with tarfile.open(archive, "r:*") as tar:
            if hasattr(tarfile, "data_filter"):
                tar.extractall(target, filter="data")
                return
            for member in tar.getmembers():
                name = PurePosixPath(member.name)
                if name.is_absolute() or ".." in name.parts or not (member.isfile() or member.isdir()):
                    raise StagingError(f"unsafe archive member: {member.name}")
            tar.extractall(target)
    except (OSError, tarfile.TarError) as error:
        raise StagingError(f"cannot extract {archive.name}: {error}") from error


def find_data_root(extracted: Path) -> Path:
    """Return the shallowest directory holding server.properties; archives may nest it."""
    roots = sorted((path.parent for path in extracted.rglob("server.properties") if path.is_file()),
                   key=lambda path: (len(path.parts), str(path)))
    if not roots:
        raise StagingError("restored archive has no server.properties")
    if len(roots) > 1 and len(roots[1].parts) == len(roots[0].parts):
        raise StagingError("restored archive has more than one server data directory")
    return roots[0]


def server_property(data: Path, key: str) -> str | None:
    try:
        lines = (data / "server.properties").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    values = [line.split("=", 1)[1].strip() for line in lines if line.startswith(f"{key}=")]
    return values[-1] if values else None


def apply_server_config(repo: Path, commit: str, data: Path) -> int:
    """Copy the captured server configuration at the commit, checked against its snapshot."""
    def show(path: str) -> bytes:
        return git(repo, "show", f"{commit}:{path}")

    tree = git(repo, "ls-tree", "-r", "--name-only", commit, "--", "server").decode().splitlines()
    configs = sorted(p for p in tree if p.startswith("server/config/"))
    if "server/config-snapshot.sha256" not in tree:
        raise StagingError("server/config-snapshot.sha256 is missing at this commit")
    snapshot = {}
    for line in show("server/config-snapshot.sha256").decode().splitlines():
        if line.strip():
            value, _, name = line.partition("  ")
            snapshot[f"server/{safe_relative(name)}"] = value.lower()
    if set(snapshot) != set(configs):
        raise StagingError("captured server configuration differs from its snapshot list")
    for path in configs:
        content = show(path)
        if digest("sha256", content) != snapshot[path]:
            raise StagingError(f"{path} does not match the configuration snapshot")
        target = data / safe_relative(path).relative_to("server")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    template = "server/templates/DistantHorizons.toml.example"
    if template in tree:
        (data / "config" / "DistantHorizons.toml").write_bytes(show(template))
    return len(configs)


LEVEL_TYPE = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")


def apply_datapacks(repo: Path, commit: str, data: Path, paths: list[str], level: str = "world") -> list[str]:
    """Copy datapacks tracked at the commit into the new world's datapacks directory."""
    names = []
    for path in paths:
        path = path.strip("/")
        name = path[len(DATAPACK_ROOT):] if path.startswith(DATAPACK_ROOT) else ""
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            raise StagingError(f"datapack must be a directory directly under {DATAPACK_ROOT}: {path}")
        files = git(repo, "ls-tree", "-r", "--name-only", commit, "--", path).decode().splitlines()
        if f"{path}/pack.mcmeta" not in files:
            raise StagingError(f"{path}/pack.mcmeta is not tracked at this commit")
        for file in files:
            target = data / level / "datapacks" / safe_relative(file).relative_to(DATAPACK_ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(git(repo, "show", f"{commit}:{file}"))
        names.append(name)
    return names


def command_boot_test(args: argparse.Namespace) -> int:
    if not args.accept_eula:
        raise StagingError("boot-test starts a Minecraft server; pass --accept-eula to accept the Minecraft EULA")
    if shutil.which("podman") is None:
        raise StagingError("podman is not installed")
    repo = repository_root()
    artifact = args.artifact.expanduser().resolve()
    manifest = load_manifest(artifact / MANIFEST_NAME)
    expected = expected_mods(manifest)
    if not report_comparison(expected, hash_mods_dir(artifact / "mods"), "Artifact"):
        raise StagingError("artifact does not match its manifest")
    check_extras(manifest, artifact)
    if "extras" not in manifest and git(repo, "ls-tree", "--name-only", manifest["commit"], "--", "trees").strip():
        raise StagingError("this artifact was staged without trees/; stage it again")
    workdir = new_directory(repo, args.workdir, "workdir")
    heap = memory_bytes(args.heap)
    limit_mib = (heap + (2 << 30)) >> 20
    available = available_memory()
    if available is not None and available < limit_mib << 20:
        print(f"warning: {available >> 20} MiB available, container limit {limit_mib} MiB")

    podman("pull", "--quiet", args.image)
    image_digest = podman("image", "inspect", "--format", "{{.Digest}}", args.image).stdout.strip()
    repository = re.sub(r"(@sha256:[0-9a-f]+|:[^/:@]+)$", "", args.image)
    image = f"{repository}@{image_digest}"

    commit = manifest["commit"]
    runtime = manifest["runtime"]
    restore = args.restore_archive.expanduser().resolve() if args.restore_archive else None
    archive_hash = verify_archive_checksum(restore) if restore else None
    if args.join_port is not None and not 1024 <= args.join_port <= 65535:
        raise StagingError("join port must be between 1024 and 65535")
    if args.level_type and not LEVEL_TYPE.fullmatch(args.level_type):
        raise StagingError(f"invalid level type {args.level_type!r}")
    if restore and (args.level_type or args.datapack):
        raise StagingError("--level-type and --datapack apply to new worlds, not to --restore-archive")
    datapacks: list[str] = []
    workdir.mkdir()
    data = workdir / "data"
    pre_checks: list[tuple[str, bool, str, bool]] = []
    restore_report: dict = {}
    if restore:
        extracted = workdir / "extracted"
        extracted.mkdir()
        extract_archive(restore, extracted)
        root = find_data_root(extracted)
        archive_root = root.relative_to(extracted).as_posix()
        root.rename(data)
        shutil.rmtree(extracted, ignore_errors=True)
        config_count = None
        level = server_property(data, "level-name") or "world"
        if not (data / level / "level.dat").is_file():
            raise StagingError(f"restored archive has no {level}/level.dat")
        baseline = hash_mods_dir(data / "mods")
        matches = report_comparison(expected, baseline, "Restored mods vs manifest")
        expected_ids = set()
        for jar in sorted((data / "mods").glob("*.jar")):
            info = inspect_jar(jar.read_bytes(), jar.name)
            expected_ids.update(info["ids"][:1] if info else ())
        regions = sum(1 for _ in (data / level).rglob("*.mca"))
        pre_checks += [
            ("Archive checksum", True, archive_hash[:16] + "…", True),
            ("Restored world present", True, f"{level}/level.dat, {regions} region files", True),
            ("Restored mods match manifest", matches, f"{len(baseline)} JARs", False),
        ]
        if "luckperms" in expected_ids:
            database = data / LUCKPERMS_DATABASE
            pre_checks.append(("LuckPerms database restored", database.is_file(), LUCKPERMS_DATABASE, True))
        for folder, root in (("trees", data), ("datapacks", data / level)):
            wanted = expected_extras(manifest, folder)
            found = {path: value for path, value in hash_tree(root, folder).items()
                     if folder == "trees" or path.split("/")[1] in {name.split("/")[1] for name in wanted}}
            pre_checks.append((f"Restored {folder}/ matches manifest", found == wanted, f"{len(found)} files", False))
        restore_report = {"restore_archive": restore.name, "archive_sha256": archive_hash,
                          "archive_root": archive_root, "level": level,
                          "region_files": regions, "restored_mods_match_manifest": matches}
    else:
        data.mkdir()
        shutil.copytree(artifact / "mods", data / "mods")
        if (artifact / "trees").is_dir():
            shutil.copytree(artifact / "trees", data / "trees")
        config_count = apply_server_config(repo, commit, data)
        datapacks = apply_datapacks(repo, commit, data, args.datapack or [])
        baseline = expected
        expected_ids = {mod_id for f in manifest["files"] for mod_id in f["mod_ids"][:1]}
    trees = hash_tree(data, "trees")

    env = {
        "EULA": "TRUE",
        "TYPE": "NEOFORGE",
        "VERSION": runtime["minecraft"],
        "NEOFORGE_VERSION": runtime["neoforge"],
        "MEMORY": args.heap,
        "TZ": "America/Chicago",
        "ONLINE_MODE": "TRUE",
        "ENABLE_WHITELIST": "TRUE",
        "ENFORCE_WHITELIST": "TRUE",
        "ENABLE_AUTOPAUSE": "FALSE",
    }
    if args.level_type:
        env["LEVEL_TYPE"] = args.level_type
    stamp = time.strftime("%Y%m%d-%H%M%S")
    base = f"uz-staging-{commit[:12]}-{stamp}"
    checks: list[dict] = []
    created: list[str] = []

    def record(name: str, passed: bool, detail: str = "", required: bool = True) -> None:
        checks.append({"check": name, "passed": passed, "required": required, "detail": detail})
        print(f"[{'PASS' if passed else 'FAIL' if required else 'INFO'}] {name}{': ' + detail if detail else ''}")

    def start(name: str, offline: bool) -> None:
        command = ["run", "--detach", "--name", name, "--label", "unimatrix-zero.staging=true",
                   "--userns=keep-id", "--memory", f"{limit_mib}m", "--volume", f"{data}:/data:Z"]
        if offline:
            command.append("--network=none")
        elif args.join_port is not None:
            command += ["--publish", f"127.0.0.1:{args.join_port}:25565"]
        for key, value in env.items():
            command += ["--env", f"{key}={value}"]
        created.append(name)  # before run, so a container that fails to start is still removed
        podman(*command, image)

    def boot(name: str, label: str, previous: int, required: bool = True) -> bool:
        try:
            seconds = wait_ready(name, previous, args.timeout)
        except StagingError as error:
            record(f"{label}: server ready", False, str(error), required)
            return False
        record(f"{label}: server ready", True, f"{seconds}s", required)
        # A fresh world can refuse status pings for a few seconds after "Done"
        # (about 2 s with v3.0.0's mods); a server that never answers still fails.
        for attempt in range(1, HEALTH_ATTEMPTS + 1):
            health = podman("exec", name, "mc-health", check=False)
            if health.returncode == 0 or attempt == HEALTH_ATTEMPTS:
                break
            time.sleep(HEALTH_RETRY_SECONDS)
        record(f"{label}: mc-health", health.returncode == 0,
               f"{health.stdout.strip()[-200:]} (attempt {attempt})", required)
        players = podman("exec", name, "rcon-cli", "list", check=False)
        record(f"{label}: console (rcon-cli list)", players.returncode == 0, players.stdout.strip(), required)
        matched = not any(compare(baseline, hash_mods_dir(data / "mods")))
        record(f"{label}: mods unchanged after boot", matched, "", required)
        record(f"{label}: trees/ unchanged after boot", hash_tree(data, "trees") == trees, f"{len(trees)} files", required)
        return True

    def stop(name: str, label: str, required: bool = True) -> None:
        saves_before = len(SAVED.findall(container_logs(name)))
        podman("stop", "--time", "120", name, check=False)
        code = podman("inspect", "--format", "{{.State.ExitCode}}", name, check=False).stdout.strip()
        saved = len(SAVED.findall(container_logs(name))) > saves_before
        record(f"{label}: clean stop", code == "0" and saved, f"exit {code}, world saved: {saved}", required)

    report = {
        "commit": commit,
        "runtime": runtime,
        "image": image,
        "heap": args.heap,
        "container_memory_limit_mib": limit_mib,
        "server_config_files": config_count,
        "expected_jars": len(expected),
        "env": env,
        "datapacks": datapacks,
        **restore_report,
    }
    for check in pre_checks:
        record(*check)
    try:
        name = f"{base}-a"
        start(name, offline=False)
        if boot(name, "First boot", 0):
            logs = container_logs(name)
            count, ids = loaded_mod_ids(podman("exec", name, "rcon-cli", "neoforge", "mods", check=False).stdout)
            missing = sorted(expected_ids - ids)
            record("NeoForge loaded every staged mod", count > 0 and not missing,
                   f"{count} mod files including nested and built-in; missing: {missing or 'none'}")
            if datapacks:
                enabled = podman("exec", name, "rcon-cli", "datapack", "list", "enabled", check=False).stdout
                for pack in datapacks:
                    record(f"Datapack enabled: {pack}", f"file/{pack}" in enabled, enabled.strip()[-300:])
            if args.join_port is not None and args.join_wait > 0:
                print(f"Join test: connect to 127.0.0.1:{args.join_port}; waiting {args.join_wait}s", flush=True)
                time.sleep(args.join_wait)
                joins = len(JOINED.findall(container_logs(name)))
                record("Join test", joins > 0, f"{joins} join(s); player names stay in the local log", False)
            report["loader_mod_count"] = count
            java = podman("exec", name, "java", "-version", check=False).stdout.strip().splitlines()
            report["java"] = java[0] if java else ""
            report["mods_subdirectories"] = sorted(p.name for p in (data / "mods").iterdir() if p.is_dir())
            report["download_log_lines"] = [line.strip() for line in logs.splitlines()
                                            if DOWNLOAD_LINE.search(line)][:40]
            stop(name, "First boot")
            podman("start", name)
            if boot(name, "Restart", 1):
                stop(name, "Restart")
        else:
            podman("stop", "--time", "120", name, check=False)
        (workdir / "online.log").write_text(container_logs(name))
        if not args.skip_offline and all(c["passed"] for c in checks if c["required"]):
            name = f"{base}-offline"
            start(name, offline=True)
            if boot(name, "Offline restart (--network=none)", 0, required=False):
                stop(name, "Offline restart (--network=none)", required=False)
            else:
                podman("stop", "--time", "120", name, check=False)
            (workdir / "offline.log").write_text(container_logs(name))
    finally:
        if not args.keep_containers:
            for name in created:
                podman("rm", "--force", name, check=False)
        passed = bool(checks) and all(c["passed"] for c in checks if c["required"])
        report.update({"containers": created, "checks": checks, "passed": passed})
        (workdir / "boot-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Boot test {'PASSED' if passed else 'FAILED'}; report: {workdir / 'boot-report.json'}")
    return 0 if passed else 1


# --- CLI ---------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    stage = commands.add_parser("stage", help="resolve server JARs for one commit into a new artifact")
    stage.add_argument("--commit", required=True, help="Git revision; recorded as the full commit ID")
    stage.add_argument("--output", required=True, type=Path, help="new artifact directory (must not exist)")
    stage.add_argument("--cache", required=True, type=Path, help="download cache keyed by file hash")
    stage.add_argument("--previous", metavar="REVISION",
                       help="the release production runs now; adds deploy.sh and what it needs to update from it")

    verify = commands.add_parser("verify", help="compare JARs with an artifact manifest")
    verify.add_argument("--manifest", required=True, type=Path)
    source = verify.add_mutually_exclusive_group(required=True)
    source.add_argument("--mods-dir", type=Path, help="directory whose top-level *.jar files are checked")
    source.add_argument("--listing", type=Path, help="sha512sum output, such as the runbook inventory")

    boot = commands.add_parser("boot-test", help="start an artifact in a disposable Podman container")
    boot.add_argument("--artifact", required=True, type=Path)
    boot.add_argument("--workdir", required=True, type=Path, help="new disposable directory (must not exist)")
    boot.add_argument("--accept-eula", action="store_true", help="accept the Minecraft EULA for this test server")
    boot.add_argument("--image", default=DEFAULT_IMAGE)
    boot.add_argument("--heap", default="4G")
    boot.add_argument("--timeout", type=int, default=900, help="seconds to wait for each boot")
    boot.add_argument("--skip-offline", action="store_true", help="skip the --network=none restart")
    boot.add_argument("--keep-containers", action="store_true")
    boot.add_argument("--restore-archive", type=Path,
                      help="boot a backup of the server data directory (tar, optionally gzip or zstd, with ARCHIVE.sha256) "
                           "instead of the artifact; the manifest stays the baseline")
    boot.add_argument("--join-port", type=int, help="publish the game port on 127.0.0.1:PORT for a join test")
    boot.add_argument("--join-wait", type=int, default=0, help="seconds to hold the first boot open for joining")
    boot.add_argument("--level-type", help="world preset for the new world, as production's LEVEL_TYPE (e.g. wover:normal)")
    boot.add_argument("--datapack", action="append", metavar="PATH",
                      help="server/datapacks/NAME tracked at the artifact's commit, installed into the new world; repeatable")

    args = parser.parse_args(argv)
    handlers = {"stage": command_stage, "verify": command_verify, "boot-test": command_boot_test}
    try:
        return handlers[args.command](args)
    except StagingError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
