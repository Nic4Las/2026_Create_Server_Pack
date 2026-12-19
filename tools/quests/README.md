# Quest spec reference

The quest book, the locks and the Age rules are generated from the spec in this folder.
This file is the contract for everyone who writes quests. The workflow is in
[docs/building-ages.md](../../docs/building-ages.md).

```
python -I tools/quests/build.py              check the spec, then write all files and refresh the packwiz index
python -I tools/quests/build.py --check      check the spec only, write nothing
python -I tools/quests/build.py --selftest   test the checker itself
```

Two more tools read `out/plan.json` after a build:

```
python -I tools/quests/preview.py            draw every chapter as the game does (out/preview.html)
python -I tools/quests/deadlock.py           find quests, hand-ins and unlocks that cannot be made in their Age
python -I tools/quests/deadlock.py --explain create:brass_ingot --age 1
```

`deadlock.py` reads the recipes from the jars in `build/test-server/mods`. Its hand-written
tables are `deadlock_stations.json` (machine per recipe type), `deadlock_sources.json` (raw
materials and where they come from) and `deadlock_allow.json` (findings checked by hand, each with
a reason). How it works and its limits: `docs/research/pass2/deadlocks.md`.

The build stops with a list of `ERROR:` lines when the spec has a mistake, and writes nothing.
`warning:` lines do not stop it, but read them.

## Files

| File | You edit it? | Content |
|---|---|---|
| `spec/ages.json` | yes | Paths, Ages, their goals, donations, unlocks and locks, extra stages, flight |
| `spec/quests/<path>.json` | yes | The quests of one path |
| `spec/structure_tags.json` | yes | Groups of structures for structure tasks |
| `ids.json` | only add, never change | Quest book id of every key. The build adds new keys itself |
| `colony.json` | only when the colony mods update | MineColonies building names and research ids, with English names, for colony tasks |
| `out/plan.json` | no | Everything in one file, for review and for the web view |
| `out/preview.html` | no | Picture of every chapter, made by `preview.py`. Not in git |

The build writes these files. **Never edit them by hand or in the in-game editor:** the next build
overwrites them.

| Generated file | From |
|---|---|
| `config/ftbquests/quests/chapters/ages.snbt` | the Ages |
| `config/ftbquests/quests/chapters/<path>.snbt` | `spec/quests/<path>.json` |
| `config/ftbquests/quests/lang/en_us.snbt` | all texts |
| `config/historystages/global/<stage>.json` | the `locks` of each Age and of each extra stage |
| `kubejs/data/shared_ages/tags/worldgen/structure/<name>.json` | `spec/structure_tags.json` |
| `kubejs/config/shared_ages.json` | the Age rules, read by `kubejs/server_scripts/shared_ages.js` |

The build deletes files in the first two `config/` folders and in the structure tag folder that no
longer come from the spec (files starting with `_` are kept). `config/ftbquests/quests/data.snbt`
and `chapter_groups.snbt` are not generated.

## General rules

- JSON only: double quotes, no comments, no trailing commas.
- Unknown fields are errors. This catches typos such as `"cout"`.
- **Ids** of items, entities and so on are `namespace:path` in lower case, for example
  `create:water_wheel`. The build checks them against `docs/registry/` when that folder exists.
  Look ids up there: `items.tsv` (id and English name), `entities.txt`, `dimensions.txt`,
  `structures.tsv` (id and its tags), `advancements.tsv`, `biomes.txt`, `blocks.txt`,
  `item_tags.tsv`, `mods.txt`.
- **Texts** are one line each: no line breaks or tabs. Colour codes work: `&l` bold, `&r` reset,
  `&e` yellow, `&b` aqua, `&6` gold, `&7` grey, `&a` green. A text must not start with `{` or `[`.
- Write short, plain sentences.

## ages.json

```json
{
  "book": { "title": "Shared Ages", "chapter": "The Ages", "icon": "minecraft:clock",
            "team": { "name": "The Server", "color": "#FFAA00" } },
  "paths": [ ... ],
  "flight": { "stage": "age_end", "effects": ["ars_nouveau:flight"] },
  "stages": [ ... ],
  "ages": [ ... ]
}
```

| Field | Required | Meaning |
|---|---|---|
| `book.title` | yes | Name of the quest book |
| `book.chapter` | yes | Title of the Ages chapter |
| `book.icon` | yes | Item id, icon of the Ages chapter |
| `book.team` | no | `name` and `color` (`"#RRGGBB"`) of the FTB team every player joins. Default: "The Server", `#FFAA00` |
| `paths` | yes | The paths, in chapter order. 3 or 4 is the design; any number works |
| `flight` | no | Personal flight stays off until `flight.stage` opens. `effects`: effect ids the script removes |
| `stages` | no | Extra History Stages that are not an Age's own stage, for example `age_end` |
| `ages` | yes | The Ages, in order: 1, 2, 3 ... without gaps |

### A path

```json
{ "id": "tech", "title": "Tech", "icon": "create:cogwheel" }
```

| Field | Meaning |
|---|---|
| `id` | a-z, 0-9 and `_`. Used in quest keys, file names and the `path=` tag. Never rename it |
| `title` | Chapter title and the label in the "Unlocks" list |
| `icon` | Item id |

### Age 1

Age 1 is open from the start and has no goals.

| Field | Required | Meaning |
|---|---|---|
| `n` | yes | `1` |
| `name` | yes | `"Age 1"` |
| `icon` | yes | Item id |
| `text` | yes | The quest text, a list of lines. `""` is an empty line |
| `subtitle` | no | Default: "The journey starts here" |
| `summary` | no | One sentence, only for `plan.json` |
| `unlocks` | no | Like later Ages, only for `plan.json` |

### Later Ages

| Field | Required | Meaning |
|---|---|---|
| `n` | yes | Its number: the position in the list |
| `name` | yes | For example `"Age 3"`. Shown in the book, the title and chat |
| `icon` | yes | Item id of the hexagon in the Ages chapter |
| `stage` | yes | History Stages name of this Age, for example `"age_3"`. Gets the `locks` below |
| `points` | yes | Age Points the server needs in total, all paths, counted since the start. Must be higher than the Age before |
| `paths` | yes | How many paths must count. At most the number of paths |
| `minPathPoints` | yes | Points a path needs, counted since the start, before it counts |
| `donations` | yes | `{ "key": { "item": id, "goal": n, "name": text? } }`. May be `{}` |
| `summary` | yes | One sentence: what this Age is about. First line of the Age quest |
| `unlocks` | yes | `{ "<path id>": ["Short thing", ...] }`. Shown in the Age quest, one line per path. Give every path something |
| `locks` | yes | What stays locked until this Age opens. See [Locks](#locks). May be `{}` |
| `alsoOpens` | no | Names of extra stages from `stages` that open together with this Age, for example `["age_end"]` |
| `text` | no | More lines for the Age quest, after the "How to" steps |
| `subtitle` | no | Default: "Pin this quest to follow it on your screen" |
| `contributors` | no | Ignored, with a warning. The donor rule is gone: everyone is in one team |

Donation keys use a-z, 0-9 and `_` (admins type them in `/ages donate <key> <n>`). Donation
`name` is the item name in the task title "Hand in <name>"; without it the build takes the name
from `docs/registry/items.tsv`. Use it for plurals: `"name": "Bones"`.

Each donation becomes a normal FTB Quests item task on the Age quest that **takes** the items
(`consume_items: true`). A player carries the items and clicks the task, or opens it and presses
Submit. All players are in one FTB team, so everyone fills the same bar. Points never reset;
each Age has its own donations.

**When an Age opens:** when the server's points and paths reach the goals and every donation of
the Age is handed in. The script opens it at once.

**Points are paid once for the whole server**, by the first team that finishes the quest. With
one server team that is always the case; the rule guards players who are outside the team.

### Extra stages

A stage that no Age owns, for example the End and personal flight:

```json
{ "stage": "age_end", "name": "The End Age", "icon": "minecraft:elytra", "locks": { ... } }
```

It opens with the first Age that lists it in `alsoOpens`. If no Age lists it, it stays locked
until an admin runs `/history global unlock <stage>`, and no quest may need what it locks.

### Locks

`locks` is written into `config/historystages/global/<stage>.json` as it is. All fields are optional.

| Field | Example | Locks |
|---|---|---|
| `items` | `["create:precision_mechanism"]` or `[{ "id": "create:precision_mechanism", "unlock_actions": ["pickup", "loot"] }]` | Single items |
| `tags` | `["c:ingots/brass"]` (no `#`) | Every item in an item tag |
| `mods` | `["create_sa"]` | Every item of a mod |
| `mod_exceptions` | `["create_sa:copper_jetpack_chestplate"]` | Items of a locked mod that stay free |
| `recipes` | `["minecraft:diamond_sword"]` | Recipes |
| `dimensions` | `["minecraft:the_nether"]` | Travel to a dimension |
| `structures` | `["minecraft:stronghold", "#minecraft:village"]` | Entering structures |
| `entities` | `{ "attacklock": [...], "interactionlock": [...], "spawnlock": [...] }` | Mobs |

`unlock_actions` lists what stays **allowed** while the item is locked. `["pickup", "loot"]` means
players can find and keep it, but not craft, place, use or wear it. All actions: `equip`,
`attack`, `place`, `break`, `pickup`, `trade`, `use`, `loot`, `recipe`, `gui`, `icon`.

### Example Age

```json
{
  "n": 3,
  "name": "Age 3",
  "icon": "create:brass_ingot",
  "stage": "age_3",
  "points": 260,
  "paths": 2,
  "minPathPoints": 60,
  "donations": {
    "brass": { "item": "create:brass_ingot", "goal": 64 },
    "leather": { "item": "minecraft:leather", "goal": 32 }
  },
  "summary": "Brass and precise machines for everyone.",
  "unlocks": {
    "tech": ["Precision Mechanism", "Deployer"],
    "settlement": ["Gold Backpack"],
    "adventure": ["Strongholds"]
  },
  "locks": {
    "items": [
      { "id": "create:precision_mechanism", "unlock_actions": ["pickup", "loot"] },
      { "id": "create:deployer", "unlock_actions": ["pickup", "loot"] },
      { "id": "sophisticatedbackpacks:gold_backpack", "unlock_actions": ["pickup", "loot"] }
    ],
    "structures": ["minecraft:stronghold"]
  }
}
```

The build makes from it: the Age 3 hexagon in the Ages chapter with one bar each for points and
paths and one hand-in task per donation; the rules in `kubejs/config/shared_ages.json`; and
`config/historystages/global/age_3.json`.

## quests/&lt;path&gt;.json

```json
{ "path": "tech", "quests": [ { ... }, { ... } ] }
```

The file name must be the path id. The order of the quests decides the order in the book and
which quests share a row; it does not change ids.

### Quest fields

| Field | Required | Meaning |
|---|---|---|
| `key` | yes | `<path>.<name>`, a-z, 0-9 and `_`, unique in the whole spec. Example: `tech.water_wheel`. **Never rename a key:** its id, and so every player's progress, hangs on it |
| `age` | yes | The Age in which the quest opens (1 or more) |
| `title` | yes | Short title |
| `goal` | yes | What to do, as the end of the sentence "Goal: ...". Starts in lower case, ends with a full stop. Example: `"craft a Water Wheel."` |
| `howto` | yes | Concrete steps, as the end of "How to: ...". Example: `"place it next to flowing water."` |
| `note` | no | One more paragraph after "How to" |
| `subtitle` | no | Grey line under the title |
| `points` | yes | Age Points for the path when the quest is finished, once for the whole server. `0` = no points (and no reward line) |
| `icon` | yes | Item id |
| `deps` | yes | Quest keys that must be finished first. May name quests of other paths. `[]` = only the Age |
| `tasks` | yes | At least one task, see below. All tasks must be done |
| `start` | no | `true` for the one "Start here" quest of the path. Adds "Start here:" to the title |
| `size` | no | `"normal"` (default) or `"big"` (larger gear shape, for milestones and start quests) |
| `optional` | no | `true`: the quest is marked optional in the book |
| `rewards` | no | Item rewards: `[{ "type": "item", "item": id, "count": n, "for": "everyone" }]`. `"for": "everyone"` = every player claims it once, also later joiners. Without `for` it is one claim for the whole server. An Age in `ages.json` can have `rewards` too |
| `x`, `y` | no | Fixed position in the chapter. Give both or neither. See [Layout](#layout) |

**When a quest opens.** A quest opens when its Age has opened and all `deps` are done.
The build adds the Age quest as a dependency when `deps` is empty, or when all `deps` are in
earlier Ages. So you never need to write the Age into `deps`.

**Rules the build checks**
- `deps` exist, have no cycles, and are in the same or an earlier Age.
- Nothing a quest asks for or gives is locked until a later Age: task items, reward items,
  dimensions, structures and kill targets, by item id, item tag (when `item_tags.tsv` exists) and
  locked mod (minus `mod_exceptions`).
- Each path has exactly one `start` quest, in Age 1 (warning).

### The quest text

The build writes the text in the house style. From the fields above:

```
&lGoal:&r <goal>

&lHow to:&r <howto>

<note>

&bReward: <points> Age Points for the server
&7Opens in Age <age>.
```

The note, reward and "Opens in" lines appear only when they apply.

### Tasks

Every task can also have `title` (text shown instead of the default), `icon` (item id) and `key`
(see [Ids](#ids)).

| Type | Fields | Done when | Example |
|---|---|---|---|
| `item` | `item`, `count` (default 1) | The player has the items. They are not taken | `{ "type": "item", "item": "minecraft:bread", "count": 16 }` |
| `kill` | `entity` (id or `#tag`), `count` | The team defeated that many | `{ "type": "kill", "entity": "minecraft:zombie", "count": 10 }` |
| `structure` | `structure` (id or `#tag`) | The player stands inside one | `{ "type": "structure", "structure": "#shared_ages:villages" }` |
| `dimension` | `dimension` | The player enters it | `{ "type": "dimension", "dimension": "minecraft:the_nether" }` |
| `advancement` | `advancement`, `criterion` (optional) | The player has the advancement | `{ "type": "advancement", "advancement": "minecraft:story/mine_diamond" }` |
| `biome` | `biome` (id or `#tag`) | The player stands in it | `{ "type": "biome", "biome": "#minecraft:is_ocean" }` |
| `stat` | `stat`, `value` | The vanilla statistic reaches the value | `{ "type": "stat", "stat": "minecraft:walk_one_cm", "value": 100000 }` |
| `checkmark` | none | The player clicks it | `{ "type": "checkmark", "title": "Read this" }` |
| `observation` | `observe`, `target`, `ticks` (default 0) | The player looks at the target for `ticks` (20 = 1 s) | `{ "type": "observation", "observe": "block", "target": "create:water_wheel", "ticks": 40 }` |
| `colony` | `metric`, then see below | A MineColonies colony the player belongs to reaches the goal | `{ "type": "colony", "metric": "citizens", "value": 25 }` |
| `script` | `check`, `value` (optional), `title`, `icon` | `shared_ages.js` measures it, see below | `{ "type": "script", "check": "glide", "value": 30, "title": "Glide 30 blocks", "icon": "paraglider:paraglider" }` |

`observe` is one of `block`, `block_tag`, `block_state`, `block_entity`, `block_entity_type`,
`entity_type`, `entity_type_tag`.

Notes:
- **Item tags are not possible** in item tasks ("any log"): FTB Quests needs FTB Filter System
  for that, and it is not in the pack. Use one item, or several quests.
- Kill tasks count kills by the whole team. Entity tags and biome tags are not checked against
  the registry. Structure tags are checked against `structures.tsv` and `structure_tags.json`.
- `stat` ids are not checked. Use the `minecraft:custom` statistics, such as
  `minecraft:walk_one_cm`, `minecraft:jump`, `minecraft:play_time` (in ticks).
- Give `kill`, `structure`, `dimension`, `biome` and `stat` tasks a `title` and an `icon`:
  the defaults are plain.

#### Colony tasks (MineColonies)

| Metric | Fields | Done when | Default title |
|---|---|---|---|
| `citizens` | `value` (1 or more) | The colony has at least `value` citizens | "Colony: 25 citizens" |
| `building` | `building`, `value` (level 1-5) | The colony has this building at level `value` or higher | "Town Hall level 3" |
| `research` | `research` | The colony has finished this research | "Research: Keen" |

```json
{ "type": "colony", "metric": "building", "building": "townhall", "value": 3, "icon": "minecolonies:blockhuttownhall" }
{ "type": "colony", "metric": "research", "research": "minecolonies:civilian/keen", "icon": "minecraft:book" }
```

- `building` is the building name without namespace, as in `colony.json`: `townhall`, `builder`,
  `residence`, `baker`, `kitchen`, `university` ... Create&colonies (`windmill`, `brassfactory` ...)
  and Colony Logistics (`freight_depot`, `foremens_hut`) buildings work too. The build checks the
  name and writes the full id into the task.
- `research` is the full id `<namespace>:<branch>/<name>`, for example
  `minecolonies:technology/woodwork` or `cclogistics:logistics/stock_tablets`. The build checks it
  against `colony.json`.
- "The colony" is any colony the player belongs to, as owner or with any rank except hostile, in
  any dimension. The best colony counts. The script checks every 5 seconds for each online player;
  progress never goes down.
- Give every colony task an `icon` (warning otherwise), for example the hut item.
- In the book it is an FTB Quests `custom` task with the tags `ages_colony`, `metric=<metric>`,
  `value=<n>` and `building=<namespace:id>` or `research=<id>`. FTB Quests loads tags as plain
  strings; only its in-game editor limits new tags to a-z, 0-9 and `_`.
- `colony.json` comes from the mod jars (see its `_comment`). Update it when MineColonies,
  Create&colonies or Colony Logistics update.

#### Script tasks

`check` is one of these. The code is `AGES_CHECKS` in `kubejs/server_scripts/shared_ages.js`.

| Check | `value` | Done when |
|---|---|---|
| `gather` | 1 | Every active player in the Overworld is within 12 blocks of one lit campfire for 5 seconds |
| `glide` | blocks (30) | Someone glides that far in one go |
| `updraft` | blocks (5) | Someone rises that far on hot air with a glider |
| `places` | number (3) | The server has stood on that many places, 150 blocks from spawn and 100 apart |
| `voyage` | blocks (200) | An airship moves that far with someone on board |

### Example quest

```json
{
  "key": "tech.mechanical_mixer",
  "age": 2,
  "title": "Mixing it up",
  "goal": "craft a Mechanical Mixer.",
  "howto": "place it two blocks above a Basin and power it from the side.",
  "note": "&7Brass needs a mixer, so this comes first.",
  "points": 20,
  "icon": "create:mechanical_mixer",
  "deps": ["tech.mechanical_press"],
  "tasks": [
    { "type": "item", "item": "create:mechanical_mixer" },
    { "type": "item", "item": "create:basin", "key": "basin" }
  ]
}
```

`tech.mechanical_press` is in Age 1, this quest is in Age 2, so the build makes it depend on the
press and on the Age 2 quest.

## structure_tags.json

Groups of structures, for one structure task that accepts any of them.

```json
{ "villages": ["#minecraft:village", "nova_structures:village_birch"] }
```

Each name becomes the tag `#shared_ages:<name>`. Entries are structure ids or `#tags`. Ids are
optional in the tag: a missing one is skipped by the game, so a removed mod breaks nothing. Find
ids and tags in `docs/registry/structures.tsv`.

## Layout

The build places quests itself:
- Each path chapter reads from left to right: one block of columns per Age, with a link to the
  Age quest above the block. A chapter has 6 rows.
- In a block, a quest stands right of the quests it depends on. The build then moves quests
  between rows until the lines are short, do not cross and do not run behind another quest.
- Lines that are drawn: a dependency between two quests of the same chapter, at most one Age apart.
  Hidden: the line to the Age quest (the block shows the Age), a line that another dependency
  already implies (A -> B -> C hides A -> C), and a line that would span two or more Ages. A hidden
  line still shows while the mouse is on the quest, and the quest still lists what it needs.
- Big quests are gears, 1.5 times the size.

Look at the result without the game:

```
python -I tools/quests/preview.py            writes tools/quests/out/preview.html
```

It draws every chapter as the game does and prints, per chapter, how many lines run behind a
quest and how many cross. Both numbers should stay near 0. If a chapter gets worse after you add
quests, check their `deps` first: a quest that depends on something three columns away pulls a
long line through the block.

To place a quest yourself, give it `x` and `y` (grid units: a column is 2.0 wide, a row 2.0 high,
the first row is y = 0, the first Age block starts at x = 0). Fixed quests win: automatic quests
move out of their way. Two fixed quests that overlap are an error.

To try a layout in the game: move the quest in the editor, read its X and Y in the editor, write
them into the spec as `x` and `y`, and build again. Do not keep the game's files.

## Ids

FTB Quests knows quests and tasks only by 16-digit hex ids. `ids.json` maps every key to its id:

| Key | Thing |
|---|---|
| `tech.water_wheel` | a quest |
| `tech.water_wheel#1` | its first task (by position), or `tech.water_wheel#basin` for a task with `"key": "basin"` |
| `tech.water_wheel#r1` | its first reward |
| `age.3` | the Age 3 quest; `age.3#points`, `age.3#paths` its bars, `age.3#donate:<key>` its hand-in tasks |
| `chapter.tech` | a chapter; `link.tech.3` the Age 3 link in it |

- The build gives a new key the next free id. Ids start with `06E`.
- An id never changes and is never reused. Keys of deleted quests stay in the file.
- Task ids follow the task's position. **Add new tasks at the end.** To insert or reorder tasks in
  a quest players may have started, give the tasks a `key` first, then add the key to `ids.json`
  with the old id (for example `"tech.water_wheel#basin": "<old id of #2>"`).
- Renaming a quest key makes a new quest. Players lose their progress on it.

## plan.json

`out/plan.json` holds everything the build knows: the paths, every Age with its rules,
description, and statistics, the stages with their locks, and every quest with its ids, resolved
dependencies and position.

Statistics per Age (`ages[].stats`):

| Field | Meaning |
|---|---|
| `questsBefore`, `pointsBefore` | Per path: quests and points of all earlier Ages |
| `pointsBeforeTotal` | All paths together |
| `questsIn`, `pointsIn` | Per path: quests and points that open in this Age |
| `pointsDemanded` | The Age's `points` |
| `share` | `pointsDemanded / pointsBeforeTotal`. The build warns outside 15%-85% |
| `pathsReachingMin` | Paths that can reach `minPathPoints` before this Age |
