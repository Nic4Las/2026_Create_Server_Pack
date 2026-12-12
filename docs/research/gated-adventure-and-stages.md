# Hard-gated adventure pack, and tools for server-wide locks

Researched 2026-12-12. Nothing was run in game. Everything below comes from pack files, docs, decompiled jars and issue trackers.

Marks used:
- **[unverified]** = inference or memory, not read directly in a file.
- Pack paths in Part A are relative to the pack zip's `overrides/` folder unless stated.
- `src/<mod>/...` paths are Vineflower decompiles of the published jars, in the research scratch folder
  `C:\Users\Niclas\AppData\Local\Temp\claude\587c9f596fd3b227\6d910256-faf9-40a1-a2e2-37fab01ffc2a\scratchpad\research\adv2`.

## Short version

- Pack studied: **Vault Hunters 3rd Edition** (1.18.2). Its research system is the best model found for "visible but blocked".
- Side case: **Ascension of Ages** (NeoForge 1.21.1). It gates Create by age, so its mistakes are directly ours to avoid.
- Tool: **History Stages 6.2.0** with *global* stages, opened by KubeJS or a command, not by its own FTB Quests reward. That reward is compiled against an older FTB Quests method signature than the one we ship.
- It needs help from KubeJS or datapacks for four things: Apotheosis world tiers, Ars spells, MineColonies teleports, and colony crafting.
- Before adopting it, run the test list at the end of Part B. Nobody has tested it with this mod set.

---

# Part A: the pack

## Candidates

Numbers are from `https://api.cfwidget.com/<project>` on the research date.

| Pack | Version | Downloads | Decision |
|---|---|---|---|
| **Vault Hunters 3rd Edition** (CurseForge 711537) | 1.18.2 Forge | 5.97 M | **Chosen.** Locks mods behind research, dungeon and boss driven, ships readable JSON. Contains Create, Waystones and Sophisticated Backpacks |
| RLCraft | 1.12.2 | 30.8 M | Too old; gating is mostly level requirements [unverified] |
| DawnCraft | 1.18.2 | 10.6 M | Leans on advanced combat [unverified], which the owner dislikes |
| Craft to Exile 2 | 1.20.1 | 2.9 M | Stat and loot ARPG; little to learn about locking tech [unverified] |
| MC Eternal 2 | 1.20.1 | 2.03 M | Kitchen-sink quest pack, softer gates [unverified] |
| Ascension of Ages | 1.21.1 NeoForge | small | Not popular enough to be the main case; used as side case |

Files read: `Vault-Hunters-Official-Pack-3rd-Ed.-3.22.3.zip` (CurseForge file 10203028) and `the_vault-1.18.2-3.22.3.7286.jar` (file 10202757).

## 1. Structure, gating, pacing

- The loop is: craft a crystal at an altar, run a timed dungeon, gain vault levels, spend knowledge on research, unlock mods.
- Level cap is 100. XP per level rises from 1,000 to about 98,700 at level 50, 246,750 at 65 and 493,500 at 80 (`config/the_vault/vault_levels.json`).
- There are 31 whole-mod researches and 29 custom ones (`config/the_vault/researches.json`).
- Each altar crystal demands a random mix of resource, mob, farm and misc items, scaled by level (`config/the_vault/vault_altar/vault_altar_ingredients.json`).
- The endgame is the Herald boss. A gamerule sets its minimum level to 100 (`vaultHeraldMinLevel`).
- **Specialisation is priced, not forced.** In `config/the_vault/researches_groups.json`, taking one mod raises the price of the others in its group: BigMods (Create, Mekanism, Thermal, Botania) +12, Power +6, Handling +5, Storage +0.24, QoL nothing.

This pacing assumes months of play. Our target is 1 to 2 weeks, so copy the shape and not the numbers.

## 2. How things are locked

Each research lists mods or items, plus flags for what is blocked. Waystones in `config/the_vault/researches.json` (cost 1) uses:

```json
{"BLOCK_INTERACTABILITY":true,"USABILITY":true,"CRAFTABILITY":true}
```

The other flags are `HITTABILITY` and `ENTITY_INTERACTABILITY`.

| Research | Cost | What is blocked |
|---|---|---|
| Create (with createaddition, copycats, railways, moreburners) | 6 | **Crafting only** |
| Waystones | 1 | Craft, use, interact |
| Entangled (wireless block links) | 3 | Craft, use, interact |
| Refined Storage / AE2 | 2 each | Craft, use, interact |
| Automatic Genius | 1 | All autocrafters, including `create:mechanical_crafter` |
| Backpacks: iron, gold, diamond, netherite | 1, 1, 2, 3 | Four separate researches |

- Enforcement is in `src/vh/iskallia/vault/research/StageManager.java`. It listens to crafting, right click, left click, entity interaction and attack events.
- A blocked click is cancelled and an overlay says which research is needed. Item tooltips say the same. Items stay visible.
- A blocked craft destroys the result and drops the ingredients back.
- Prerequisites are in `config/the_vault/skill_gates.json` (`dependsOn`, `lockedBy`). Example: the gold backpack tier needs the iron tier.
- Recipes are changed with **CraftTweaker**, not KubeJS. `scripts/00_remove_recipes.zs` removes items outright. `scripts/Create.zs` makes the andesite, brass and copper casings need vault chromatic iron, so dungeon material feeds tech.

## 3. Unlocking, and who shares it

- State is per player and shared with teammates, with a chat message and a team feed entry (`src/vh/iskallia/vault/world/data/PlayerResearchesData.java`, `TeamSharing.RESEARCH`).
- There is **no server-wide mode**. The gamerule `vaultResearchLock` lifts all locks for everybody.
- `team_tasks.json` holds very large team counters, for example kill 2,000 tanks, loot 25,000 wooden chests, submit 100,000 Larimar.

## 4. Quests

It does not use FTB Quests. The vault mod has its own system in `config/the_vault/quest/quests.json`:

- 104 quests in 7 chapters, as a mostly linear tutorial.
- Types include checkmark, collection, block_interact, forge_gear, complete_vault, task and greed_progress.
- Rewards are items, vault XP and skill points. The quests teach; research does the gating.

## 5. Mods we also have

| Topic | What Vault Hunters does | Source |
|---|---|---|
| Creative flight | "Angel" expertise, unlock level 50 of 100 | `config/the_vault/expertises.json` |
| Elytra | Only the Mekanism elytra unit is removed; no vanilla elytra rule found | `scripts/00_remove_recipes.zs:537` |
| Teleport | Waystones cheap to research, but do not work in vaults | `skill_descriptions.json` |
| Dungeon bans | Waystones, ender chest, `create:deployer`, schematicannon, cart assembler, wireless terminals and chorus fruit banned **inside vaults** | `config/the_vault/vault_general.json`, `ITEM_BLACKLIST` |
| Create | Parts need dungeon material; crafting locked until researched | `scripts/Create.zs` |
| Backpacks | One research per tier | `researches.json` |
| Apotheosis, MineColonies | Not found among the researches | `researches.json` |

## 6. Borrow, avoid, and what carries over

**Borrow for Shared Ages**

1. Put a "needs X" line on the item tooltip and on the failed click. Both matter.
2. Lock Create **crafting** rather than use. Nothing already built stops working.
3. Split storage and backpacks into tiers across Ages.
4. Make dungeon material an ingredient of tech casings. It links Adventure to Tech without combat skill checks on every player.
5. Ban teleports and deployers *inside* dungeons even after they are unlocked elsewhere.
6. Use mixed donation lists (ore, mob, farm, misc) that grow per Age.
7. Give an admin one switch that lifts every lock.

**What went badly**

- **Automation bypassed the locks, then over-blocked.** The vault jar now contains special owner checks for AE2 and Refined Storage (`AppliedEnergisticsResearchCheck`, `NetworkOwnerResearchCheck`).
- Third-party fixes still exist. [Vault Autocrafting Fix](https://www.curseforge.com/minecraft/mc-mods/vault-autocrafting-fix) makes AE2, Refined Storage and Create crafters respect unlocks. Vault Mod Tweaks lists "fake players work with research again". Both descriptions were seen only in search results, not on the pages themselves.
- I found no solid source for player complaints about cost or pacing, so I make no claim there.

**Translates to 1.21.1:** the lock design, tooltip wording, tiered storage, rising cost for a second big mod, team tasks.
**Does not translate:** the vault mod itself (1.18.2), its quests and research screens, CraftTweaker scripts, and its per-team state.

## Side case: Ascension of Ages (1.21.1)

Source: [ascension-of-ages-public](https://github.com/andrewgodowsky/ascension-of-ages-public), commit 298546c. Eight ages, 59 chapter files. `CHANGELOG.md` reports 1,820 quests. It uses AStages with KubeJS.

| Lock | Age | File in `kubejs/server_scripts/` |
|---|---|---|
| Andesite machines | Medieval | `aoa_astages_01g_create_family.js` |
| Brass, logistics, trains | Renaissance | same |
| Electric Create addons | Industrial | same |
| Nether and End | Renaissance | `aoa_astages_03_dimension_restrictions.js` |
| Waystones / portable warp stones | Renaissance / Industrial | `aoa_astages_07_progression_bypass_restrictions.js` |
| Jetpacks / elytra module | Industrial / Atomic | same |

Its item policy is worth copying: carrying and storing are allowed; placing, equipping, using and interacting are blocked.

What went badly there:

- An unsatisfiable quest kept the Renaissance, and so every dimension, locked. An admin command was the fix (`CHANGELOG.md`).
- An audit found seven hard progression stops, including a circular dungeon gate and unobtainable quest items (`CHANGELOG.md`).
- An AStages command format change broke stage grants (`CHANGELOG.md`).
- A ModernFix crash with AStages is recorded in `playerchangelog.md`.
- Locked hidden ores broke torch placement (comments in `aoa_astages_00_register_stages.js`).

Lesson: an audit that every Age can be reached is part of the work, and so is a documented admin unlock.

---

# Part B: tools for hard locks on NeoForge 1.21.1

## Comparison

| | History Stages | ProgressiveStages | AStages | StageLock | KubeJS alone |
|---|---|---|---|---|---|
| Latest 1.21.1 | 6.2.0, 2026-11-21 | 3.2.0, 2026-10-31 | 2.5.3, 2026-09-09 | 0.1.4, 2026-11-16 | 2101.7.2 (ours) |
| Downloads | ~61 k CF | ~21.5 k CF | ~610 k CF | 445 | n/a |
| Server-wide stages | **Yes, its main mode** | Yes, `scope="server"` | Yes, server stages | Yes, global scope | Write it yourself |
| Craft | All recipe lookups | Yes, player based | Vanilla stations only | Vanilla stations; furnace by owner | Remove recipe |
| Use, place, pick up | Yes | Yes | Yes | Yes | Yes, by event |
| Block interaction | Yes | Yes | Yes | Yes | Yes |
| Dimension | Yes | Yes | Yes | Yes | Through a native event |
| Mob spawn | Yes (global only) | Yes | Yes | Yes | Yes |
| Enchantments | Yes, with level | Yes, with level | Yes | Yes | By hand |
| Spells | No | No | Effects only | No | Native Ars events |
| Create mechanical crafter | **Blocked** | Not covered | Not covered | Open, or shut for good | Blocked if recipe removed |
| Deployer (fake player) | Mostly blocked | Likely checked [unverified] | **Exempt** | Fixed config list | Your choice |
| EMI / JEI | Padlock, or hide | Integrated; past bugs | Show or hide | Padlock, or hide | Tooltip only |
| `/reload` to unlock | No | No [unverified] | No [unverified] | No [unverified] | **Yes for recipes** |
| Late joiner | Synced at login | Synced at login | Synced [unverified] | Synced [unverified] | Write it yourself |

Sources: `bodies/*.md` and `bodies/*.versions.txt` (Modrinth API), cfwidget for CurseForge, and the code cited below.

## History Stages 6.2.0: the purpose-built "server eras" mod

[Source](https://github.com/Flix100000/History-Stages), [docs](https://historystages.github.io). It requires Lootr, which we have. Its custom licence allows modpack use.

**What it locks.** Items, tags, whole mods with exceptions, recipes, fluids, dimensions, structures, biomes, zones, plants, mob attack/interaction/spawn, trades, enchantments, potion items and slots (`docs/locking/`).

**Stages are JSON files**, one per stage, in `config/historystages/global/`. This is the documented format:

```json
{
  "display_name": "Age 4",
  "mode": "external",
  "mods": ["create"],
  "mod_exceptions": ["create:andesite_alloy"],
  "dimensions": ["minecraft:the_nether"],
  "items": [
    { "id": "minecraft:elytra", "unlock_actions": ["pickup", "loot"] }
  ]
}
```

`unlock_actions` lists what **stays allowed**; everything else is blocked (`docs/locking/items-and-recipes/unlock-actions.md`). `mode: external` means only a command or script can open the stage (`docs/stage-file/stage-modes.md`).

**Automation**

- A globally locked recipe is filtered out of the recipe manager itself (`RecipeManagerMixin.java`). The docs say this covers "furnace, autocrafter, hopper, mod machines, all of it" (`docs/locking/items-and-recipes/recipes.md`).
- Create's mechanical crafter asks that manager (`RecipeGridHandler.java:146`), so it is blocked. Other Create machines use the same manager or a cache that the mod's reload rebuilds [unverified in game].
- **Gap: lookups by ID.** The mixin does not cover `byKey`. The Ars scribe's table uses `byKeyTyped` (`ScribesTile.java:91`, `PacketSetScribeRecipe.java:45`), so a recipe lock alone may not stop glyph crafting. Lock the glyph **item** too.
- **Outputs only.** Locking an item does not lock recipes that consume it. The editor's "Recipes using this item" helper adds those.
- **Deployers** use a fake player and get no exemption in the handlers. Small gap: `DeployerHandler` can call `item.use()` directly without the usual event.
- **Hoppers and pipes** still move locked items. Pumps and pipes still move locked fluids (`docs/server/mod-compatibility.md`).
- **Placed machines** keep running, except for locked recipes [unverified].
- **MineColonies** support was requested and closed as "won't fix" (issue #123). Teaching a vanilla recipe uses the recipe manager, so it is blocked. Colony datapack recipes, already taught recipes and builder block placement probably bypass it [unverified].

**Viewers.** Locked entries stay visible with a padlock in both JEI and EMI. Hiding is optional. Jade names the required stage (`docs/server/mod-compatibility.md`).

**Unlocking and sync**

- Command: `/history global unlock <stage_id>`, permission level 2 (`docs/server/commands.md`).
- KubeJS: `HistoryStages.unlock('age_4')`, plus the event `HistoryStagesEvents.unlocked` (`docs/server/scripting/kubejs.md`). KubeJS cannot define locks.
- No `/reload`. Since 6.2.0 the default is a targeted reload. The changelog measures a 0.8 to 1.2 s standstill with 121 mods, against 22 to 29 s for a full reload. Our pack may differ.
- Stage data is sent at login, and global stages apply to new players.

**Known problems**

- **Its FTB Quests reward should crash with our version.** FTB Quests 2101.1.41 declares `boolean claim(ServerPlayer, boolean)`. `HistoryStageReward.claim` in 6.2.0 returns `void`, and still did at commit 0ec8a24 (2026-12-08). I compared the bytecode with `javap`; I did not run it. Expect an `AbstractMethodError` on claim. Use a command reward or KubeJS.
- Past crashes with mods we have, reported fixed: Polymorph (#127), Sophisticated Backpacks (#130), Lootr (#124), Copycats (#81), Ars Drygmy farms (#144, only fixed in 6.2.0).
- Mods without items cannot be locked (#92, won't fix).

## AStages 2.5.3

[Source](https://github.com/Alessandro-Casale/AStages). The most used option here, scripted in KubeJS, with player and server stages.

- **Create bypasses it.** Its wiki says the recipe methods "only work for vanilla recipe types". The mixins cover only vanilla stations.
- **Fake players are deliberately exempt** (`EventGuards.java:9`, `ItemServerEvents.java:176`), so deployers ignore the locks.
- It also covers effects, loot, ores, pets, screens, structures and regions.
- Its FTB Quests addon 2.1.0 crashes worlds with FTB Quests 2101.1.37 or newer (issue #321, addon issue #1). We run 2101.1.41.
- Open issues include a smithing table crash (#290) and Curios (#302).
- Licence is all rights reserved.

## ProgressiveStages 3.2.0

Version 3.2.0 is on CurseForge only; Modrinth stops at 3.1.1. Stages are TOML with an in-game and web editor.

- It has the widest lock list, including an **elytra ability lock**, beacons, brewing, screens and structures.
- It hooks FTB's own stage reward and task by mixin, so it avoids the custom reward signature problem.
- Its docs place playerless automation outside enforcement. The vanilla crafter is judged by the **nearest player** (`CrafterBlockMixin`).
- Issues: login and death freezes over 15 s (#75, closed with 3.2.0), heavy lag (#24, closed), locked Create items rendering wrongly (#79, open).

## StageLock 0.1.4

Read because it claims [global stages and owner-aware machines](https://www.curseforge.com/minecraft/mc-mods/stagelock). It is a clean design, but very new.

- Machines without a known owner, such as Create's, follow `contextlessPolicy`. `ALLOW` lets them craft locked recipes. `DENY` tests against an **empty** stage set, so the recipe stays shut even after the Age opens (`RecipeContext.java`, `ServerConfig.java`).
- Fake players get a fixed stage list from config, not the global stages (`StageManager.java:87`, `FakePlayerStages.java`).

Both would be wrong for us. Worth watching, not using.

## GameStages family and small mods

| Mod | State on 1.21.1 NeoForge |
|---|---|
| Game Stages (Darkhax) | No 1.21.1 build found; the newest CurseForge files are for 1.20.x |
| [GameStages for NeoForge](https://www.curseforge.com/minecraft/mc-mods/gamestages-for-neoforge), with ItemStages and RecipeStages ports | Pages exist in search, but I could not read versions, dates or code. **Not assessed** |
| Chapters 1.6 (2026-11-22, MIT) | GameStages style, per player or party. Its own page says mechanical crafters "can still craft" |
| Epoch Stages 1.3.0 (2026-06-23) | Can be global, remaps ores. 218 downloads, marked work in progress. Its only recipe lookup mixin found is the crafting table |
| Restage 1.0.6 (2026-06-25) | Per player |
| Dimensional Lock 1.0.0 (2026-11-05) | Locks any dimension by command. Useful only as a single-purpose fallback |

## KubeJS alone

- It can cancel right click, pickup, placing, breaking, entity interaction and spawns, and can add tooltips.
- There is no dimension event. Use `NativeEvents.onEvent` with `EntityTravelToDimensionEvent`.
- `recipe.stage()` no longer works. It throws "no longer supported by default due to vanilla changes!" (`KubeRecipe.java:474`).
- Recipe changes need `/reload`, which freezes the server at every Age.
- KubeJS stages are per player. A server flag, its sync and the padlocks would all be our code.

Verdict: the right glue, the wrong lock engine.

## FTB Library stage provider

Not a lock tool. `StageProvider` only offers has, add, remove and sync **per player**. FTB Quests uses it for the stage task, the stage reward and the stage barrier block. `ftb-xmod-compat` picks KubeJS stages by default. It has no server-wide scope.

## How each tool would lock our targets

"HS" is History Stages, "PS" is ProgressiveStages, "AS" is AStages. All three lock items and dimensions by ID, so one ID list serves any of them. StageLock would use the same IDs.

### Ars Nouveau

| Target | IDs | Lock |
|---|---|---|
| Glide | `ars_nouveau:glyph_glide`, `ars_nouveau:thread_gliding` | HS/PS/AS item lock; must include **use** so a glyph cannot be learned |
| Flight | `ars_nouveau:ritual_flight`; second recipe `ars_elemental:flight_alt` | Item lock; locking the item covers both recipes in HS |
| Warp | `warp_scroll`, `stable_warp_scroll`, `ritual_warping`, `relay_warp`, `glyph_blink` | Item lock |
| Addon warps | Ars Additions `warp_index`, `stabilized_warp_index`; Ars Controle `warping_spell_prism` | Item lock |

- A warp scroll teleports within one dimension, so a dimension lock never sees it. The item lock must.
- No tool locks a spell once the glyph is known. As a safety net, use KubeJS `NativeEvents` on `com.hollingsworth.arsnouveau.api.event.SpellCastEvent` or `EffectResolveEvent$Pre`. Both can be cancelled.
- Each glyph also has an `enabled` key in its server config, such as `ars_nouveau/glyph_glide.toml`. That is good for a permanent ban, not for an Age.
- AS can restrict effects, which may stop the glide and flight effects themselves [unverified]. HS covers only potion items and brewing.

### Elytra

- HS: lock `minecraft:elytra`, allow `pickup` and `loot`. Equipped items are removed on equipment change.
- PS: item lock, or the `elytra` ability.
- AS: item lock with equip blocked.
- Lock the Ars glide items in the same Age, or the elytra lock has a hole.

### Waystone-like teleports

We have no Waystones mod. The fast travel we do have:

| Source | Lock |
|---|---|
| Create Hypertubes | Item lock on `create_hypertube:hypertube_entrance` |
| Create Stuff 'N Additions jetpacks | Item lock per tier |
| Ender Transmission transmitters and chunk loader | Item lock; mechanical crafting recipes, so only HS stops the crafter |
| EnderStorage | Item lock |
| MineColonies teleport scroll | Item lock with `use` |
| MineColonies "travel" button in the colony | **No stage tool covers it.** Its server config has `minthleveltoteleport` (default 3, range 0 to 5), so a town hall level can act as the gate |

### Nether and End

- HS: `"dimensions": ["minecraft:the_nether"]`. It cancels NeoForge's travel event for real players. Items and mobs can still pass.
- PS: the same, plus a check after travel.
- AS: `AStages.addRestrictionForDimension(id, stage, dimension)`.
- The event fires in `ServerPlayer.changeDimension` ([NeoForge patch](https://github.com/neoforged/NeoForge/blob/1.21.1/patches/net/minecraft/server/level/ServerPlayer.java.patch)). Create trains move passengers with `teleportTo` (`Carriage.java:781`), which should reach that event [unverified].

### Create trains

- Lock `create:track`, `track_station`, `track_signal`, `track_observer`, `railway_casing` and `train_door`, plus Steam 'n' Rails items.
- Trains are assembled in the station screen, so block placing and opening `create:track_station`.
- Track is a sequenced assembly recipe. HS should block it; AS and PS do not cover the machine.

### Aeronautics assembly

- The assembly point is `simulated:physics_assembler`. A plain right click assembles the ship (`PhysicsAssemblerBlock.java:57`). Block recipe, place and interaction.
- **Swivel bearings also assemble structures**, according to the comment in `SimAssembly.java`. They need the same lock for a complete gate.
- To tier instead of block, stage the parts: `simulated:steering_wheel`, `aeronautics:propeller_bearing`, `gyroscopic_propeller_bearing`, `smart_propeller`, `adjustable_burner`, `levitite_blend`, `simulated:portable_engine`.
- `maxBlocksMoved` (128,000) is a server config, not a per-Age value.
- Airships are core identity, so the first simple ship must come early. Stage the better parts.

### Apotheosis world tiers

- Tiers are **per player**. A tier is available when the player has the advancement `apotheosis:progression/<tier>` (`WorldTier.java`).
- Frontier is earned by equipping rarity gear in every slot, so players would pass it without any Age.
- No stage tool locks this. The datapack route is:
  1. Override `data/apotheosis/advancement/progression/*.json` with a trigger that cannot happen.
  2. When an Age opens, run `advancement grant @a only apotheosis:progression/frontier`.
  3. In `PlayerEvents.loggedIn`, grant every tier already open, for late joiners and offline players.
- The Age then sets the maximum, and each player still chooses a tier. That suits an owner who dislikes hard combat.

## Recommendation

**Use History Stages 6.2.0, global stages only, all in `external` mode.** It is the only tool examined that is server-wide by design, stops Create machines at the recipe level, shows padlocks in EMI, and unlocks without `/reload`.

Division of work:

| Job | Owner |
|---|---|
| Points, donations, path diversity | FTB Quests and KubeJS |
| Opening an Age | KubeJS, calling `HistoryStages.unlock('age_n')` once |
| Item, recipe, block and dimension locks | History Stages JSON |
| Apotheosis tiers, login catch-up, Ars safety net | KubeJS and datapack |
| Emergency unlock | `/history global unlock age_n` |

Rules to adopt:

1. **Do not use the History Stages reward type in FTB Quests.** If a quest must open an Age, use a command reward with `permission_level` 2.
2. Allow `pickup` and `loot` on locked items, so early finds are kept and not lost.
3. Lock by recipe and placing. Avoid locking materials that early recipes consume.
4. Never lock a whole mod without an exception list that is tested from a fresh world.
5. Every lock needs a written way to open it. Check all Ages for circular requirements before launch.

**Fallback:** ProgressiveStages with server scope, if History Stages fails the tests. Add KubeJS recipe removal for Create recipes and accept a `/reload` per Age. AStages comes third, because both deployers and Create machines bypass it.

**Main risk:** History Stages is young, changes quickly, and is far less used than AStages. Pin the version.

### Tests before adopting it

1. Start the pack with it: Polymorph, Lootr, Sophisticated Backpacks, Copycats, LootJS.
2. Mechanical crafter, basin and sequenced assembly on a locked recipe, before and after the unlock.
3. Deployer placing and using a locked item.
4. Scribe's table with a locked glyph, then try to learn the glyph.
5. MineColonies crafter with a locked recipe; builder with a locked block in the blueprint.
6. Train with a passenger through a locked Nether portal.
7. Measure the freeze at unlock with the full pack and several players online.
8. Join with a new player after two Ages are open. Check padlocks, dimensions and Apotheosis tiers.
9. Swivel bearing assembly while the physics assembler is locked.

## Not verified

- No behaviour was tested in game. Automation results come from reading code.
- The GameStages, ItemStages and RecipeStages ports for NeoForge could not be inspected.
- The MineColonies config key was read in code (`ServerConfiguration.java:85`); whether it covers every colony teleport path was not checked.
