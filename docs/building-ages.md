# How to build quests and Ages

The design and its goals are in [shared-ages.md](shared-ages.md). This page is the how-to.
Every field of the spec is described in [tools/quests/README.md](../tools/quests/README.md).

## How it fits together

| Part | File | What it does |
|---|---|---|
| **Spec** | `tools/quests/spec/` | The source of truth: paths, Ages, quests, locks. You edit only this |
| Generator | `tools/quests/build.py` | Checks the spec and writes all files below |
| Quest book | `config/ftbquests/quests/` | What players see. Quests pay points through their **tags** |
| Age rules | `kubejs/config/shared_ages.json` | What each Age costs. Read by `kubejs/server_scripts/shared_ages.js` |
| Locks | `config/historystages/global/<stage>.json` | What stays closed until the Age opens |
| Progress | `world/kubejs_persistent_data.nbt` | One ledger for the whole server. Never edit it by hand |

Every player is put into one FTB team, the server team, when they log in. So everyone shares one
quest book and its progress. A player finishes a quest, the script adds its points to the ledger
(once per quest for the whole server), and the book shows the new total. Players hand in the items
of an Age with the normal FTB Quests item tasks on the Age quest. When the points, paths and items
of the next Age are complete, the script opens that Age's stages and History Stages unlocks the
content for everyone, without `/reload`.

**The generated files are not edited by hand, and not in the in-game editor.** The next build
overwrites them. This also applies to `kubejs/config/shared_ages.json` and the stage files.

## Work loop

1. Edit the spec in `tools/quests/spec/`.
2. Run `python -I tools/quests/build.py`. It checks the spec, prints a table of the Ages, writes
   the files and refreshes the packwiz index. Fix every `ERROR:` line and run it again.
3. Stop the server (and close the game if you update the instance too).
4. Run `tools\update.cmd -Target server`, or `-Target both` after adding or updating mods.
5. Start `build\test-server\run.bat`, join `127.0.0.1` and test.
6. Commit the spec, `tools/quests/ids.json`, the generated files and `index.toml` together.

`python -I tools/quests/build.py --check` checks the spec and tells you whether the generated
files are up to date, without writing anything.

### The packwiz index
`index.toml` lists every pack file with its hash. The build runs `packwiz refresh` after writing,
so new and changed files are in the index. It looks for `packwiz` on the PATH and in
`E:\Programms\Portable\packwiz\`. If it cannot find it, it says so: then run `packwiz refresh`
in the repo root yourself. `tools\update.cmd` without `-Ref` also refreshes the index. With
`-Ref` it uses the committed `index.toml`, so commit it.

### Trying a layout in the game
The build places the quests itself. To move one by hand:
1. Run `/ftbquests editing_mode`, open the book and drag the quest.
2. Right-click it and read its X and Y.
3. Write them into the quest in the spec as `"x"` and `"y"`.
4. Run the build again and update the server.

Do not copy the game's quest files back into the repo. The next build would overwrite them, and
the in-game editor does not know the spec.

## Add a quest

Add it to `tools/quests/spec/quests/<path>.json`:

```json
{
  "key": "tech.mechanical_mixer",
  "age": 2,
  "title": "Mixing it up",
  "goal": "craft a Mechanical Mixer.",
  "howto": "place it two blocks above a Basin and power it from the side.",
  "points": 20,
  "icon": "create:mechanical_mixer",
  "deps": ["tech.mechanical_press"],
  "tasks": [
    { "type": "item", "item": "create:mechanical_mixer" }
  ]
}
```

The build gives it an id, writes the texts in the house style, adds the point tags and makes it
depend on the Age 2 quest.

Rules:
- **Never rename a `key`.** The key decides the id, and players' progress hangs on the id.
- **Add tasks at the end** of a quest's task list. Task ids follow their position.
- A quest that needs a locked item must be in the Age that unlocks it. The build checks this.
- A quest pays its points once for the whole server, for the first team that finishes it.
  Everyone is in the server team, so in practice the quest pays when the first player finishes it.

Ids of items, mobs, structures and so on are in `docs/registry/`. The build checks them there.
To group several structures for one task, add a list to `tools/quests/spec/structure_tags.json`
and use it as `#shared_ages:<name>`.

## Add an Age

Add an entry to `ages` in `tools/quests/spec/ages.json`. Example: Age 3, which unlocks the
Precision Mechanism for 64 Brass Ingots.

```json
{
  "n": 3,
  "name": "Age 3",
  "icon": "create:brass_ingot",
  "stage": "age_3",
  "points": 260,
  "paths": 2,
  "minPathPoints": 60,
  "donations": { "brass": { "item": "create:brass_ingot", "goal": 64 } },
  "summary": "Brass and precise machines for everyone.",
  "unlocks": { "tech": ["Precision Mechanism"], "settlement": ["..."], "adventure": ["..."] },
  "locks": {
    "items": [{ "id": "create:precision_mechanism", "unlock_actions": ["pickup", "loot"] }]
  }
}
```

The build makes the Age quest with its bars and one hand-in task per donation, the rules for the
script and
`config/historystages/global/age_3.json`. Then add quests with `"age": 3`.

### Getting the numbers right
The build prints a table after each run. It shows, for every Age, the points goal, the points
that quests of earlier Ages give, the share of them the goal asks for, and the same per path.
- **Points never reset.** `points` and `minPathPoints` count everything since Age 1, so each Age
  needs higher numbers than the one before. Each Age has its own donations.
- **Ask for about 60-80% of the available points**, so nobody has to do every quest. Early Ages
  may ask for less. The build warns below 15% and above 85%, and fails above 100%.
- **Never ask for something this Age or a later one locks.** The build checks quests and
  donations against all locks.
- `contributors` is gone. The build ignores it with a warning: everyone is in one team, so
  there is no "different players" rule any more.
- Ages are numbered without gaps.

### What a lock can do
Besides `items`, `locks` can hold `tags`, `mods`, `mod_exceptions`, `recipes`, `dimensions`,
`structures` and `entities`. See [tools/quests/README.md](../tools/quests/README.md#locks).

`unlock_actions` lists what stays **allowed** while the item is locked. `["pickup", "loot"]` means
players can find and keep it, but not craft, place, use or wear it.

- Do not lock an item that early recipes need, and do not lock a whole mod the early game uses.
- Always free: basic Create, belts, trains and balloons.
- Personal flight belongs in the extra stage `age_end`. No Age opens it yet. To tie it to an
  Age, add `"alsoOpens": ["age_end"]` to that Age.
- **Not tested:** whether MineColonies workers or Create deployers respect the locks.

### Handing in items
Players hand in with the normal FTB Quests item task: carry the items and click the task in the
Age quest, or open the task and press Submit. The task takes the items and keeps the count; it
does not need the whole amount at once.

**Tip: deliver by belt.** FTB Quests has Task Screens (`ftbquests:screen_1`, `screen_3`,
`screen_5`, `screen_7`). Place one, link it to a hand-in task with the Task Screen Configurator
(`ftbquests:task_screen_configurator`), and it accepts items from hoppers and pipes for the team
of the player who placed it. A Create belt or funnel that feeds the screen fills the donation by
itself. Not tested yet.

### The server team
- The first player who logs in creates the team (name and colour from `book.team` in
  `ages.json`, default "The Server") and becomes its owner. Everyone else joins it at login.
- A player who is in another party leaves it first. If they own a party with other members, FTB
  Teams hands the party to another member. Their old quest progress stays with their old team; the
  server team's progress is what counts.
- Players who were online during `/reload` join within 10 seconds.
- If the join fails, the player and the online admins get a message, and
  `logs/kubejs/server.log` has the reason. `/ages team` tries again for everyone online.
- Do not leave or disband the server team. If it is gone, the next login creates a new one, and
  the hand-in progress of the old team is lost (the points are in the ledger and stay).

## Testing

These commands need operator rights.

| Command | Use |
|---|---|
| `/ages status` | Current Age and what the next one still needs (points, paths, every donation), and the server team |
| `/ages points tech 50` | Add points |
| `/ages donate brass 64` | Count 64 items for the donation `brass` of the next Age without taking any (server team) |
| `/ages team` | Put every online player into the server team now |
| `/ages reset` | Back to Age 1, with all Ages locked again. The server team stays |
| `/ages structures` | Write all structures and tags to `local/structures.json` |
| `/history global unlock age_end` | Open a stage that has no Age |
| `/ftbquests change_progress @s reset-all` | Clear the quest progress of your team (the server team: everyone's) |

For a clean run, use both `/ages reset` and `/ftbquests change_progress @s reset-all`. The hand-in
tasks are quest progress, so only the second command clears them.

**Something does not work?** Look at `logs/kubejs/server.log` in the server folder first.
- `shared_ages.json is missing or broken`: run the build and update the server.
- A quest pays nothing: check that its `points` is above 0 and the build ran.
- An Age does not open: `/ages status` shows the missing goal.
- A player sees other progress than the others: they are not in the server team. `/ages status`
  shows the team size; `/ages team` puts them in.
- A colony task shows no progress: the player must belong to the colony (owner, officer, friend
  ...). `logs/kubejs/server.log` shows one warning if MineColonies cannot be read.
- A goal shows no progress: the book and `kubejs/config/shared_ages.json` come from different
  builds. Run the build and update again.
- An item is not locked: check its id, then the newest file in `config/historystages/logs/`.
