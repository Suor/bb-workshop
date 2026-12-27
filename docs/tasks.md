# A mod's own settings and commands

`bb.py` tells a mod's name, dirs to zip and tags by its folder. To change any of them or add the
mod's own checks write a `tasks.py` in it:

```python
import base

MOD_NAME = "bard"                 # mod_bard_1.2.0.zip, the folder's name by default
TAG_NAME = "bard"                 # tags are bard-1.2.0, by default just 1.2.0
EXCLUDE = ["sketches"]            # dirs to leave out of the zip


def check():
    """run this mod's checks"""
    base.check()
    base.rosetta("bard/rosetta_ru.nut")
```

All dirs go into the zip, save for `tales`, `tests`, `docs`, `assets`, `readme_assets`, `unpacked*`,
`work` and those starting with `.` or `_`. `SOURCES = ["bard", "scripts"]` lists the only ones to
zip instead of `EXCLUDE`.

A function there is a command, or redefines one. Its docstring is shown by `bb.py` without
arguments, start it with a verb; a function without one isn't listed.

`base` is the level above: a `tasks.py` in a parent dir, then `tools/`. A command useful to
everybody goes to `tools/`, a personal one to `tasks.py` in the root, which isn't in git.

Helpers: `base.run`, `base.squirrel`, `base.rosetta`, `mod.DIR` (after `import mod`).
