# Battle Brothers modding workshop

Tools and instructions to make Battle Brothers mods with an AI agent: Claude Code, Codex,
Antigravity or another one. What it allows you to do:

- develop and confirm mods automatically and fast
- repro and fix bugs from logs or even vague descriptions using
  [bbtales](https://github.com/Suor/bbtales)
- troubleshoot and live patch issues in a running game on the fly with
  [Live Console](live_console/LIVE.md)
- balance new content - items, skills, enemies, AI, whatnot - via running hordes of
  [simulations](docs/simulations.md)

The agent sets it up itself, you get:

- the basics: modkit, unpacked game scripts, common libraries
- common tricks and pitfalls
- skills, i.e. making graphics in BB style
- more instructions: translating stuff, handling 3rdparty mod bugs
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
The game crashed, fix and live patch
The ... mod breaks with Reforged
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
