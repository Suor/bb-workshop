import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import base
import config
import mod
from build import BUILDS, build_version, check_replaceable, copies, installed, put_away

WITH_IGNORED = True  # their authors ignore packed brushes, a mod needs them
BUILDER = mod.ROOT / "3rdparty/bbbuilder"


def check():
    """check syntax only: tests and pictures here are the authors' own"""
    base.check_compile()


def install():
    """check and put the mod into the game, Reforged is built by its authors' BBBuilder"""
    parts = _parts()
    if not parts:
        return base.install()
    names = {part: f"mod_{mod.MOD_NAME}_{part}" for part in parts}
    ours = [p for name in names.values() for p in installed(name)]
    others = [p for p in copies() if p not in ours]
    check_replaceable(others + ours)
    with tempfile.TemporaryDirectory(dir=config.data_dir().parent) as tmp:
        built = [_bbbuilder(Path(tmp), names[part], args) for part, args in parts.items()]
        for path in ours:
            path.unlink()
        for path in built:
            print(path.rename(config.data_dir() / path.name))
    for path in others:
        put_away(path)


# The zips Reforged consists of and BBBuilder's arguments for each, by the authors' lists
def _parts():
    path = mod.DIR / ".github/actions/build-mod/ModParts.psm1"
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    core, assets, registration = (
        re.findall("'([^']+)'", re.search(rf"^\${name} = (.*)", text, re.M)[1])
        for name in ("CoreFolders", "AssetsFolders", "AssetsRegistration"))
    rest = [d.name for d in mod.DIR.iterdir() if d.is_dir() and d.name not in core + assets]
    return {"core": ["-excludedfolders", ",".join(rest + assets + registration)],
            "assets": ["-excludedfolders", ",".join(rest + core),
                       "-includedfolders", ",".join(registration)]}


# Builds a zip into dir
def _bbbuilder(dir, name, args):
    build = f"{name}_{build_version()}"
    name = re.sub(r"-[0-9a-f]{7,}|\.\d{8}\.\d{4}", "", build) + "_TMP"
    exe, settings = BUILDER / "BBBuilder.exe", BUILDER / "tools/config.json"
    if not exe.exists():
        sys.exit("No BBBuilder.exe, install Adam's modkit by INSTALL.md")
    dotnet = BUILDER / "dotnet"
    if os.name != "nt" and not (dotnet / "dotnet.exe").exists():
        sys.exit("BBBuilder needs .NET for Windows, it runs under wine: download"
                 " dotnet-runtime-<version>-win-x64.zip from\n"
                 f"https://dotnet.microsoft.com/download/dotnet/8.0 and unpack it into {dotnet}/")

    def win(path):
        return str(path) if os.name == "nt" else "Z:" + str(path).replace("/", "\\")

    env = {"DOTNET_ROLL_FORWARD": "Major"} | os.environ
    if os.name != "nt":
        env |= {"WINEDEBUG": "-all", "DOTNET_ROOT": win(dotnet)}
    # It has no other way to be told where to put a zip
    kept = settings.read_bytes() if settings.exists() else None
    settings.write_text(json.dumps({
        "GamePath": win(dir), "ModPath": win(mod.DIR.parent), "FoldersArray": [], "MoveZip": True,
        "UseSteam": False, "Verbose": False, "SetPath": False, "LogTime": False}))
    try:
        p = subprocess.run([*([] if os.name == "nt" else ["wine"]), exe, "build", win(mod.DIR),
                            "-rebuild", *args, "-zipname", name], env=env, text=True,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    finally:
        settings.write_bytes(kept) if kept else settings.unlink()
    path = dir / f"{name}.zip"
    if p.returncode or not path.exists():
        sys.exit(f"{p.stdout}\nBBBuilder failed")
    with zipfile.ZipFile(path, "a") as z:
        z.writestr(BUILDS + build + ".txt", "")
    return path
