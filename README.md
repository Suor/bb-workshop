# Battle Brothers modding workshop

A folder to make Battle Brothers mods in with an AI agent: Claude Code, Codex, Antigravity or
another one. The agent sets it up itself: unpacks the game's scripts, gets the libraries, the tests
runner and instructions, then knows where everything is and how mods are made.

## Start

Open your agent in an empty folder and tell it what you want:

> Set up https://github.com/Suor/bb-workshop

> Set up https://github.com/Suor/bb-workshop. Get my mods from github and set up for German
> translations.

> Set up https://github.com/Suor/bb-workshop to fix mods for myself. I play Reforged.

It follows [INSTALL.md](INSTALL.md). You need the game itself, git and Python 3.11.

Then just ask, in this folder or in your mod's one:

> Make a mod: bandits drop twice as much gold.

> The game crashed, find out why.

> This mod breaks with Reforged, fix it: https://www.nexusmods.com/battlebrothers/mods/...

> Update German translation of my mod.

## What is inside

- [AGENTS.md](AGENTS.md) — how mods are made: hooks, idioms, the game's Squirrel, tests. The same
  for everybody.
- `MAP.md` — what you have and where. The agent writes it.
- `AGENTS.local.md` — your own rules, for any agent. Write them or tell the agent to.
- `bb.py` — checks a mod, zips and installs it, unpacks the game and others' mods, reads the log.
  Add your own commands in `tasks.py` ([how](docs/tasks.md)).
- `live_console/` — a mod letting the agent look into your running game and try fixes in it, by
  [its guide](live_console/LIVE.md).
- `mods/` — your mods, `3rdparty/` — those of others.

Learnt something others would trip over too? Tell the agent to send it here as a pull request.

## Before you start

The agent reads the game's decompiled scripts. They are taken from your own copy of the game and
stay on your machine, never publish them. Some still object: Legends' Discord server
[treats](https://discord.com/channels/547043336465154049/725270257346019338/1558546678611578985)
giving the game's code to an AI as piracy and bans for it.
