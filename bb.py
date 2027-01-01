#!/usr/bin/env python3
"""bb.py TASK [DIR]: runs a task, on the mod in DIR if given. `bb.py` alone lists them.

A task with arguments of its own takes the mod's dir by -d DIR, anywhere in the line.

Tasks are functions. The common ones are in tools/, each tasks.py from here down to the current dir
adds its own or redefines them. There `import base` is the level above: base.check() is its check.
"""
import importlib
import inspect
import os
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
sys.dont_write_bytecode = True
import mod  # noqa: E402


def load(cwd):
    """The lowest level, the ones above it merged in."""
    level = importlib.import_module("base")
    dirs = [d for d in (*reversed(cwd.parents), cwd) if d == ROOT or ROOT in d.parents]
    paths = dict.fromkeys((d / "tasks.py").resolve() for d in dirs if (d / "tasks.py").exists())
    marks = ("tasks.py", "Makefile", "scripts/!mods_preload")
    mod.set_dir(next((d for d in reversed(dirs) if any((d / m).exists() for m in marks)), cwd))
    for path in paths:
        sys.modules["base"], above = level, level
        level = types.ModuleType("base")
        level.__file__ = str(path)
        exec(compile(path.read_text(encoding="utf-8"), path, "exec"), vars(level))
        for name, value in vars(above).items():
            vars(level).setdefault(name, value)
    mod.tasks = {k: v for k, v in vars(level).items() if inspect.isfunction(v) and k[0] != "_"}
    own = {k: v for k, v in vars(level).items() if k in mod.DECLARED}
    vars(mod).update(own)
    if {"SOURCES", "EXCLUDE"} <= mod.declared | set(own):
        sys.exit(f"{mod.DIR} declares both SOURCES and EXCLUDE, leave one")


def has_args(name):
    task = getattr(importlib.import_module("base"), name.replace("-", "_"), None)
    return bool(task and inspect.signature(task).parameters)


def main(name=None, *args):
    load(Path.cwd())
    task = mod.tasks.get((name or "").replace("-", "_"))
    if not task:
        for k, v in sorted(mod.tasks.items()):
            if v.__doc__:
                print(f"{k:16} {inspect.getdoc(v).splitlines()[0]}")
        sys.exit(f"\nNo task {name}" if name else 0)
    try:
        inspect.signature(task).bind(*args)
    except TypeError as e:
        sys.exit(f"{name}: {e}\n{name}{inspect.signature(task)}: {inspect.getdoc(task)}")
    task(*args)


if __name__ == "__main__":
    args = sys.argv[1:]
    # The queued command may have a -d of its own
    if "-d" in args and args[0] != "queue":
        i = args.index("-d")
        if not args[i + 1:] or not os.path.isdir(args[i + 1]):
            sys.exit("bb.py TASK -d DIR: no such dir")
        os.chdir(args[i + 1])
        del args[i:i + 2]
    elif len(args) == 2 and os.path.isdir(args[1]) and not has_args(args[0]):
        os.chdir(args.pop())
    main(*args)
