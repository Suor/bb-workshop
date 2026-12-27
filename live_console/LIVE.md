# Working with a running game

The Live Console mod polls `live.py` from the game's page and runs what it gets; `::Live` in the game holds the mod
and its patching helpers (`live_console/live.nut`). Install it with `python3 bb.py install live_console` and
restart the game. It needs MSU, Modern Hooks and stdlib.

It gives full control over the game to whoever answers it, so it asks this computer only, and no release for players
should require it.

## Queries

```bash
./live.py sq '::World.Assets.getMoney()'   # an expression's value
./live.py sq - < probe.nut                 # statements, `return x` for a value
./live.py js 'Screens.WorldScreen.isVisible()'
```

A query is code in the player's game: one that throws puts an error in their log, one that loops forever hangs the
game. Bound every loop over a chain (`SuperName`, delegates) with a depth limit.

## Games on other computers

Put `LIVE_SERVER=https://<address>` into the workshop's `.env` and install the mod again: that build asks there too,
release zips never do. `live.py` listens for these games on 127.0.0.1:7780, forward the address to it, e.g. with
Tailscale Funnel. Give the build only to those who agree to have code run in their game.

`--clients` lists the games polling, `--name <id> x1` names one, `--client x1` talks to it:
`./live.py --client x1 sq '::World.Assets.getMoney()'`.

## The watcher

`./live.py --watch` holds the ports and writes `watch.log`: games coming and going, battles, errors,
patches. When starting work on someone's game, subscribe to its events at once. In Claude Code give
this to Monitor, with the longest timeout, and start it again each time it expires:

```bash
./live.py --watch x1 2>&1 | grep -E --line-buffered 'ERROR|game is|patch|Traceback'
```

An agent with nothing like that follows `./live.py --watch x1` in the background, or has the events
typed into its terminal:

```bash
./live.py --notify 'tmux send-keys -t <pane> {} Enter' x1 --match 'ERROR|game is|patch' \
    --skip 'activeEntity null'
```

The command runs without a shell, again in 10 s if it fails, and gets in the way of a user typing
there. The same `--notify '<command>'` with `--off` stops it.

## Live patches

First subscribe to the game's events (The watcher): a patch's errors show only there.

A fix not yet in the player's build goes in as `patches/<client>/<name>.nut`. The watcher sends it once each game run
while the mod's build is the one its first line names, and marks it obsolete once the player installs another:

```squirrel
// patches: mod_autopilot_new 3.0.0+12-741121b
return ::Live.hook("autopilot_hold_q", "scripts/states/tactical_state", function (q) {
    q.helper_handleContextualKeyInput = @(__original) function (_key) { ... }
});
```

The build is the whole one, see the game's latest `updated` line in `watch.log`. To send a patch at once:
`./live.py --client x1 sq - < patches/x1/<name>.nut`, it answers `<src>: N methods in M tables` for each hook, as
the watcher's `patched` line does.

`::Live.hook(name, src, fn)` takes a hook as `mod.hook` does and wraps the methods `src` has itself:

- in its prototype and in the copy of it every descendant's prototype holds under `SuperName`, which `new()` copies:
  objects made later get it;
- in objects made before: actors with their skills, items, agents and behaviors, the stash, the states with their
  screens, the turn bar, the camera director (`::Live.objects()`).

A fix of the page goes in as `<name>.js` with the same first line, its last expression is the answer. It has nothing
like `::Live.hook`: change the prototype and the elements already made, and make sending it again harmless.

So a patch lasts the game run, through battles and loads. Sent again, it replaces its own wrappers.

Never hook `use` of `scripts/skills/skill`: under Reforged and MSU every attack then failed with a wrong `this`,
and the battle stayed stuck after unwrapping too (2026-12-18). Hook a leaf skill or a behavior instead.

A whole hook file of a mod, absent from the running build, goes in as it is:

```bash
{ echo "// patches: mod_fixes <build>"; echo 'local mod = ::Live.mod("fixes_camera_focus");'
  tail -n +2 ../fixes/fixes/camera_focus.nut; echo "return mod.Result;"; } > patches/x1/fixes_camera_focus.nut
```

A hook the running build already has is not sent again, the patch would wrap it twice: write one fixing its result.

A method handed out as a function at creation keeps the old one: `tooltip_screen` gives `tooltip_events`' queries
to its `Tooltip` module as listeners, so after hooking one set it again, e.g.
`s.Tooltip.setOnQueryUIItemTooltipDataListener(s.TooltipEvents.onQueryUIItemTooltipData)` with `s = ::TooltipScreen.m`.

Never:

- patch one object (`::Tactical.State.get()`, an actor): it lasts till that object is gone, the next battle has a new
  state;
- make wrappers in a `foreach`: in Squirrel 3.0 its closures share the loop's variables, so each calls the last
  original.

`::Live.patch(name, src, {method = function () {...}})` replaces methods outright.
