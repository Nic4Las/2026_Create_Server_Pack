# FTB packs and FTB Quests capabilities

Research for Shared Ages. Two parts: **A** what FTB's own 1.21.1 packs do, **B** what FTB Quests can really do in our exact version.

Nothing here was run in game. "[source]" claims were read in source code at the git tag that equals our jar version. "[unverified]" marks inference or behaviour that needs an in-game test.

**Path shorthand**

| Prefix | Meaning |
|---|---|
| `C2/` | FTB Continuum 2 v1.0.4 files (FTB pack id 136) |
| `SB4/` | FTB StoneBlock 4 v1.25.0 (id 130) |
| `AERO/` | FTB Skies 2: Aero v1.18.1 (id 134) |
| `EVO/` | FTB Evolution v1.49.0 (id 125) |
| `Q/` | [FTB-Quests tag v2101.1.41](https://github.com/FTBTeam/FTB-Quests/tree/v2101.1.41), `common/src/main/java/dev/ftb/mods/ftbquests/` |
| `X/` | [FTB-XMod-Compat tag v21.1.15](https://github.com/FTBTeam/FTB-XMod-Compat/tree/v21.1.15), `neoforge/src/main/java/dev/ftb/mods/ftbxmodcompat/neoforge/` |
| `T/` | [FTB-Teams tag v2101.1.12](https://github.com/FTBTeam/FTB-Teams/tree/v2101.1.12), `common/src/main/java/dev/ftb/mods/ftbteams/` |

Pack files came from FTB's public manifest API (`https://api.feed-the-beast.com/v1/modpacks/public/modpack/<id>/<version>`), which gives a download URL per file. All requested files downloaded. Local copies are in the session scratchpad, `research/ftb/pack136`, `pack130`, `pack134`, `pack125`.

---

## 0. The answers that matter most

1. **Build it on one KubeJS ledger, not on FTB's team data.** Keep the server-wide numbers in `server.persistentData`. Let custom tasks on the ladder quests *pull* from it once a second. This heals itself for late joiners and offline teams, and players keep their normal parties.
2. **A live server-wide "840 / 1500" is native. A graphical bar is not.** The quest book shows numbers and percent only. A bar needs an image or text trick (B2).
3. **A "Hand in" button is native** through a custom task with `setEnableButton(true)` (B3). It gives us the clicking player, which the Contributors rule needs.
4. **There is a sync trap.** Changing a custom task's maximum while the server runs does not reach connected clients in our version. Use a fixed scale of 0-1000, or force a full resync (B2).
5. **Per-Age locks should be ordinary dependencies on the Age quest.** The "lock" setting in FTB Quests locks the whole book for a team, not a chapter (B4).
6. **Pinning can follow the next Age**, with live numbers on the HUD. FTB Quests unpins a quest when it completes, so our script has to pin the next one (B5).
7. **No FTB 1.21.1 pack I examined has server-wide progression.** Everything is per team. FTB's history with team stages (desync, wrong unlocks, leave-party exploits) is the best argument for a single global ledger (A6).

---

# Part A. The packs

## A0. Which packs are really 1.21.1 NeoForge

Checked in each pack's manifest targets.

| Pack | id | Version checked | Verdict |
|---|---|---|---|
| **FTB Continuum 2** | 136 | 1.0.4, NeoForge 21.1.268 | **Chosen.** Built around eras, gated by recipes and dimensions |
| FTB StoneBlock 4 | 130 | 1.25.0 | Second reference. Tiers driven by hidden stage logic |
| FTB Skies 2: Aero | 134 | 1.18.1 | Third reference. Has Create Aeronautics 1.3.3, Apotheosis, Ars Nouveau, EnderStorage |
| FTB Evolution | 125 | 1.49.0 | Mostly open progression, one big gate |
| Direwolf20 1.21 | 126 | - | 1.21.1, not examined |
| FTB OceanBlock 2 | 128 | 1.23.1 | 1.21.1, not examined |
| FTB Skies 2 | 129 | 1.26.1 | 1.21.1, not examined |
| FTB Evolution 2 | 135 | - | **Not ours**: Minecraft 26.1.2 |

Continuum 2 is the closest match: it ships the same versions of FTB Quests, Teams, XMod Compat, Library, KubeJS and Create that we use. It is also very new (1.0.4), so it has little player feedback yet.

## A1. Continuum 2: structure

Source: `C2/config/ftbquests/quests/chapters/*.snbt`, `chapter_groups.snbt`, `data.snbt`, counted with a parser.

- **31 chapters, 1021 quests.** Four groups: Project Notes, Prehistoric, Modern, Future. Two chapters sit outside groups: Welcome, and the hub "The Continuum Project" (`the_future.snbt`, 32 quests).
- Largest chapters: Prehistoric 145, Petrochemistry 105, Medium and High Voltage 97, NauTec 56, Extreme to Quantum 56, Low Voltage 49, AE 47, Endgame 45.
- **An era is a dimension** (`ftb:prehistoric`, `ftb:modern`, then the future hub).
- **The hub chapter is the spine.** Milestones in the hub open the big chapters through cross-chapter dependencies, and chapters feed back into the hub. Example chain: hub "Entangled Fabricator" opens Modern; hub "Industrial Echo" needs that plus a Modern quest; Modern "Electronic Circuit" needs Industrial Echo and leads to Medium Voltage.
- **The ending splits into four parallel tracks** (Track A to D) that meet again at one final build.
- **Locked quests stay visible.** Only 23 quests use `hide_until_deps_complete`, and those are lore. 452 quests are `optional`. 106 use `hide_dependency_lines`, and 84 set visibility per line, to keep long cross-chapter lines from cluttering the view.
- `progression_mode: "flexible"` and `show_lock_icons: false` in `data.snbt`: the book is a guide, not the gate.

## A2. Continuum 2: how things are blocked

The real gate is **recipes**. The book only explains.

**Recipe moved behind a machine of the right tier**, `C2/kubejs/server_scripts/recipes/mods/create.js`:

```js
// Recipe rewrites for Create: Modern Industrialization-first balancing
MI['efab_' + mk](2, 200)
  .itemIn('#c:gears/steel')
  ...
  .itemOut('create:schematicannon')
  .registeredCondition({ 'miei:stress': { su: 32, rpm: 16 } })
```

**Recipe behind a team stage**, `C2/kubejs/server_scripts/recipes/endgame.js`:

```js
.itemOut('4x ' + c2 + 'reality_casing')
.registeredCondition({ 'miei:stage': { stage: HALF } })   // HALF = 'ftb_team_dyson_50'
```

This stage condition comes from the pack's machine mod and applies only to those machines. It is not a general crafting lock.

**Ingredient swap**, `C2/kubejs/server_scripts/recipes/replacements.js`: netherite ingots become netherite plates for Sophisticated Storage, netherite gear, `create:crafting/appliances/netherite_*`, and others.

**Remove and hide**, `C2/kubejs/server_scripts/recipes/removals.js`, list `removeAndHideIO`. Hidden items also disappear from the recipe viewer.

**Right-click block with a message**, `C2/kubejs/server_scripts/systems/enchanting_lock.js` (whole file):

```js
BlockEvents.rightClicked('minecraft:enchanting_table', (event) => {
  event.player.tell(Text.translate('ftb.enchanting_table.disabled').gray().italic())
  event.cancel()
})
```

**Portals**, `C2/kubejs/server_scripts/systems/portal_lock.js`: cancels `BlockEvent$PortalSpawnEvent`, and separately explains why when a player uses flint on obsidian or an eye on a frame.

**Dimension travel**, `C2/kubejs/server_scripts/systems/overworld_lock.js`: cancels `EntityTravelToDimensionEvent`, then scans each player every 20 ticks and checks on respawn. FTB did not trust the event alone.

**Commands**, `C2/kubejs/server_scripts/systems/era_command_lock.js`: cancels NeoForge's `CommandEvent` by parsed path, so `/ftbteambases home` only works in the future era.

**Teleport items between eras**, `C2/kubejs/server_scripts/systems/era_teleport_guard.js`: ender pearls, teleport pads and hearth crystals.

## A3. Continuum 2: how things are unlocked

- **Per team, never global.**
- Rewards: 861 xp, 823 random-table, 176 item, 38 currency, 5 gamestage, 4 choice, 1 command.
- Team stages named `ftb_team_*` are the source of truth. `C2/kubejs/server_scripts/systems/team_stages.js` copies them to each player's KubeJS stages every 20 ticks and on login or team change.
- Crafting and advancement events also grant stages (`systems/multidimensional_call.js`, `systems/dyson.js`). The final project reports 50, 75 and 100 percent as advancements, each with a cutscene.
- **Leaving a party resets the player's whole quest book, stages, wallet and homes** (`team_stages.js`). That is how strongly FTB had to react to party exploits.

## A4. FTB Quests features used, by pack

| | Continuum 2 | StoneBlock 4 | Skies 2: Aero | Evolution |
|---|---|---|---|---|
| Chapters / quests | 31 / 1021 | 22 / 942 | 32 / 1635 | 41 / 2122 |
| Notable tasks | item 1459, advancement 31, observation 20, dimension 18, checkmark 17, custom 13, structure 8 | gamestage 91, checkmark 88, structure 54, kill 29 | custom flight-distance tasks | - |
| Notable rewards | xp, random table | currency 794, gamestage 248, command 66, loot 30, custom 21, toast 21 | custom rewards that grant stages | xp 1634, loot 768, choice 356 |
| Unusual | 168 images, 23 appear only after a quest is done; tags pick the theme per chapter | hidden logic chapter; 45 daily quests with `repeat_cooldown` 82800 s | `max_completable_dependents: 1` for exclusive choices | one giant "Pyramid" gate |

Tricks worth knowing:

- **Hidden logic chapter.** `SB4/config/ftbquests/quests/chapters/thebackrooms.snbt` holds 77 invisible quests with stage tasks. Visible tier chapters depend on them. This is how a script drives a native lock.
- **Custom task with a live number.** `AERO/kubejs/server_scripts/common/handlers/quest.js` counts blocks flown on an Aeronautics ship, with goals of 1,000 and 1,000,000:
  ```js
  event.setCheckTimer(20); // Checks every 1 second
  event.setMaxProgress(distance);
  event.setCheck((task, player) => { ... task.setProgress(wholeBlocks) })
  ```
  The total is kept in `team.getExtraData()`. It needs only Aeronautics, so we could copy the idea directly.
- **One script for many custom rewards.** `SB4/kubejs/server_scripts/event_handlers/player/quest/` (`worldengine_quests.js`, `echo_completion.js`) branch on `event.reward.tags`, so designers add a tag in the editor instead of new code.
- **Custom tasks configured by tags** such as `modern_only`, `item=...`, `count=...` (`C2/kubejs/server_scripts/systems/modern_quest_tasks.js`).
- **Re-attach after `/reload`.** The same file loops over all quest objects and attaches its checks again, then calls `file.clearCachedData()`, because the custom task event fires only when the book loads.

## A5. What they do to mods we also have

| Content | What FTB did | Source |
|---|---|---|
| **Elytra / jetpacks** | Continuum 2 removes all Oritech jetpacks and the AE flight card. The PneumaticCraft script places "flight and flux" at its high-voltage tier. The Advanced Rocketry jetpack moves to a mid-tier machine. | `C2/.../recipes/removals.js` l.174-177, 829; `recipes/mods/pneumaticcraft.js` l.2; `recipes/mods/adv_rocketry.js` l.57 |
| **Aeronautics** | Skies 2: Aero does not restrict it. It is the theme, with a 61-quest chapter. They *rewarded* distance flown. | `AERO/config/ftbquests/quests`, `common/handlers/quest.js` |
| **Aeronautics problems** | Crash loop after force-loading a ship through a contraption claim block; players sent millions of blocks away on leaving a Compact Machine; redstone-link controls dead until reload; ships not passing a portal. Fixed in 1.0.1 to 1.14.0. | Aero changelogs (API `.../134/<ver>/changelog`: ids 100422, 100471, 100576) |
| **Creative flight as loot** | Added as a "novelty stick", then removed in 1.1.0, then a login script had to delete the ones players already owned. | Changelog 134 v1.1.0, v1.3.0; `AERO/kubejs/server_scripts/event_handlers/player/player.js` l.176-229 |
| **Ars Nouveau warp scroll** | StoneBlock 4 removes the recipe and re-adds it in its tiered machine, needing four upgrades including Twilight. | `SB4/.../recipes/removals.js` l.196; `.../custom_machinery/world_engine.js` l.2748 |
| **Ars glide / blink / launch** | Not blocked in StoneBlock 4 or Aero as far as I found. They are only random entries in a glyph loot item. | `SB4/.../items/codex_glyph.js` l.115, 216, 220 |
| **EnderStorage** | StoneBlock 4 removes the chest and tank recipes and re-adds them late (machine plus "chroniton" upgrade, makes two). | `SB4/.../removals.js` l.160-161; `world_engine.js` l.1304, 1317 |
| **Create** | Continuum 2 removes crushing wheels and the electron tube, and puts schematicannon, large water wheel, millstone and steam engine behind steel. Far harsher than we want. | `C2/.../recipes/mods/create.js`, `removals.js` |
| **Create hypertubes** | Continuum 2 keeps them; only the cogwheel ingredient changes. | `C2/.../removals.js` l.1189 |
| **Sophisticated Storage / Backpacks** | Continuum 2 removes the top stack upgrades (storage tier 4, 5, omega; backpack tier 3, 4, omega), the inception upgrade, and gold/diamond/netherite tanks. | `C2/.../removals.js` |
| **Create Crafts & Additions** | Modular accumulator removed. | same |
| **Apotheosis** | Aero removes only the gold-to-diamond smithing upgrades. | `AERO/.../removals.js` l.8-16 |
| **MineColonies** | None of the four examined packs has it. | manifests |

## A6. Ideas worth borrowing, and what went badly

**Borrow**

1. Hub chapter as spine, path chapters hanging off it. This is our "Ages" ladder.
2. "Moved, not deleted": remove the recipe and re-add it at the right tier, so the recipe viewer still shows how to get the item.
3. Always pair a block with a one-line reason in chat.
4. Images that appear when a quest completes, to light up the ladder as Ages open.
5. Distance flown on an airship as an Adventure or Tech goal.
6. A dependable safety net: cancel the event *and* scan once a second.
7. `autofocus_id` on chapters so they open at the right quest (27 of 31 chapters in Continuum 2).

**Went badly**

1. **Stages drifted between player, team and quest book.** StoneBlock 4 launched with player stages, moved to team stages in 1.9.0 ("We've resigned the way stages are handled in the backend to take a teams based approach"), then needed 1.9.3: "Added login stage sync that mirrors team stages to player stages as a safety net against desync", "Fixed party join handler not copying team stages to the joining player", "Fixed Teams.hasStage() returning null instead of false". (API changelog 130: ids 100214, 100232.)
2. **Wrong unlocks for everyone in a team.** [#10627](https://github.com/FTBTeam/FTB-Modpack-Issues/issues/10627): completing one story quest unlocked all others. The fix could not repair saves; players were told to restore backups.
3. **Leaving a party kept unlocks** until 1.12.0, "Removes Team Stages and KubeJS stages when leaving a party", for [#12112](https://github.com/FTBTeam/FTB-Modpack-Issues/issues/12112).
4. **Joining a team destroyed solo progress** in the player's eyes: [#10281](https://github.com/FTBTeam/FTB-Modpack-Issues/issues/10281). Others could not progress inside a team: [#10608](https://github.com/FTBTeam/FTB-Modpack-Issues/issues/10608).
5. **Progression bypasses** through a recipe in another mod kept being found after release (StoneBlock 4 1.7.0: Create Shimmer recipe "causing a progression bypass"; 1.7.1: "Rage Glove being accessible too early" #11524). Expect leaks. Check every mod that can produce a locked item, including loot and trades.
6. Continuum 2's early reports are mostly performance and first-join problems. I found no public complaints about its gating, and one [report](https://github.com/FTBTeam/FTB-Modpack-Issues/issues/14225) that the guide tells new players to open an item they do not have yet. I did not search Reddit or Discord.

---

# Part B. FTB Quests 2101.1.41: what it can do

Versions: FTB Quests 2101.1.41, Teams 2101.1.12, Library 2101.1.41, XMod Compat 21.1.15, KubeJS 2101.7.2-build.381. The task and reward classes were cross-checked in our jar.

## B0. Feature reference

### Task types (16)

`Q/quest/task/TaskTypes.java`; energy is in `neoforge/src/main/java/`.

| Type | Settings |
|---|---|
| item | count, consume (yes/no/default), only from crafting, component match (none/fuzzy/strict), task-screen only |
| **custom** | recipe focus item; everything else from KubeJS |
| xp | value, points or levels |
| dimension, biome, structure | the target |
| stat | a vanilla statistic and value |
| kill | entity or entity tag, count, custom name, NBT filter |
| location | dimension, box position and size |
| checkmark | a click |
| advancement | advancement, criterion |
| observation | look at block/entity/fluid (also by tag, state, NBT) for a time |
| interaction | right-click a block or entity |
| gamestage | stage name, **player or team stage**; polled every 20 ticks |
| fluid, energy | amount; energy also max input |

All tasks: title, icon, tags, `optional_task`, `disable_toast`.

### Reward types (13)

`Q/quest/reward/RewardTypes.java`: item (random bonus, only one), choice, all-table, random, loot, command, **custom** (KubeJS), xp, xp levels, advancement, toast, gamestage (add/remove, per team if team reward), currency (only with an economy provider installed).

Every reward: team reward (yes/no/default), auto-claim (default, disabled, enabled, no toast, invisible), `exclude_from_claim_all`, `ignore_reward_blocking`.

Command reward: permission level 0-4, silent, feedback message; placeholders `{p} {x} {y} {z} {chapter} {quest} {team} {team_id} {long_team_id} {member_count} {online_member_count}` (`Q/quest/reward/CommandReward.java` l.105-125).

**Team reward means one claim per team, and only the player who clicks receives it.**

### Quest settings

`Q/quest/Quest.java`, `fillConfigGroup` (about l.730-780).

- **Dependencies:** on quests, tasks or whole chapters, also in other chapters. Mode: all completed, one completed, all started, one started. Or a minimum number (`min_required_dependencies`), which gives "2 of 3 paths" natively.
- **Exclusive choice:** `max_completable_dependents`; the file setting `hide_excluded_quests` hides the rest.
- **Visibility:** `hide_until_deps_complete`, `hide_until_deps_visible`, `invisible` (optionally until N tasks done), `hide_details_until_startable`, `hide_text_until_complete`, `hide_lock_icon`.
- **Default for a locked quest: visible, darkened, marked locked.** This is our "visible but blocked" with no extra work.
- **Lines:** hide per quest, per dependent or per single line; Bezier curves.
- **Behaviour:** `can_repeat`, `repeat_cooldown` (seconds), `optional`, `require_sequential_tasks`, `progression_mode` (default, linear, flexible), `ignore_reward_blocking`.
- **Look:** shape, size 0-8, x/y, minimum width, icon scale, preset. Text supports formatting, images, several pages, and clickable items.
- `guide_page`, `disable_jei`.

### Chapter and file settings

- **Chapter** (`Q/quest/Chapter.java` l.429-450): `always_invisible` (rewards auto-claim, no toasts), default shape/size/preset, default hide rules, `autofocus_id`, `progression_mode`, `default_repeatable`, `consume_items`, sequential tasks. Chapters can be grouped. A **quest link** shows one quest in a second chapter.
- **File** (`Q/quest/BaseQuestFile.java` l.1312-1343): defaults for team reward (also per reward type), consume items, auto-claim, shape and preset; `progression_mode`; `detection_delay`; `pause_game`; `disable_gui`; `lock_message`; `show_lock_icons`; `drop_book_on_death`; `hide_excluded_quests`; `suppress_all_autoclaiming`; `fallback_locale`; emergency items with cooldown; loot crate drop weights.
- **Progress mode:** *linear* freezes locked quests. *Flexible* counts progress while locked, and everything completes the moment the lock opens.

### Images, theme, other

- **Images** (`Q/quest/ChapterImage.java` l.270-294): position, size, rotation, colour, transparency, layer, text on the image, editor-only. `dependency` = shown only after this team completes that quest.
- **Image click actions** (`Q/quest/ImageClickAction.java`): open link, open quest, **run command** (as the player), custom client event, **show recipe**, show docs.
- **Theme file** `assets/ftbquests/ftb_quests_theme.txt` in a resource pack: colours, icons and backgrounds for all, by id, by tag or by type. New shapes come from a resource pack folder.
- **Blocks:** task screens (1x1 to 7x7, show progress in the world, accept piped items), quest and stage barriers (open per player, or by player/team stage), detector (redstone completes an object for nearby players' teams), loot crate opener.
- Reward tables and loot crates with weights, colour, glow and mob drop chances.
- Text per language lives in `config/ftbquests/quests/lang/<locale>.snbt`.

### Commands

`Q/command/FTBQuestsCommands.java`, root `/ftbquests`:

| Command | Use |
|---|---|
| `change_progress <players> complete\|reset <id or #tag>`, `complete-all`, `reset-all` | online players only |
| `open_book [object]` | no permission needed |
| `locked [true/false] [player]` | locks the **whole** book |
| `block_rewards`, `editing_mode` | per player or team |
| `reload [quests\|team_progress]` | also refires custom task events |
| `generate_chapter ...`, `export_/import_reward_table_...`, `delete_empty_reward_tables`, `clear_item_display_cache`, `cleanup_stale_translations` | editing |

FTB Teams: `/ftbteams teamstage <player> add|remove|list`, `force-add <party> <players>` (works for known offline profiles), `force-remove`, `force-disband`, `server create|delete`, `party ...`.

### KubeJS

`X/ftbquests/kubejs/`.

| Event | Gives |
|---|---|
| `FTBQuestsEvents.customTask(id, e)` | `getTask`, `setCheck`, `setCheckTimer`, `setEnableButton`, `setMaxProgress` |
| `FTBQuestsEvents.customReward(id, e)` | player, reward, notify |
| `FTBQuestsEvents.completed(id or '#tag', e)`, `started` | data, object, player, online members |
| `FTBQuestsEvents.customFilterItem` (client) | item filters |
| `FTBTeamsEvents.playerJoinedParty`, `playerLeftParty` | team changes |

- Binding `FTBQuests`: `getData(player)`, `getData(level, uuid)`, `getObject(level, id)`, `getFile(level)`.
- `player.data.ftbquests`: `addProgress`, `complete`, `reset`, `changeProgress`, `isCompleted`, `isStarted`, `canStartQuest`, `getTaskProgress`, `setLocked`.
- FTB's own packs load `dev.ftb.mods.ftbquests.quest.ServerQuestFile` and `dev.ftb.mods.ftbteams.api.*` with `Java.loadClass`, so the full server API is reachable.

**Event traps**

- The completed event is posted once for the id **and once per tag** (`FTBQuestsKubeJSPlugin.java` l.76-78). A handler without a target can therefore run several times; FTB has an [open issue](https://github.com/FTBTeam/FTB-Mods-Issues/issues/1269) about exactly this. For Age Points, listen to one tag only, e.g. `'#age_points'`.
- `event.player` can be empty: kill and interaction tasks do not set the current player [source]. Never rely on it for Contributors.
- Custom task events fire when the book loads, not on `/reload`. An FTB developer confirms it in [#1230](https://github.com/FTBTeam/FTB-Mods-Issues/issues/1230): restart or `/ftbquests reload`.

### Stages and recipe viewers

- XMod Compat picks the stage provider; on our version that is KubeJS player stages. Team stages are separate, stored in FTB Teams, and work while members are offline (`T/api/TeamStagesHelper`).
- FTB Quests has **only a JEI plugin** (quests as recipes, loot crates, "show recipe"). There is no native EMI code. We run both; EMI ships a JEI bridge. Whether clicking an item in the book opens EMI correctly is [unverified] and needs a quick test.

## B1. Server-wide state

**Fact base [source].** Progress is stored per team in `world/ftbquests/<team uuid>.snbt`. All files are loaded at server start (`Q/quest/ServerQuestFile.java` l.82 ff.), so a script can write to offline teams with `getAllTeamData()` and it will be saved.

| Approach | Offline | Late joiners | Good | Bad |
|---|---|---|---|---|
| **One party for everybody** | shared automatically | must be force-added at first login | live sync for free, no code for progress | no own parties; FTB Chunks claims are shared too; "points once per team" becomes once per server; joining merges solo progress without events; owner cannot simply leave |
| **FTB "server team"** | - | - | none for us | **does not work**: a player's effective team is only ever their own or a party (`T/data/TeamManagerImpl.java` l.123, 198, 432) |
| **Script pushes to every team** | works | new teams need a push at creation and login | instant | easy to miss a case; this is what FTB's stage sync struggled with |
| **Script ledger, tasks pull from it (recommended)** | nothing to do: the next check after login fixes it | same | one truth, self-healing, parties stay normal | about 1 s delay; needs KubeJS code |
| **Team stage for every team + gamestage task** | works | needs a stage push at login | native task type | no number, only yes/no |

**Recommendation:** ledger plus pull. On Age unlock, also push once to all teams so offline teams have the Age recorded. Recipe and item locks should read the ledger, never the quest book.

```js
// Sketch, untested. The global truth is server.persistentData.ages
FTBQuestsEvents.customTask('#ID_OF_POINTS_TASK_WITHOUT_HASH', e => {
  e.setMaxProgress(1000)      // fixed scale, see B2
  e.setCheckTimer(20)
  e.setCheck((task, player) => task.setProgress(agesPermille(player.server, 'points')))
})
```

**Party farming.** Creating a party copies the creator's progress; joining merges; leaving gives back the old solo progress (`ServerQuestFile.java` l.277-325). So a group could complete a quest in a party, leave, and complete it again. Store "quest X already paid for player Y" in the ledger and check all members before paying points.

## B2. Live server-wide progress for every team

**Yes, as numbers.** `TeamData.setProgress` (`Q/quest/TeamData.java` l.670-710) limits the value to 0..max, sends it to online members, and completes the task at max if dependencies are done. If nothing changed, it sends nothing, so calling it every second is cheap.

How a custom task works (`Q/quest/task/CustomTask.java`):

- `maxProgress` defaults to 1, `checkTimer` to 1 tick. Neither is saved; the script sets them at every load.
- The check runs per **online player** every `checkTimer` ticks, only while the team may start the quest and has not finished the task (`Q/FTBQuestsEventHandler.java` l.189 ff.).
- It shows as `x / y [n%]` in the task tooltip, percent on the quest, and text on the HUD when pinned.

**The sync trap.** Changing the maximum at runtime queues an update (l.74-79), but that packet uses `writeData`, which for custom tasks contains only the recipe item (l.105-109). The maximum is only in `writeNetData` (l.119-125), which goes out on login and on `/ftbquests reload quests`. I confirmed the same code in our jar with `javap`. Result: the client keeps the old maximum until relog. This matters because our donation goals scale with active players.

Ways around it:

1. **Fixed scale** (recommended): always 0-1000 or 0-100, and scale the value. Put the real numbers in text.
2. Set the goal when an Age opens and then run `/ftbquests reload quests`.
3. Use item tasks: their count is in the normal packet [unverified].

**Other behaviour**

- Setting 0 clears the task's started and completed state. Any lower number above 0 does not undo completion.
- Linear mode shows no progress for a locked quest. Place the progress tasks on the *next* Age's quest, whose dependency (the current Age) is already done.

**A real-looking bar**

1. Native: ten hidden milestone quests (10%, 20%, ...) and ten image segments with `dependency`. Robust, more editing work.
2. Text bar: send the quest subtitle as `█████░░ 62%` with `SyncTranslationMessageToClient`. Live, but needs resending at login [unverified in game].
3. Outside the book: a vanilla boss bar, or a task screen block at spawn that shows progress in the world.

## B3. "Hand in" to a shared pool

**Yes, natively with a custom task button.**

- `setEnableButton(true)` makes the task clickable; a click sends `SubmitTaskMessage`, which calls our check with the clicking player (`Q/net/SubmitTaskMessage.java` l.26-37).
- **Set `setCheckTimer(0)`** so the check runs *only* on click (`CustomTask.autoSubmitOnPlayerTick`, l.100). With a timer above 0 the same function also runs by itself and would take items without asking.
- In the check: remove items from the player, add to the ledger, record the player as contributor, then push progress to all teams.

```js
// Sketch, untested
e.setEnableButton(true); e.setCheckTimer(0); e.setMaxProgress(1000)
e.setCheck((task, player) => {
  const taken = agesTakeItems(player, 'create:brass_ingot', 64)
  if (!taken) return
  agesDonate(player, 'brass', taken)   // ledger + contributor
  agesPushToAllTeams(player.server)    // everyone's number moves
})
```

Limits:

- The book shows no "click to hand in" hint on custom tasks. Put it in the title.
- A clickable task no longer opens the recipe on click. Put the item in the description, where it is clickable, or add an image with "show recipe".
- Because the timer is 0, a hand-in task does not pull by itself. Push to all teams after each donation and at login, or use a second pulling task for the display.
- Once a team's task is complete, clicks do nothing (l.145). Nothing can be over-donated.

| Alternative | Why second choice |
|---|---|
| Native consuming item task, script adds up the changes | Familiar screen and pipes work through task screens, but no player name, so Contributors fails; can overshoot |
| Repeatable quest (consume 64) with a custom reward | Works and gives the player; more clicks; clutters toasts |
| Image button that runs a command | Works, but it is a chat command in disguise |

## B4. Driving locks and progress from outside

Do **not** use `setLocked` or `/ftbquests locked`: it freezes the whole book for that team (`TeamData.java` l.670-673, 743). There is no per-chapter lock API. Make every quest of Age N depend on the Age N quest (or its first row do so), then complete that Age quest.

| Way | Call | Offline teams |
|---|---|---|
| Command | `/ftbquests change_progress @a complete <id or #tag>` | no |
| Player wrapper | `player.data.ftbquests.complete(id)` | no |
| Set progress | `file.getAllTeamData().forEach(d => d.setProgress(task, n))` | **yes** |
| Force complete | `questObject.forceProgress(teamData, new ProgressChange(questObject, uuid).setReset(false))` | **yes** |
| Native stage | team stage plus gamestage task | yes, if pushed |
| Hidden logic quests | as StoneBlock 4 | depends on the driver |

Continuum 2 uses the force call in production, in reset direction: `file.forceProgress(data, new ProgressChange(file, uuid).setReset(true))` (`systems/team_stages.js`).

**Use linear mode for path chapters.** In flexible mode, work done early is banked and pays out in one burst when an Age opens, which could nearly fill the next Age at once.

## B5. Pinning and showing the next Age

- Each player pins for themselves; pins are stored on the server inside the team file.
- The tracker on the HUD shows the quest title, percent, and each unfinished task with its numbers. Players can move, scale and hide it. A locked quest can be pinned too. (`Q/client/PinnedQuestsTracker.java`)
- With our pulling tasks the pinned next Age shows live points, donations, paths and contributors as four lines.
- **A quest unpins itself on completion** for the whole team (`TeamData.markTaskCompleted`, l.727-731).
- A script can pin: `teamData.setQuestPinned(player, questId, true)` (l.831), plus `TogglePinnedResponseMessage(questId, true)` to that player so the client notices [unverified in game]. So we can pin Age 1 on first join, and on unlock pin the next Age for everybody who had the old one pinned.
- Avoid recommending the "auto-pin" option: it pins every available quest, and caused stutter in an earlier version ([#2208](https://github.com/FTBTeam/FTB-Mods-Issues/issues/2208), closed).

## B6. Mapping to the Shared Ages design

| Design element | Native? | How |
|---|---|---|
| Ladder chapter with live numbers | yes | one quest per Age, four custom tasks: points, paths, donations, contributors |
| Graphical bars | no | image segments, or text bar |
| Locked content visible | yes | default look of locked quests |
| "Hand in" | yes | button task, timer 0 |
| Opens for everybody | script | ledger plus push to all teams |
| 2 of 3 paths | script | counted in the ledger; `min_required_dependencies` only counts quests, not shares |
| Once per team | partly | completion is once per team, but parties can be changed; keep a ledger |
| Next Age on the HUD | yes + small script | pinning |
| Recipe on click | yes | item tasks and description links; EMI needs a test |
| Announcement | script | KubeJS title, sound, chat |

**Test these first, in this order** (about an hour on a test server):

1. Pulling custom task with two separate teams, one offline.
2. Hand-in button, including a full and an empty inventory, and two people clicking at once.
3. Script pinning at login and at unlock.
4. Item click in the book opening EMI.
5. `/reload` followed by a hand-in. Without the re-attach code from A4, old checks stay active.
6. First join of a new player. There is an open, general [report](https://github.com/FTBTeam/FTB-Mods-Issues/issues/1648) of quest books failing to sync for new players on large 1.21.1 servers.

## Gaps

- Nothing was run in game. Code sketches are untested.
- Direwolf20, OceanBlock 2 and Skies 2 were only version-checked.
- Reddit and Discord opinions were not searched. Issue tracker and changelog coverage is partial: changelogs of the last 40 versions of StoneBlock 4 and Aero were filtered by keyword, not read in full.
- Continuum 2's companion mod contains further era checks in Java ([source](https://github.com/FTBTeam/FTB-Continuum2-Companion)). I listed its classes but did not analyse them.
