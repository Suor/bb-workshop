"""Where things are on this machine: found, or set in the environment or .env of the workshop."""
import os
import re
import shutil
import sys
from pathlib import Path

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


def steam_dirs():
    """Steam's library dirs."""
    roots = [Path(p).expanduser() for p in (
        "~/.local/share/Steam", "~/.steam/steam", "~/.var/app/com.valvesoftware.Steam/data/Steam",
        "~/Library/Application Support/Steam", "C:/Program Files (x86)/Steam")]
    for root in roots:
        vdf = root / "steamapps/libraryfolders.vdf"
        if vdf.exists():
            for lib in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(encoding="utf-8")):
                yield Path(lib.replace("\\\\", "\\")) / "steamapps"


# Mods go there too
def data_dir():
    found = (d / "common/Battle Brothers/data" for d in steam_dirs())
    path = setting("DATA_DIR") or next((p for p in found if p.is_dir()), None)
    if not path or not path.is_dir():
        sys.exit("The game isn't found, put DATA_DIR=<its data dir> into .env")
    return path


def log_file():
    docs = "Documents/Battle Brothers/log.html"
    proton = f"compatdata/{APPID}/pfx/drive_c/users/steamuser/{docs}"
    found = [d / proton for d in steam_dirs()] + [Path.home() / docs]
    path = setting("LOG_FILE") or next((p for p in found if p.exists()), None)
    if not path or not path.exists():
        sys.exit("The game's log isn't found, put LOG_FILE=<path to log.html> into .env")
    return path


def exe(name):
    path = next((d / name for d in KIT if (d / name).exists()), None)
    if not path:
        sys.exit(f"No {name}, install Adam's modkit by INSTALL.md")
    return [path] if os.name == "nt" else ["wine", path]


def squirrel_cmd():
    found = shutil.which("squirrel")
    return [Path(found)] if found else exe("sq.exe")
