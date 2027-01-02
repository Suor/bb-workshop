"""Checking a mod and making its zip."""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path

import config
import mod

WINE_QUIET = {"WINEDEBUG": "-all"}
# AP_SLOTS: how many threads the queue has given
WORKERS = int(os.environ.get("AP_SLOTS") or max(1, (os.cpu_count() or 1) - 2))


# Helpers, without a docstring: `bb.py` lists only the tasks that have one

def run(*cmd, **kw):
    kw.setdefault("cwd", mod.DIR)
    code = subprocess.run([str(c) for c in cmd], **kw).returncode
    if code:
        sys.exit(code)


def git(*args, **kw):
    return subprocess.run(["git", *args], cwd=mod.DIR, capture_output=True, text=True,
                          encoding="utf-8", **kw).stdout


def has_repo():
    # A dir with no git of its own is ignored by the workshop's
    top = git("rev-parse", "--show-toplevel").strip()
    return bool(top) and Path(top).resolve() != mod.ROOT


# Its tag and version, of the current branch: another one may have a later release
def last_release():
    prefix = mod.TAG_NAME and mod.TAG_NAME + "-"
    tags = git("tag", "--merged", "HEAD", "--sort=v:refname", "--sort=creatordate", "--list",
               f"{prefix}[0-9]*", f"{prefix}v[0-9]*").split() if has_repo() else []
    return (tags[-1], tags[-1].removeprefix(prefix).removeprefix("v")) if tags else ("", "")


# 0.5.0+2-abc1234 is the mod's 2nd commit after 0.5.0, so later builds have greater numbers.
# A time is added when its files are changed
def build_version():
    now = time.strftime("%Y%m%d.%H%M")
    hash = git("rev-parse", "--short", "HEAD").strip() if has_repo() else ""
    if not hash:
        return now
    tag, version = last_release()
    # Merges never make the full history shorter
    count = git("rev-list", "--count", "--full-history", f"{tag}..HEAD" if tag else "HEAD",
                "--", ".").strip()
    dirty = git("status", "--porcelain", "--", *mod.SOURCES)
    return f"{version or 0}+{count}-{hash}" + (f"-dirty.{now}" if dirty else "")


# What build_version() gives; earlier zips had it in their names, brief: 0.5.0+2, 0.5.0+2-dirty
BUILD = (r"\d[^+_]*\+\d+(?:-[0-9a-f]{7,})?(?:-dirty(?:\.\d{8}\.\d{4})?)?"
         r"|\d{8}\.\d{4}")


# Builds of a mod in the game's data dir, normally one
def installed(name):
    return [p for p in sorted(config.data_dir().glob("*_TMP.zip"))
            if re.fullmatch(rf"{re.escape(name)}(_({BUILD}))?_TMP\.zip", p.name)]


def preloads(names):
    return {n for n in names if n.startswith("scripts/!mods_preload/") and n.endswith(".nut")}


# Installing all the mods asks this of every zip for each mod
@cache
def zip_preloads(path, mtime):
    with zipfile.ZipFile(path) as z:
        return preloads(z.namelist())


# Other zips of the mod in the game's data dir, both would load
def copies():
    own = preloads(source_files())
    found = []
    for path in sorted(set(config.data_dir().glob("*.zip")) - set(installed(mod.zip_name()))):
        if not own.isdisjoint(zip_preloads(path, path.stat().st_mtime)):
            found.append(path)
    return found


# A build of ours or a release older than the sources, with all its scripts in git's history
def is_known(path):
    if path.name.endswith("_TMP.zip"):
        return True
    with zipfile.ZipFile(path) as z:
        blobs = [z.read(n) for n in z.namelist()
                 if n.endswith(".nut") and not n.rsplit("/", 1)[-1].startswith("i_")]
    shas = [hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() for b in blobs]
    return has_repo() and "missing" not in git("cat-file", "--batch-check", input="\n".join(shas))


# Has other mods too, which would go away with it
def is_pack(path):
    with zipfile.ZipFile(path) as z:
        others = preloads(z.namelist()) - preloads(source_files())
    return bool(others) and not is_known(path)


# Stops if these zips can't be replaced
def check_replaceable(paths):
    if packs := [p.name for p in paths if is_pack(p)]:
        sys.exit(f"Has other mods along with {mod.MOD_NAME}, sort it out by hand: "
                 + ", ".join(packs))
    if busy := [p.name for p in paths if in_use(p)]:
        sys.exit("Close the game to replace " + ", ".join(busy))


# A running game reads gfx from the zips it has open
def in_use(path):
    return bool(shutil.which("fuser")) and not subprocess.run(["fuser", "-s", path]).returncode


def put_away(path):
    dir = config.data_dir().parent / "replaced_mods"
    dir.mkdir(exist_ok=True)
    to, n = dir / path.name, 0
    while to.exists():
        n += 1
        to = dir / f"{path.name}.{n}"
    known = is_known(path)
    path.rename(to)
    print(f"Moved {path.name} to {dir}")
    if not known:
        print("WARNING: its scripts aren't in git, a newer release?")


def need_mod():
    if not mod.MOD_NAME:
        sys.exit(f"{mod.DIR} is no mod: neither scripts/!mods_preload nor MOD_NAME in a Makefile")


# Runs a test in Squirrel, whose errors only show in stderr
def squirrel(script, *args, cwd=None):
    dirs = {"STDLIB_DIR": "stdlib", "ROSETTA_DIR": "rosetta",
            "LEGENDS_DIR": "legends/scripts", "SCRIPTS_DIR": "base/data_001/scripts"}
    # One's own are in the root, others' are in 3rdparty/
    for name, path in dirs.items():
        root = mod.ROOT if (mod.ROOT / path).exists() else mod.ROOT / "3rdparty"
        dirs[name] = f"{root / path}{os.sep}"
    env = dirs | WINE_QUIET | os.environ
    p = subprocess.run([*config.squirrel_cmd(), script, *args], cwd=cwd or mod.DIR, env=env,
                       stderr=subprocess.PIPE)
    sys.stderr.buffer.write(p.stderr)
    if p.returncode or p.stderr:
        sys.exit(p.returncode or 1)


def rosetta(translation, *sources):
    sources = sources or [f for f in source_files() if f.endswith(".nut")]
    run(sys.executable, mod.ROOT / "rosetta/rosetta.py", "-qc", translation, *sources)


# What goes into the zip: git's files and the generated i_*, the rest is junk
def source_files():
    gone = git("ls-files", "-z", "--deleted", "--", *mod.SOURCES).split("\0")[:-1] \
        if has_repo() else []
    if gone and not os.environ.get("FORCE"):
        sys.exit("\n".join(["Committed files are missing, restore or `git rm` them, "
                            "FORCE=1 to go on:", *gone]))
    files = set()
    for d in mod.SOURCES:
        path = mod.DIR / d
        files.update([path] if path.is_file() else (p for p in path.rglob("*") if p.is_file()))
    names = {p.relative_to(mod.DIR).as_posix() for p in files}
    if has_repo() and not mod.WITH_IGNORED:
        known = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--",
                    *mod.SOURCES).split("\0")
        names = {n for n in names if n.rsplit("/", 1)[-1].startswith("i_")} | names & set(known)
    return sorted(names)


# The whole build is the name of an empty file there, the game can list these
BUILDS = "builds/"


# `old` is the zip to update, renamed to path if need be. A zip is replaced whole: a running game
# keeps reading the one it opened
def write_zip(path, names, old=None, extra=None, build=None):
    old, extra = old or path, extra or {}
    new = {n: zlib.crc32((mod.DIR / n).read_bytes()) for n in names}
    new |= {n: zlib.crc32(text.encode()) for n, text in extra.items()}
    if old.exists():
        with zipfile.ZipFile(old) as z:
            crcs = {i.filename: i.CRC for i in z.infolist() if not i.is_dir()}
        if path == old and new == {n: c for n, c in crcs.items() if not n.startswith(BUILDS)}:
            print(f"Archive is current: {old.name}")
            os.utime(old)
            return
    tmp = path.with_name(path.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
        for n in names:
            z.write(mod.DIR / n, n)
        for n, text in extra.items():
            z.writestr(n, text)
        if build:
            z.writestr(BUILDS + build + ".txt", "")
    if old.exists():
        old.replace(path)
    tmp.replace(path)
    print(path)


def check_compile():
    """compile every .nut to see if its syntax is right"""
    cmd, env = config.squirrel_cmd(), WINE_QUIET | os.environ
    out = os.devnull if cmd[-1].name != "sq.exe" else "NUL"

    def compile(path):
        return subprocess.run([*cmd, "-o", out, "-c", path], cwd=mod.DIR, env=env,
                              capture_output=True, text=True, errors="replace")

    # Dirs named with _ aren't the mod's, generated ones may lie there by thousands
    paths = sorted(p for p in mod.DIR.rglob("*.nut")
                   if not any(d[0] in "._" for d in p.relative_to(mod.DIR).parts[:-1]))
    with ThreadPoolExecutor(WORKERS) as pool:
        bad = [p for p in pool.map(compile, paths) if p.returncode]
    for p in bad:
        print(p.stdout + p.stderr, file=sys.stderr)
    if bad:
        sys.exit(1)
    print("Syntax OK")


def test():
    """check syntax and run test.nut"""
    mod.tasks["check_compile"]()
    for path in ("test.nut", "tests/test.nut"):
        if (mod.DIR / path).exists():
            squirrel(path)


def check_gfx():
    """look for 16-bit PNGs: the game's UI fails to load them silently"""
    def depth(path):
        with open(path, "rb") as f:
            head = f.read(25)
        return head[24] if head[:4] == b"\x89PNG" else 0

    pngs = [p for p in sorted((mod.DIR / "gfx").rglob("*.png")) if p.parent.name[0] != "_"
            and not any(part[0] == "_" for part in p.relative_to(mod.DIR).parts)]
    bad = [str(p.relative_to(mod.DIR)) for p in pngs if depth(p) == 16]
    if bad:
        sys.exit("\n".join(["16-bit PNGs, make them 8-bit:", *bad]))
    if pngs:
        print("GFX OK")


def check():
    """check everything: syntax, tests, pictures"""
    mod.tasks["test"]()
    mod.tasks["check_gfx"]()


def zip():
    """check and make a release zip, its version is the last git tag; FORCE=1 allows debug = true"""
    need_mod()
    mod.tasks["check"]()
    names = source_files()
    debug = [n for n in names if b"debug = true" in (mod.DIR / n).read_bytes().lower()]
    if debug and not os.environ.get("FORCE"):
        sys.exit("\n".join(["Debug statements found, FORCE=1 to go on:", *debug]))
    tag, version = last_release()
    name = mod.zip_name() + (f"_{version}" if tag else "")
    if has_repo() and git("diff", *([tag] if tag else []), "--name-only", "--", *mod.SOURCES):
        name += "_MODIFIED"
    write_zip(mod.DIR / f"{name}.zip", names)


def install():
    """check and put the mod into the game as <name>_TMP.zip in place of its other zips"""
    need_mod()
    mod.tasks["check"]()
    others = copies()
    check_replaceable(others)
    name, build = mod.zip_name(), build_version()
    old, *rest = installed(name) or [None]
    for path in rest:
        path.unlink()
    extra = mod.tasks["extra_files"]() if "extra_files" in mod.tasks else {}
    path = config.data_dir() / f"{name}_TMP.zip"
    write_zip(path, source_files(), old, extra, f"{name}_{build}")
    for path in others:
        put_away(path)


def clean():
    """remove the *_MODIFIED.zip"""
    for p in mod.DIR.glob("*_MODIFIED.zip"):
        p.unlink()
