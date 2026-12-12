# How to build quests and Ages

The design and its goals are in [shared-ages.md](shared-ages.md). This page is the how-to.

## How it fits together

| Part | File | What it does |
|---|---|---|
| Quest book | `config/ftbquests/quests/` | What players see. Quests pay points through their **tags** |
| Age rules | `AGES` at the top of `kubejs/server_scripts/shared_ages.js` | What each Age costs: points, paths, donations |
| Locks | `config/historystages/global/<stage>.json` | What stays closed until the Age opens |
| Progress | `world/kubejs_persistent_data.nbt` | One ledger for the whole server. Never edit it by hand |

A player finishes a quest, the script adds its points to the ledger, and every team's book shows
the new total. When all goals of the next Age are met, the script opens that Age's stage and
History Stages unlocks the content for everyone, without `/reload`.

## Work loop

1. Edit the files in this repo.
2. Stop the server (and close the game if you update the instance too).
3. Run `tools\update.cmd -Target server`, or `-Target both` after adding or updating mods.
4. Start `build\test-server\run.bat`, join `127.0.0.1` and test.
5. Commit.

### Editing quests in the game instead
Layout and texts are easier in the game. Run `/ftbquests editing_mode`, open the book and
right-click. This changes the **server's** files, not this repo. To keep the changes, stop the
server and copy them back **before** the next update:

```
robocopy build\test-server\config\ftbquests config\ftbquests /MIR
```

The game writes the files in a longer layout, so the first copy shows many changed lines in git.
An update overwrites a quest file on the server when that file has changed in the repo.

## Add a quest

Add this to the `quests: [ ]` list of a chapter in `config/ftbquests/quests/chapters/`:

```
{
	dependencies: ["06E100000000010E"]
	icon: { id: "create:mechanical_mixer" }
	id: "06E1000000000120"
	tags: ["ages_points" "path=tech" "points=20"]
	tasks: [
		{ id: "06E1000000000121", item: { count: 1, id: "create:mechanical_mixer" }, type: "item" }
	]
	x: 7.5d
	y: 0.0d
}
```

Add its texts to `config/ftbquests/quests/lang/en_us.snbt`:

```
quest.06E1000000000120.title: "Mixing it up"
quest.06E1000000000120.quest_desc: [
	"&lGoal:&r craft a Mechanical Mixer."
	""
	"&lHow to:&r place it two blocks above a Basin and power it from the side."
	""
	"&bReward: 20 Age Points for the server"
]
```

Rules:
- **Ids** are 16 hex digits and unique across the whole book, tasks included. Start them with `06E`.
  Search the folder for an id before you use it. `06E1000000000120` is the first free one.
- **All three tags are needed** for points: `ages_points`, `path=` (`tech`, `settlement` or
  `adventure`) and `points=`. Without them the quest works but pays nothing.
- **`dependencies`** decides when it opens. Use the quest before it, or an Age quest
  (Age 1 = `06E0000000000001`, Age 2 = `06E0000000000002`) for the first quest of an Age.
- A quest that needs a locked item must depend on the Age that unlocks it.
- A quest pays once per team, and never twice for the same player after switching teams.

### Useful task types

| Goal | Task |
|---|---|
| Have or craft an item (not taken away) | `item: { count: 1, id: "minecraft:bread" }, count: 16L, type: "item"` |
| Defeat mobs | `entity: "minecraft:zombie", value: 10L, type: "kill"` |
| Find a structure | `structure: "#shared_ages:villages", type: "structure"` |
| Enter a dimension | `dimension: "minecraft:the_nether", type: "dimension"` |

The in-game editor offers more, such as advancements, biomes and statistics.

Structure ids and tags are listed in [structures.md](structures.md). To group several structures,
copy `kubejs/data/shared_ages/tags/worldgen/structure/villages.json`, rename it and use it as
`#shared_ages:<file name>`.

## Add an Age

Example: Age 3, which unlocks the Precision Mechanism for 64 Brass Ingots.

**1. Locks:** create `config/historystages/global/age_3.json`.

```json
{
  "display_name": "Age 3",
  "icon": "create:brass_ingot",
  "mode": "external",
  "notify": false,
  "items": [
    { "id": "create:precision_mechanism", "unlock_actions": ["pickup", "loot"] }
  ]
}
```

**2. Rules:** add an entry to `AGES` in `shared_ages.js`. Mind the comma after the Age before it.

```js
  3: {
    stage: 'age_3',             // file name from step 1
    name: 'Age 3',
    quest: '06E0000000000003',  // quest id from step 3
    points: 220,
    paths: 2,
    minPathPoints: 60,
    contributors: 1,
    donations: {
      brass: { item: 'create:brass_ingot', goal: 64 }
    }
  }
```

**3. Quest:** add it to `chapters/ages.snbt`. It needs one task per goal: points, paths,
contributors and every donation.

```
{
	dependencies: ["06E0000000000002"]
	icon: { id: "create:brass_ingot" }
	id: "06E0000000000003"
	shape: "hexagon"
	size: 2d
	tasks: [
		{ id: "06E1000000000201", icon: { id: "minecraft:experience_bottle" }, tags: ["ages_task" "age=3" "kind=points"], type: "custom" }
		{ id: "06E1000000000202", icon: { id: "minecraft:compass" }, tags: ["ages_task" "age=3" "kind=paths"], type: "custom" }
		{ id: "06E1000000000203", icon: { id: "create:brass_ingot" }, tags: ["ages_task" "age=3" "kind=donate:brass"], type: "custom" }
		{ id: "06E1000000000204", icon: { id: "minecraft:player_head" }, tags: ["ages_task" "age=3" "kind=contributors"], type: "custom" }
	]
	x: 0.0d
	y: 6.0d
}
```

**4. Texts:** add titles for the quest and its tasks to `en_us.snbt`. Copy the Age 2 lines. Start
donation titles with `&e[Click to hand in]&r`, because players miss the click otherwise.

**5. Content:** add quests to the path chapters that depend on `06E0000000000003`.

### Getting the numbers right
- **Points never reset.** `points` and `minPathPoints` count everything since Age 1, so each Age
  needs higher numbers than the one before. Donations and contributors start at zero each Age.
- **Check that the goal is reachable.** Add up all quests that are open before the Age, and ask for
  about 60-80% of them, so nobody has to do every quest.
- **Never ask for something this Age or a later one locks.**
- `contributors` is the number of different players who donated. Keep it at or below the number of
  players who are really active.
- Ages must be numbered without gaps.

### What a lock can do
Besides `items`, a stage file can hold `tags`, `mods`, `mod_exceptions`, `recipes`, `dimensions`,
`structures` and `entities`. For an example of each, see `_exampleStage.json` in the server's
`config/historystages/global/`, which the mod creates itself.

`unlock_actions` lists what stays **allowed** while the item is locked. `["pickup", "loot"]` means
players can find and keep it, but not craft, place, use or wear it. All actions: `equip`, `attack`,
`place`, `break`, `pickup`, `trade`, `use`, `loot`, `recipe`, `gui`, `icon`.

- Do not lock an item that early recipes need, and do not lock a whole mod the early game uses.
- Always free: basic Create, belts, trains and balloons.
- Personal flight belongs in `age_end`. No Age opens that stage yet. To tie it to an Age, set
  `stage: 'age_end'` in that Age's rules.
- **Not tested:** whether MineColonies workers or Create deployers respect the locks.

## Testing

These commands need operator rights, except `/ages handin`.

| Command | Use |
|---|---|
| `/ages status` | Current Age and what the next one still needs |
| `/ages points tech 50` | Add points |
| `/ages donate brass 64` | Add a donation, by its key from `AGES` |
| `/ages handin` | Hand in everything you carry that is needed |
| `/ages reset` | Back to Age 1, with all Ages locked again |
| `/ages structures` | Write all structures and tags to `local/structures.json` |
| `/history global unlock age_end` | Open a stage that has no Age |
| `/ftbquests change_progress @s reset-all` | Clear your quest progress |

For a clean run, use both `/ages reset` and `/ftbquests change_progress @s reset-all`.

**Something does not work?** Look at `logs/kubejs/server.log` in the server folder first.
- A quest pays nothing: one of the three tags is missing or misspelled.
- An Age does not open: `/ages status` shows the missing goal.
- A goal shows no progress: the task's `age=` or `kind=` tag does not match `AGES`.
- An item is not locked: check its id, then the newest file in `config/historystages/logs/`.
