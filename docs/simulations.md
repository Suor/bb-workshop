# Simulations

Balance new content and measure the AI: the same battle is fought many times with one thing
differing, and who wins more is counted. A guess about what is strong or what the AI does is settled
this way, not by reasoning.

Run by bbtales (`--env engine`) with the mods players would have: the overhaul, the mod measured,
the AI mod that drives our men. Each mod has a log of its series: read it before a new one, add a
row and the mistakes after.

## The men

- **They are made by the game and its mods, never by hand**: recruited with their background,
  traits, talent stars and perk tree, then levelled up by the rules in force, few stats a level and
  a perk only from those offered. A man rebuilt later for a battle keeps all of it.
- Levels go where a player would put them: melee skill, defense and hitpoints, then fatigue, some
  resolve, initiative for Dodge builds. Not everything into one stat.
- Perks fit the weapon in hand. No mastery of another weapon, nor a perk the mod gives everybody
  for free, as Reforged does with Recover.
- 12 men with gear for their level: shields and one-handers in front, two-tile weapons behind.
- Everyone whose hands hold no melee weapon has a spare one in the bag: archers, throwers, bards.
  A thrower has a second bundle too, an archer a second quiver.
- A setup is a build someone would play, the best known one: a thrower in Reforged is mostly a
  hybrid. A man without a shield needs high melee defense to stand in front.
- What is measured is really there: the perk is taken, the item is in hand, the skill is used.
- **Look at the men before a series**, in the character screen with their perks and stats. Anything
  a player would call odd is a bug of the stand: no stars, perks in a wrong row, two masteries.

## The battles

- Enemies are the game's own parties, made by its own API, of many kinds.
- Fight at levels where the thing matters. What helps the tired and injured needs hard and long
  battles, where men are tired by turns 3-5, as in a real game.
- The baseline wins about half: at 10% or 90% nothing shows. Take enemies' strength between two
  measured ones, each party by itself: +15-25% of resources may turn 90% into 10%.
- The strength of a party is rolled too, Reforged takes 80-100% of the resources given. Roll it for
  each fight by itself, or all the fights of a seed are easy or hard at once.
- Vanilla and an overhaul are measured and reported apart.

## The comparison

- The same man with and without the thing, all else equal; a perk taken costs him another one.
- Baselines beside it: nobody, and what a player would take instead, a shield or a pike.
- The same seeds for every setup, compared pair by pair: the noise is much lower.
- A new rule of the AI is measured with and without it.

## The AI

- It plays the setup, so a setup it can't play measures the AI: say so.
- In a few battles look at what the man does: is he idle, does he run into the mess, does he throw,
  draw the spare weapon, waste turns. Count uses of each skill. Watch one with `--watch`.
- An advantage nobody acts on is worth nothing: check that men use what they are given.
- A value tuned on some seeds is checked on new ones.

## Measuring

- **Initiative** is worth acting before a foe in reach, more with Overwhelm on either side, and
  defense from Dodge.
- **Fatigue** is seen in the second blow missed and in lost Initiative and Dodge, not in the last
  blow missed. Look by role: the average of a company hides the tired.
- A skill's `use` returns false on a miss: count uses apart from hits.

## The results

- Every difference comes with its 95% interval; one within it is "no difference seen". About 280
  battles a setup give ±6% of wins, paired 430 give ±4%.
- When wins jump from seed to seed, count the interval by seeds too: their battles may depend on
  each other.
- With many comparisons one or two pass the interval by chance: check a surprise on new seeds.
- Name setups by what they do and check the names against the code before reporting.
- Battles hung, timed out or with script errors are counted and explained.
- A bug of the stand found later: say which results it spoils, in the log too.
- Write down the versions and commits measured. After an AI change old numbers aren't comparable.

## The run

Before a long one run a few battles by hand, look at the men and at the counts, check that the
baseline wins about half. Results are saved by blocks, so a run can be stopped and continued.

Several agents on a machine share its threads by a queue, first come first served:

```bash
# Takes what is free, 4 to 12
python3 bb.py queue 4-12 python3 bbtales/bbtales.py -j SLOTS my_tales/
# A try, 2 minutes at most
python3 bb.py queue short python3 bbtales/bbtales.py my_tales/tale_x.nut
```

- `SLOTS` becomes the number taken. They are held till the command ends, however it does.
- Ask for a range from 2, `2-6`: one waiting for exactly 6 holds all behind him back while 5 idle.
  An exact number is only for measuring speed.
- A command of many steps takes its threads once, not anew for each step.
- Battles started past the queue are counted too, but it can't make them wait: start all by it.
