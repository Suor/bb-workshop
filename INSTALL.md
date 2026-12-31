# Setting up the workshop

This is for the agent. Do what the user asked for, ask only what you can't find out yourself. Tell
them before downloading anything big.

## 1. The folder

Clone this repo where the user wants it, the current folder if it's empty. Everything put there
besides the repo's own files is ignored by its git.

In Windows the repo's links come out as small text files. Replace them, in `cmd`, no admin rights
needed:

```bat
echo @AGENTS.md> CLAUDE.md
echo @AGENTS.local.md> CLAUDE.local.md
echo @../MAP.md> .claude\CLAUDE.md
del .claude\skills
mklink /J .claude\skills .agents\skills
git update-index --skip-worktree CLAUDE.md CLAUDE.local.md .claude/CLAUDE.md .claude/skills
```

## 2. What to install

The base always, the rest by what the user does. When it's not clear, ask.

| What | For | Where to | From |
| --- | --- | --- | --- |
| BBBuilder by TaroEld, Adam's modkit in it | base | `modkit/` | [BBBuilder.zip][bbb] |
| the game's scripts | base | `base/data_001/` | `bb.py unpack`; `--all`, 1.3 GB: gfx, sounds too |
| Modern Hooks | base | `3rdparty/Modern-Hooks/` | [Modern-Hooks][mh] |
| MSU | base | `3rdparty/msu/` | [MSU][msu] |
| bbtales | base | `bbtales/` | [bbtales][bbtales] |
| stdlib | unit tests, mods using it | `3rdparty/stdlib/` | [battle-brothers-stdlib][stdlib] |
| Adam's modhooks | old mods | `3rdparty/adams_hooks/` | [Nexus][adam], by the user |
| Rosetta | translations | `rosetta/` | [battle-brothers-rosetta][rosetta] |
| Reforged | its players | `3rdparty/reforged/` | [mod-reforged][rf] |
| Modular Vanilla | Reforged | `3rdparty/mod_modular_vanilla/` | [mod_modular_vanilla][mv] |
| Legends | its players | `3rdparty/legends/` | [Legends-public][legends], about 1 GB |
| the user's mods | | `mods/<name>/` | their GitHub or folder |

Clone the repos, don't copy: fixes go back as pull requests. A mod with no sources around:
`python3 bb.py unpack <its zip>` puts it into `3rdparty/<zip's name>/`, add a dir to put it there
instead.

- **Python** 3.12 or newer, no packages.
- **Drawing icons**, if the user will: Codex, ImageMagick, `numpy` and `pillow` for Python.
- **The modkit** is Windows programs: `bbsq.exe` and `nutcracker.exe` decompile the game's scripts,
  `bbrusher.exe` packs sprites. In Linux and macOS they need `wine`.
  Unpacking the game may take 10 minutes or more there, silently: it's not stuck.
- **The game** is found through Steam or GOG. When it isn't, put `DATA_DIR=<its data dir>` into
  `.env`, all the settings are in `.env.sample`.
- **squirrel**, a standalone interpreter, 3.x: from the system's packages or built from
  [its sources][squirrel]. In Windows it may be left out, the modkit's `sq.exe` is used then.
- **bbtales** by its README, "Setup". It hasn't been tried in Windows or macOS yet: if it can't be
  made to work there, tell the user and check mods by `bb.py check` and in the game.
  A translation installed into the game breaks tales: leave its `data_*.dat` out in
  `bbtales/bbtales.toml`, see "Languages" in the README.
- **A translation of the game itself**, for translators: get the one for their language and refer to
  it in `MAP.md`. The Russian one is `bb.py unpack 014`.

## 3. MAP.md

Write `MAP.md` in the root: the layout of dirs and some references, nothing else. Only what is
installed, paths relative to the root. Rules the user names go to `AGENTS.local.md` beside it.

~~~markdown
# Map of this workshop

## What is where

```
base/data_001/       # the game unpacked, graphics and sounds too
  scripts/           # its Squirrel, decompiled: look up classes, methods, constants
  ui/                # its JS and CSS: screens, tooltips
rosetta/             # localization framework; rosetta.py CLI
bbtales/             # scenario tests runner
modkit/              # BBBuilder with Adam's modkit, bb.py runs its programs
3rdparty/
  msu/               # MSU, mod settings and compatibility library
  stdlib/            # utility library for mods
mods/
  my_mod/            # own mod, github.com/user/my_mod
```

## Translating

We translate to German with Rosetta only. How to: `rosetta/TRANSLATING.md`. German terminology and
style, our own: `TRANSLATING_DE.md`.
~~~

## 4. Agents

`MAP.md` and `AGENTS.local.md` must be in the context of every session, in the root and in
`mods/<name>/` alike. Look which agents the user has (`claude`, `codex`, `agy`, others) and offer to
set up all of them.

- **Claude Code** reads both itself, by `.claude/CLAUDE.md` and `CLAUDE.local.md`. At the first
  start in a mod it asks to allow external imports: the user chooses "Yes" themselves, tell them
  beforehand. "No" is preselected, and it won't ask again.
- **Codex, agy**: add a session start hook running `hook.py` here to the user's own config. Its
  output is long, see that it isn't cut. Codex asks to trust a new hook at the next start: the user
  does that themselves, tell them beforehand.
- **Another one**: the same, teach `hook.py` its output format if it differs.

Claude Code looks for skills up to the git root only. For each mod with its own git link
`.agents/skills/*` into its `.claude/skills/` and add those to its `.git/info/exclude`.

## 5. Check

1. `python3 bb.py unpack --dry-run`: 0 new or changed.
2. `python3 ../../bb.py check` in one of the mods.
3. `python3 bbtales/bbtales.py smoke` is green. The first run builds the engine, it takes a while.
4. A new session of each agent, in the root and in `mods/<name>/`, asked to name something from
   `MAP.md` without reading files, does.

Tell the user what is installed, what isn't and why, and a couple of things to ask for next.

## Updating

`git pull` here and in the repos inside; after the game updates, `python3 bb.py unpack`, and the
same command its translation was unpacked with. It decompiles only what changed, and moves what it
replaces to `<dir>.old/`, `base/data_001.old/` for the game: move that away first, so that it holds
one update. `--dry-run` lists the changes.

[bbb]: https://github.com/TaroEld/BBbuilder/releases/latest/download/BBBuilder.zip
[mh]: https://github.com/MSUTeam/Modern-Hooks
[msu]: https://github.com/MSUTeam/MSU
[stdlib]: https://github.com/Suor/battle-brothers-stdlib
[bbtales]: https://github.com/Suor/bbtales
[adam]: https://www.nexusmods.com/battlebrothers/mods/42
[rosetta]: https://github.com/Suor/battle-brothers-rosetta
[rf]: https://github.com/Battle-Modders/mod-reforged
[mv]: https://github.com/Battle-Modders/mod_modular_vanilla
[legends]: https://github.com/Battle-Brothers-Legends/Legends-public
[squirrel]: https://github.com/albertodemichelis/squirrel
