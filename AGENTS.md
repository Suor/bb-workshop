# Battle Brothers modding workshop

Mods for Battle Brothers, written in Squirrel (`.nut` files). The game is a tactical rogue-like set
in medieval Europe with some low fantasy stuff like witches, weidegangers, greenskins.

What is where on this machine and what we translate with is in `MAP.md`, the user's own rules are in
`AGENTS.local.md`. If their text isn't in your context yet, read the files before anything else:

@MAP.md
@[MAP.md](MAP.md)
@[AGENTS.local.md](AGENTS.local.md)

Something needed is not in the map: it isn't installed, `INSTALL.md` tells how. After installing
or moving something update `MAP.md`. It is yours to write, `AGENTS.local.md` is the user's: add a
rule there when they ask to remember one.

## Docs

Read the one for your task before you start:

- `docs/simulations.md`: balance new content or measure the AI, by simulating battles, not by
  reasoning.
- `docs/tasks.md`: change a mod's name, tags or dirs to zip, add its own checks and commands.
- `live_console/LIVE.md`: look into a running game, patch it live.
- `bbtales/AGENTS.md`, `bbtales/README.md`: write and run tales.

## The way of mod dev

1. Tales first, then code. A bug is reproduced with our mod alone, then with the player's mods in
   their versions. Can't repeat what a player saw: your setup differs, find how.
2. See how vanilla and our other mods do it, in code and in looks, and do the same.
3. A tool (bbtales, rosetta, stdlib, ...) lacking something we need: add it there.
4. A tool with a bug: fix it.
5. Work that belongs to another mod is done in that mod.
6. What is seen on the screen: look at it in the game yourself, each state of it (empty, long, every
   language).
7. Think of the consequences: campaigns already going, the mod added to or removed from one, other
   mods changing the same. Saves are tested by `// stages:`, see the example in `bbtales/README.md`.
8. Before you stop, committing or not, and before each commit: `bb.py check` of every mod you
   changed. Never leave a mod broken: the user installs what is in the tree. Smoke tales, and all
   the others in the original game (`--env game`), run before a release and after extensive changes.
9. "Not checked" in a report is work not done: check it, then report.

## Commands

`bb.py` in the workshop's root runs them, without arguments it lists them. Name the mod's dir
after the task: `python3 bb.py check mods/my_mod`. Without it the current dir is the mod.

- `check` compiles every `.nut`, runs `test.nut` and the mod's own checks, looks for 16-bit PNGs,
  which the game can't show.
- `install` checks the mod and puts it into the game's data dir in place of its previous build, as
  `mod_<name>_TMP.zip`. Its version is the name of a file inside,
  `builds/mod_<name>_0.5.0+2-abc1234.txt`: the 2nd commit after 0.5.0, `-dirty.<time>` is added
  with uncommitted changes. In the game
  `::IO.enumerateFiles("builds/")` lists all of them.
- `zip` checks the mod and makes a release zip. It takes the version from the last git tag and adds
  `_MODIFIED` if the sources have changed since.
- `log` shows the first errors of the game's log with their stacks, `log_rows` shows the whole log
  as text.
- `unpack` extracts and decompiles the game's scripts, or a mod with `.cnut` files. `pack_cnut`
  compiles them back.
- `brush` unpacks and packs sprite sheets.
- `queue` runs a command on threads shared by all the agents here, 2 are left for the user:
  `bb.py queue 4-12 bbtales/bbtales.py -j SLOTS ...`. Start by it all that takes more than a thread
  or a minute, see "The run" in `docs/simulations.md`. Linux and macOS.

A mod needs no setup for these.

### Debugging

Start with `bb.py log`, whatever has blown up. **The first error** is what usually matters, the rest
is just a fallout.

When the stack doesn't show the cause, or there is no error at all, add `logInfo()`, `logWarning()`
or `logError()` calls and read the log with `bb.py log_rows`. It hides engine and rosetta noise,
`--all` shows it; `--level error,warning`, `--tag SQ` and `--tail N` narrow the output.

A running game with the Live Console mod answers `live_console/live.py sq|js '<code>'`: read its
state (positions, items, skills) or try a fix without a restart, see `live_console/LIVE.md`. Before
a live patch subscribe to the game's events ("The watcher" there).

## Mod architecture

```
mod_name/
  scripts/!mods_preload/mod_<name>.nut   # Entry point, loaded by the game
  <name>/                                # Mod logic
    *.nut                                # Config, data, helpers, custom logic
    hooks/                               # Hook implementations
      *.nut
  tales/                                 # Scenario tests
  README.md
  tasks.py                               # (optional) its own commands and settings
  test.nut                               # (optional) unit tests
  mocks.nut                              # (optional) test mocks
```

Modern Hooks (`::Hooks.register`, Nexus mods/685) and Adam's modhooks (`mods_registerMod`, mods/42)
are two different mods: name and link the one a mod uses. New mods use Modern Hooks.

### Entry point

```squirrel
local def = ::ModName <- { ID = "mod_name", Version = "1.0.0", Name = "Human Name" }
local mod = def.mh <- ::Hooks.register(def.ID, def.Version, def.Name);
mod.require("other_mod >= 1.0");
mod.queue(function() {
    ::include("mod_name/hooks/some_class");
    // ...
});
```

### Script loading

The game autoloads (runs) **every `.nut` file under a mod's `scripts/`** at load. So old-style
(`mods_registerMod`) mods don't `::include` their support files there, they just run on their own.
Don't "fix" a missing include for a file already under `scripts/`: it's intentional. A rosetta file
there guards itself with `if (!("Rosetta" in getroottable())) return;`, so it does nothing when
Rosetta is absent.

Modern Hooks mods keep logic in a named dir outside `scripts/` and must load it explicitly, via
`::include("necro/rosetta_ru")` from the entry point.

### Hooks

`mod.hook()` wraps methods of game classes without replacing entire files:

```squirrel
mod.hook("scripts/path/to/class", function(q) {
    q.methodName = function(_orig) {
        return function() {
            // modify behavior, call _orig() as needed
        }
    }
});
```

- **`hookTree` and `mods_hookDescendants` are not interchangeable.** Modern Hooks `hookTree`
  effectively wraps only leaf classes (applied after inherit snapshots), so a wrapper runs
  once after the full `create`. Adam's `mods_hookDescendants` wraps intermediates too, firing
  nested during a leaf's `this.parent.create()` before the leaf sets its fields. A capture
  reading `m.Condition` post-`create()` is safe under `hookTree`, broken under
  `mods_hookDescendants` (sees the default `1.0`).
- **`hookTree` hooks run after all normal hooks**, whatever the mods' queue order: a tree hook wraps
  what other mods' `hook`/`mods_hookExactClass` put on a leaf class (Legends' `onSpawnAssets` of
  vanilla origins), while a base class hook is shadowed by them.

### Common idioms

- **Null checks for game objects** — use `::std.Util.isNull(x)`, not `x == null`. Game objects are
  often `WeakRef` wrappers that compare oddly against `null`.
- **stdlib over MSU** — when stdlib (`::std.*`) has the function, use it instead of the MSU one
  (e.g. `::std.Text.negative` / `positive`, not `::MSU.Text.colorRed` / `colorGreen`).
- **Class detection** — use `::std.Util.isKindOf(item, "weapon")` to test the class hierarchy
  (weapon, shield, armor, helmet, player, etc.). `isItemType()` is for the type bitmask (`Named`,
  `Legendary`, `Armor`, `Helmet`, `Quest`, `Usable`...) and is not interchangeable with `isKindOf`.
- **Avoid `try`/`catch`**: a rethrown error is logged from the `catch`, its own place and stack
  lost. State that must not outlive an error is bound to the frame (`::Time.getFrame()`), as vanilla
  does.

When a mod doesn't depend on stdlib yet but does depend on MSU use its helper functions. When none may just copy-paste smaller things.

### Compatibility

A fix or change must keep working with the older game, Legends and Reforged versions the mod
supports, and with other mods doing unexpected things (calling a hook twice, replacing a function
our hook wraps). Dropping support for anything is a deliberate decision, stated in the CHANGELOG,
never a side effect of a fix.

### Squirrel 3.0

The game runs Squirrel 3.0; the standalone `squirrel` is 3.2 and accepts more, modern-bb-engine is
3.2 made to act as 3.0, save for closures in generators and 64-bit integers. Mods and their tests
(`<mod>/tales/`) must stick to 3.0:

- `push`, `append`, `extend`, `insert`, `resize`, `reverse`, `sort`, `clear` return null — call them
  as statements, never use their value.
- Tables have no `keys()`, `values()`, `filter()`, `map()`; `reduce` takes no initial value,
  `tointeger` no base, `tolower`/`toupper` no range,
  `assert` no message; no `in` on a class.
- A statement after an if-block on the same line (`if (c) { ... } return;`) doesn't compile.
- A closure made inside a generator reads the generator's locals as null after a `yield`.
- `World.getRoster(id)` of a missing id raises instead of returning null.

`bbtales/lint.py <dir>` finds these with the game's own 3.0 compiler (bbtales runs it on tales). The
full list: `bbtales/docs/squirrel_3_0.md`; engine differences: its README, "Engine issues".

## Testing

Scenario tests are tales (`<mod>/tales/tale_*.nut`), run by `bbtales/bbtales.py`. Read its
conventions, `bbtales/AGENTS.md`, before writing or running one. How the game itself behaves: `--env
code` runs on its Squirrel 3.0.4, `--env game` is the original game under Proton
(`bbtales/README.md`).

Tales have no README: what's worth knowing about a tale goes in its header comment. A mod's
`tales/BUGS.md` is kept by agents alone: when stale, update it as part of the work, never report it
to the user as an issue.

Unit tests, `test.nut`, use a standalone Squirrel interpreter (no game engine). The pattern:

```squirrel
dofile(getenv("STDLIB_DIR") + "tests/mocks.nut", true);  // core game API mocks
dofile("mocks.nut", true);                               // mod-specific mocks
dofile("scripts/!mods_preload/mod_name.nut", true);      // load the mod

// ... assertions using throw on failure
```

They pass if there is no stderr output. `mocks.nut` provides fake `::Hooks`, `::Const`, `::Math`,
`::include()`, etc.

When reproducing or fixing a bug, add a failing assertion to the project's existing tests — don't
create throwaway scripts in `/tmp`. Watch it flip from fail to pass. The same applies to fixes in
`rosetta/`, `stdlib/`, etc.

## Brushes and sprites

Sprite names in `setBrush(...)`, `spawnIcon(...)` and `m.IconMini` are brush-atlas ids, not PNG
paths (unlike `m.Icon`). Packing, unpacking and finding sprites: the `brushes` skill. Drawing icons
in the game's style: the `bb-icons` skill. Both are in `.agents/skills/`.

## Third-party mod code

Work with the freshest version of a mod: look on its GitHub, then Nexus or Discord. One half a year
older than the mod's last release is probably not fresh: look further. `bbtales/mods/` holds
versions pinned for tests, not fresh ones.

## Patching a third-party mod

A release we fix lives in `3rdparty/<name>/` as its own git repo: the release unpacked as is,
committed as "Official version" and tagged with its version, then each fix as a commit.
`bb.py install` there makes `mod_<name>_TMP.zip`, its version 1.2.0+3 is 1.2.0 with 3 commits of
ours, and moves the original to `replaced_mods/` beside the game's data dir, as both would load. Do
that with the game closed: it reads gfx from the zips it mounted at start.

A mod whose source is on GitHub is a clone instead: upstream as `origin`, our fork as `fork`, our
fixes on `main` atop upstream's. Each fix also goes upstream as its own PR: a branch from
`origin/main` with that fix alone, without our `tasks.py` and tales.

## Style

Lines are at most 100 characters in all code and docs: wrap what you write or change.

Docs in a repo's root are named in capitals: `README.md`, those in `docs/` in small letters:
`docs/tasks.md`.

Docs your own change made stale are part of the change: fix them without asking. Docs carry no test,
run or launch counts: they go stale.
