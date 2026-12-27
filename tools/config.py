"""Where things are on this machine: found, or set in the environment or .env of the workshop."""
import os
import re
import shutil
import sys
from pathlib import Path

try:
    import winreg
except ImportError:
    winreg = None

ROOT = Path(__file__).resolve().parent.parent
APPID = "365360"
KIT = [ROOT / "3rdparty/bbbuilder/tools", ROOT / "base"]  # Adam's modkit


def value(name):
    env = ROOT / ".env"
    text = env.read_text(encoding="utf-8") if env.exists() else ""
    m = re.search(rf"^{name}=(.*)$", text, re.M)
    return os.environ.get(name) or (m and m[1].strip().strip("\"'"))


def setting(name):
    """A path set there."""
    path = value(name)
    return path and Path(path.replace("\\ ", " ")).expanduser()


def registry(hive, path, name):
    """The value in Windows' registry, None if there is none."""
    try:
        with winreg.OpenKey(getattr(winreg, hive), path) as key:
            return winreg.ExpandEnvironmentStrings(str(winreg.QueryValueEx(key, name)[0]))
    except (OSError, AttributeError):
        return None


def subkeys(hive, path):
    try:
        with winreg.OpenKey(getattr(winreg, hive), path) as key:
            return [winreg.EnumKey(key, i) for i in range(winreg.QueryInfoKey(key)[0])]
    except (OSError, AttributeError):
        return []


SOFTWARE = ("SOFTWARE", "SOFTWARE\\WOW6432Node")


def steam_dirs():
    """Steam's library dirs."""
    roots = [Path(p).expanduser() for p in (
        "~/.local/share/Steam", "~/.steam/steam", "~/.var/app/com.valvesoftware.Steam/data/Steam",
        "~/Library/Application Support/Steam", "C:/Program Files (x86)/Steam")]
    found = [registry("HKEY_CURRENT_USER", "Software\\Valve\\Steam", "SteamPath"),
             *(registry("HKEY_LOCAL_MACHINE", rf"{s}\Valve\Steam", "InstallPath")
               for s in SOFTWARE)]
    for root in [*roots, *(Path(p) for p in found if p)]:
        vdf = root / "steamapps/libraryfolders.vdf"
        if vdf.exists():
            for lib in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(encoding="utf-8")):
                yield Path(lib.replace("\\\\", "\\")) / "steamapps"


def gog_dirs():
    """Dirs of the game from GOG."""
    paths = [registry("HKEY_LOCAL_MACHINE", rf"{s}\GOG.com\Games\{id}", "path")
             for s in SOFTWARE for id in subkeys("HKEY_LOCAL_MACHINE", rf"{s}\GOG.com\Games")]
    return [Path(p) for p in (*paths, "C:/GOG Games/Battle Brothers")
            if p and "Battle Brothers" in p]


# Mods go there too
def data_dir():
    games = (g for dirs in ((d / "common/Battle Brothers" for d in steam_dirs()), gog_dirs())
             for g in dirs)
    found = (g / "data" for g in games)
    path = setting("DATA_DIR") or next((p for p in found if p.is_dir()), None)
    if not path or not path.is_dir():
        sys.exit("The game isn't found, put DATA_DIR=<its data dir> into .env")
    return path


# Of the original game and of modern-bb-engine, the last one played
def log_file():
    docs, modern = "Documents/Battle Brothers", "battle-brothers-modern"
    data = [os.environ.get("XDG_DATA_HOME"), os.environ.get("APPDATA"), "~/.local/share",
            "~/Library/Application Support"]
    dirs = [d / f"compatdata/{APPID}/pfx/drive_c/users/steamuser" / docs for d in steam_dirs()]
    # OneDrive or the user may have moved Documents
    moved = registry("HKEY_CURRENT_USER", "Software\\Microsoft\\Windows\\CurrentVersion"
                     "\\Explorer\\User Shell Folders", "Personal")
    homes = [Path.home() / docs, *([Path(moved) / "Battle Brothers"] if moved else [])]
    dirs += [d for home in homes for d in (home, home / modern)]
    dirs += [Path(d).expanduser() / modern for d in data if d]
    logs = [d / "log.html" for d in dirs if (d / "log.html").exists()]
    path = setting("LOG_FILE") or max(logs, key=lambda p: p.stat().st_mtime, default=None)
    if not path or not path.exists():
        sys.exit("The game's log isn't found, put LOG_FILE=<path to log.html> into .env")
    print(path, file=sys.stderr)
    return path


def exe(name):
    path = next((d / name for d in KIT if (d / name).exists()), None)
    if not path:
        sys.exit(f"No {name}, install Adam's modkit by INSTALL.md")
    return [path] if os.name == "nt" else ["wine", path]


def squirrel_cmd():
    found = shutil.which("squirrel")
    return [Path(found)] if found else exe("sq.exe")
