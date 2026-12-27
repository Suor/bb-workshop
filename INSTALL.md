# Setting up the workshop

This is for the agent. Do what the user asked for, ask only what you can't find out yourself. Tell
them before downloading anything big, and about the last part of `README.md`, "Before you start".

## 1. The folder

Clone this repo where the user wants it, the current folder if it's empty. In Windows links need
Developer Mode and `git clone -c core.symlinks=true`; if they still come out as small text files,
make `CLAUDE.md` a copy of `AGENTS.md`, `CLAUDE.local.md` of `AGENTS.local.md`, `.claude/CLAUDE.md`
of `MAP.md` and `.claude/skills` of `.agents/skills`, and hide that from git with `git update-index
--skip-worktree`.

Everything put into the folder besides the repo's own files is ignored by its git.

## 2. What to install

The base always, the rest by what the user does. When it's not clear, ask.

| What | For | Where to | From |
| --- | --- | --- | --- |
| Adam's modkit | base | `3rdparty/bbbuilder/` | `BBBuilder.zip` of [BBbuilder's release][bbb] |
| vanilla scripts | base | `base/data_001/` | `python3 bb.py unpack` |
| Modern Hooks | base | `3rdparty/Modern-Hooks/` | [MSUTeam/Modern-Hooks][mh] |
| MSU | base | `3rdparty/msu/` | [MSUTeam/MSU][msu] |
| stdlib | base | `stdlib/` | [Suor/battle-brothers-stdlib][stdlib] |
| bbtales | base | `bbtales/` | [Suor/bbtales][bbtales] |
| Adam's modhooks | old mods | `3rdparty/adams_hooks/` | [Nexus][adam], by the user |
| Rosetta | translations | `rosetta/` | [Suor/battle-brothers-rosetta][rosetta] |
| Reforged | its players | `3rdparty/reforged/` | [Battle-Modders/mod-reforged][rf] |
| Modular Vanilla | Reforged | `3rdparty/mod_modular_vanilla/` | [Battle-Modders][mv] |
| Legends | its players | `legends/` | [Legends-public][legends], about 1 GB |
| vanilla art | icons, sprites | `base/data_001/` | `python3 bb.py unpack 001 --all`, 1.3 GB |
| the user's mods | | `mods/<name>/` | their GitHub or folder |

Clone the repos, don't copy: fixes go back as pull requests. A mod with no sources around:
`python3 bb.py unpack <its zip>`.

- **Python** 3.11 or newer, nothing else from it.
- **Adam's modkit** is Windows programs. In Linux and macOS they need `wine`.
- **Reforged** from its sources is built by BBBuilder, the modkit is a part of it. It needs .NET 7
  or newer. In Linux and macOS that is its runtime for Windows of [.NET 8][dotnet],
  `dotnet-runtime-<version>-win-x64.zip`, unpacked into `3rdparty/bbbuilder/dotnet/`.
- **The game** is found through Steam or GOG. When it isn't, put `DATA_DIR=<its data dir>` into
  `.env`, all the settings are in `.env.sample`.
- **squirrel**, a standalone interpreter, 3.x: from the system's packages or built from
  [its sources][squirrel]. In Windows it may be left out, the modkit's `sq.exe` is used then.
- **bbtales** by its README, "Setup". It hasn't been tried in Windows or macOS yet: if it can't be
  made to work there, tell the user and check mods by `bb.py check` and in the game.
- A translation of the game itself is a `data_*.dat` in the game's data dir: `bb.py unpack 014` for
  the Russian one.

## 3. MAP.md

Write `MAP.md` in the root: the layout of dirs and some references, nothing else. Only what is
installed, paths relative to the root. Rules the user names go to `AGENTS.local.md` beside it.

~~~markdown
# Map of this workshop

## What is where

```
base/data_001/       # the game's scripts and ui, decompiled: look up classes, methods, constants
stdlib/              # utility library for mods
rosetta/             # localization framework; rosetta.py CLI
bbtales/             # scenario tests runner
3rdparty/
  msu/               # MSU, mod settings and compatibility library
mods/
  my_mod/            # own mod, github.com/user/my_mod
```

## Translating

We translate to German with Rosetta only. How to, terminology and style: `rosetta/TRANSLATING.md`.
~~~

## 4. Agents

`MAP.md` and `AGENTS.local.md` must be in the context of every session, in the root and in
`mods/<name>/` alike. Look which agents the user has (`claude`, `codex`, `agy`, others) and offer to
set up all of them.

- **Claude Code**: nothing to do, it reads both itself by the links `.claude/CLAUDE.md` and
  `CLAUDE.local.md`.
- **Codex**: the hook, in `~/.codex/hooks.json`. At the next start Codex shows "Hooks need review":
  the user chooses "Trust all and continue" themselves, tell them beforehand.
- **agy**: the hook, in `~/.gemini/config/hooks.json`.
- **Another one**: find in its docs how it loads instructions and session start hooks, and do the
  same by analogy.

Add it to what is in the file already, with the full path to `hook.py` here and the system's name of
Python. Codex:

```json
{"hooks": {"SessionStart": [{"hooks": [
  {"type": "command", "command": "python3 \"/path/to/workshop/hook.py\"",
   "additionalContextLimit": 0}]}]}}
```

agy:

```json
{"bb-workshop": {"SessionStart": [
  {"type": "command", "command": "python3 \"/path/to/workshop/hook.py\""}]}}
```

Claude Code looks for skills up to the git root only. For each mod with its own git link
`.agents/skills/*` into its `.claude/skills/` and add those to its `.git/info/exclude`.

## 5. Check

1. `python3 bb.py unpack --dry-run`: 0 new or changed.
2. `python3 ../../bb.py check` in one of the mods.
3. `python3 bbtales/bbtales.py <dir with a tale>` is green. No tale yet: write a small one.
4. A new session of each agent, in the root and in `mods/<name>/`, asked to name something from
   `MAP.md` without reading files, does.

Tell the user what is installed, what isn't and why, and a couple of things to ask for next.

## Updating

`git pull` here and in the repos inside; after the game updates, `python3 bb.py unpack`,
and the same for its translation, `unpack 014`. It takes the installed `.dat`, decompiles only what
changed, and moves what it replaces to `base/data_NNN.old/`: move that away first, so that it holds
one update. `--dry-run` lists the changes.

[bbb]: https://github.com/TaroEld/BBbuilder/releases/latest
[dotnet]: https://dotnet.microsoft.com/download/dotnet/8.0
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
