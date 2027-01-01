# Battle Brothers modding workshop

A folder to make Battle Brothers mods in with an AI agent: Claude Code, Codex, Antigravity or
another one. The agent sets it up itself, you get:

- the basics: modkit, unpacked game scripts, common libraries
- [bbtales](https://github.com/Suor/bbtales) and an engine, with instructions on how to repro bugs
  or develop and confirm mods automatically and fast
- common tricks and pitfalls
- some skills, i.e. making graphics in BB style
- more instructions: translating mods, handling 3rdparty mod bugs
- ready to use hooks for Claude, Codex and Antigravity, the rest will need to set up themselves,
  but they usually do NP

## Start

Open your agent in an empty folder and tell it what you want:

```
Set up https://github.com/Suor/bb-workshop
Set up https://github.com/Suor/bb-workshop. Get my mods from github and set up for German translations.
Set up https://github.com/Suor/bb-workshop to fix mods for myself. I play Reforged.
```

It follows [INSTALL.md](INSTALL.md). You need the game itself, git and Python 3.12 or newer.

Then just ask, in this folder or in your mod's one:

```
Make a mod: bandits drop twice as much gold
The game crashed, find out why
The ... mod breaks with Reforged, fix it
```

## What's inside

- [AGENTS.md](AGENTS.md) — how mods are made: hooks, idioms, the game's Squirrel, tests. The same
  for everybody.
- `MAP.md` — what you have and where. The agent writes it.
- `AGENTS.local.md` — your own rules, for any agent. Write them or tell the agent to.
- `bb.py` — checks a mod, zips and installs it, unpacks the game and others' mods, reads the log.
  Add your own commands in `tasks.py` ([how](docs/tasks.md)).
- `live_console/` — a mod letting the agent look into your running game and try fixes in it, by
  [its guide](live_console/LIVE.md).
- `mods/` — your mods, `3rdparty/` — others' mods and libraries.

Learnt something others would trip over too? Tell the agent to send it here as a pull request.
