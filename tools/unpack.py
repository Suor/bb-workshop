"""Unpacking and decompiling the game and mods, with Adam's modkit."""
import argparse
import contextlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import mod
from config import data_dir, exe
from build import WINE_QUIET, WORKERS

WINE_NOISE = re.compile(r"libEGL|pci id|fixme|dri2 screen|^\s*$")
EMPTY_FOR = re.compile(rb"for\( ; ([^\r\n]*);  \)(\r?\n)(\t*)\{\r?\n\t*\}")
DLC = "scripts/dlc/"
QUOTES = bytes.maketrans(b"\x91\x92\x93\x94", b"''\"\"")


def kit(name, *args, **kw):
    env = WINE_QUIET | os.environ
    return subprocess.run([*exe(name), *args], capture_output=True, env=env, **kw)


# nutcracker turns `if (c) continue;` into an endless `for( ; c;  ) {}`
def fix_loops(code):
    return EMPTY_FOR.sub(rb"if (\1)\2\3{\2\3\tcontinue;\2\3}", code)


def decompiled(cnut):
    with tempfile.TemporaryDirectory() as dir:
        tmp = Path(dir) / "tmp.cnut"

        def attempt(change=None):
            tmp.write_bytes(cnut)
            if kit("bbsq.exe", "-d", tmp.name, cwd=dir).returncode:
                return None
            if change:
                tmp.write_bytes(change(tmp.read_bytes()))
            p = kit("nutcracker.exe", tmp.name, cwd=dir)
            return p.stdout if p.returncode == 0 and p.stdout else None

        # It fails on cp1252 quotes in long texts, made ASCII they keep the length
        code = attempt() or attempt(lambda data: re.sub(
            rb"[\x20-\x7e\x91-\x94]{20,}", lambda m: m[0].translate(QUOTES), data))
        return code and fix_loops(code)


# Decompiles in place, a .cnut is kept as .cnut.bak to tell later if it changed
def decompile_all(paths):
    if not paths:
        return
    exe("bbsq.exe"), exe("nutcracker.exe")  # fail early
    print(f"Decompiling {len(paths)} files", flush=True)
    if hasattr(os, "nice"):
        os.nice(10)

    def one(path):
        code = decompiled(path.read_bytes())
        if code:
            path.with_suffix(".nut").write_bytes(code)
            path.replace(path.with_name(path.name + ".bak"))
        return code

    with ThreadPoolExecutor(WORKERS) as pool:
        failed = [p for p, code in zip(paths, pool.map(one, paths)) if not code]
    if failed:
        sys.exit("\n".join(["FAILED to decompile:", *map(str, failed)]))


def unpack(*args):
    """extract and decompile the game or a mod: unpack [001|014|ZIP|DIR] [TO] [--all] [--dry-run]

    001 is the game's scripts and ui, they go to base/data_001; a mod goes to 3rdparty/<its name>.
    Run again after a game update, it takes only what changed; the replaced goes to <TO>.old/.
    --all takes pictures and sounds too, once unpacked they are kept up to date without it.
    """
    ap = argparse.ArgumentParser("bb.py unpack")
    ap.add_argument("what", nargs="?", default="001", help="001, 014, a zip or a dir")
    ap.add_argument("to", nargs="?", type=Path,
                    help="base/data_NNN for the game, 3rdparty/<its name> for a mod if omitted")
    ap.add_argument("--all", action="store_true", help="pictures and sounds too")
    ap.add_argument("--dry-run", action="store_true", help="only list the changes")
    opts = ap.parse_intermixed_args(args)
    what, to = opts.what, opts.to
    source = Path(what)
    if source.is_dir():
        decompile_all(sorted(source.rglob("*.cnut")))
        return
    vanilla = re.fullmatch(r"\d{3}", what)
    if vanilla:
        source = data_dir() / f"data_{what}.dat"
    if not source.is_file():
        sys.exit(f"unpack: no {source}")
    to = to or (mod.ROOT / f"base/data_{what}" if vanilla else mod.ROOT / "3rdparty" / source.stem)

    dats = [source, *(dlcs(source) if what == "001" else ())]
    with contextlib.ExitStack() as stack:
        zips = [stack.enter_context(zipfile.ZipFile(p)) for p in dats]
        origin = {i.filename: (z, i) for z in reversed(zips) for i in z.infolist()
                  if not i.is_dir() and (z is zips[0] or i.filename.startswith(DLC))}
        infos = [i for _, i in origin.values()]
        if vanilla and not opts.all:
            tops = {"scripts", "ui"} | ({p.name for p in to.iterdir()} if to.exists() else set())
            infos = [i for i in infos if i.filename.split("/")[0] in tops]
        changed = [i for i in infos if differs(i, to / i.filename)]
        names = {i.filename for i in infos}
        gone = [p for p in to.rglob("*") if p.is_file() and not from_archive(p, to, names)]
        same = len(infos) - len(changed)
        print(f"{to}: {len(changed)} new or changed, {same} same, {len(gone)} gone")
        if opts.dry_run:
            print(*[i.filename for i in changed], *[f"gone: {p.relative_to(to)}" for p in gone],
                  sep="\n")
            return
        for i in changed:
            path = to / i.filename
            put_away(path, to)
            origin[i.filename][0].extract(i, to)
    for p in gone:
        put_away(p, to)
    decompile_all([to / i.filename for i in changed if i.filename.endswith(".cnut")])


# preload.nut includes the DLCs' init scripts, each in its own .dat with no other scripts
def dlcs(main):
    for path in sorted(main.parent.glob("data_*.dat")):
        with zipfile.ZipFile(path) as z:
            scripts = [n for n in z.namelist() if n.startswith("scripts/") and n[-1] != "/"]
        if scripts and all(n.startswith(DLC) for n in scripts):
            yield path


def differs(info, path):
    if path.suffix == ".cnut":
        path = next((p for p in (path.with_name(path.name + ".bak"), path) if p.exists()), path)
    return not (path.is_file() and path.stat().st_size == info.file_size
                and zlib.crc32(path.read_bytes()) == info.CRC)


# A decompiled .nut without its .cnut.bak was put there by hand
def from_archive(path, to, names):
    name = path.relative_to(to).as_posix().removesuffix(".bak")
    return path.suffix == ".nut" or name in names


def put_away(path, to):
    old = to.with_name(to.name + ".old")
    name = path.name.removesuffix(".bak")
    olds = [path, path.with_name(name + ".bak")]
    if name.endswith(".cnut"):
        olds.append(path.with_name(name).with_suffix(".nut"))
    for p in olds:
        if p.exists():
            dest = old / p.relative_to(to)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(p, dest)


def pack_cnut(dir="scripts"):
    """compile and encrypt every .nut of a dir into .cnut beside it"""
    for path in sorted(Path(dir).rglob("*.nut")):
        cnut = path.with_suffix(".cnut")
        for cmd in (["sq.exe", "-o", cnut, "-c", path], ["bbsq.exe", "-e", cnut]):
            p = kit(*cmd)
            if p.returncode:
                sys.exit(f"{path}: {(p.stdout + p.stderr).decode(errors='replace')}")
        print(cnut)


def brush(*args):
    """unpack or pack a sprite sheet: brush unpack|pack [--gfxPath DIR] FILE.brush DIR"""
    p = kit("bbrusher.exe", *args)
    for line in (p.stdout + p.stderr).decode(errors="replace").splitlines():
        if not WINE_NOISE.search(line):
            print(line)
    sys.exit(p.returncode)
