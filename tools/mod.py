"""The mod a task runs on. Its Makefile or tasks.py may declare the DECLARED, all optional."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECLARED = ("MOD_NAME", "TAG_NAME", "SOURCES", "EXCLUDE", "INCLUDES", "ZIP_PREFIX", "WITH_IGNORED")
NOT_SOURCES = {"tales", "tests", "docs", "assets", "readme_assets", "unpacked", "unpacked_brushes",
               "work"}

tasks = {}  # all tasks, redefined ones as redefined: tasks["check"]() is the mod's own check


def set_dir(dir):
    global DIR, MOD_NAME, TAG_NAME, EXCLUDE, INCLUDES, ZIP_PREFIX, WITH_IGNORED, declared
    DIR, declared = dir, set()
    is_mod = (dir / "scripts/!mods_preload").is_dir()
    MOD_NAME = dir.name.removeprefix("mod_") if is_mod else ""
    globals().pop("SOURCES", None)
    TAG_NAME, EXCLUDE, INCLUDES, ZIP_PREFIX, WITH_IGNORED = "", [], [], "mod_", False
    makefile = dir / "Makefile"
    text = makefile.read_text(encoding="utf-8") if makefile.exists() else ""
    for name, value in re.findall(r"^([A-Z_]+)[ \t]*=[ \t]*(.*)$", text, re.M):
        if name in DECLARED:
            declared.add(name)
            value = re.sub(r"\$\(wildcard ([^)]*)\)", r"\1", value).strip().strip("\"'")
            globals()[name] = value.split() if name in ("SOURCES", "EXCLUDE", "INCLUDES") else value


# SOURCES not declared: listed anew each time, copying INCLUDES may add a dir
def __getattr__(name):
    if name != "SOURCES":
        raise AttributeError(name)
    if not (DIR / "scripts/!mods_preload").is_dir():
        return []
    return sorted(d.name for d in DIR.iterdir() if d.is_dir() and d.name[0] not in "._"
                  and d.name not in NOT_SOURCES and d.name not in EXCLUDE)


def zip_name():
    return ZIP_PREFIX + MOD_NAME
