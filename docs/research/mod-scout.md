# Mod scout: which mods (or ideas) help Shared Ages

Researched 2026-12-12. No jar was downloaded or run.

Sources:
- Modrinth API: `/v2/project/<slug>` and `/v2/project/<slug>/version?loaders=["neoforge"]&game_versions=["1.21.1"]`.
- CurseForge numbers come from `api.cfwidget.com` (only for mods that are not on Modrinth).
- Source code and issues on GitHub, where noted.
- The research reports in this folder.

Download counts are Modrinth totals unless marked CF. Anything not read in a file or API answer is marked **[unverified]**.

Pack baseline: Create 6.0.10, Sable 2.0.6, Aeronautics 1.3.3, FTB Quests/Library 2101.1.41, KubeJS 2101.7.2, History Stages 6.2.0, MineColonies 1.1.1445 snapshot, Farmer's Delight 1.3.4, Dragons Plus 1.11.9.

## Short version

- Few mods are worth adding. Most of what Shared Ages needs is already possible with FTB Quests, KubeJS and History Stages, plus data that mods we already have ship.
- **The two biggest finds:**
  - **ExtraQuests** adds *server-wide* progress to any FTB Quests task, with a minimum contribution per player. It also adds rotating daily and weekly quest pools.
  - **MineColonies already ships advancement triggers** for colony population and hut levels. This makes the settlement path measurable with no new mod.
- Almost every content candidate overlaps with something we have, adds combat, or adds early flight or teleport.

---

## Recommended additions (ranked)

| # | Mod (slug) | What it gives Shared Ages | Version (date) | Deps | Side | Risk | Cost |
|---|---|---|---|---|---|---|---|
| 1 | **FTB Filter System** (CF `ftb-filter-system`, CF id 943925) | `smart_filter` item tasks: "any of these" goals, such as any fish, any Create casing, or any of three foods. ATM10 uses it in ~400 quests (`atm10.md` §6). Without it, every either/or goal needs a custom tag or `one_completed` tricks | 21.1.5 (2026-11-19, release) | FTB Library [unverified, FTB standard] | both | Low. FTB's own mod; 46.2 M downloads (CF) | Tiny |
| 2 | **ExtraQuests** (`extraquests`) + **ExtraLib** (`extralib`) | (a) a per-task `shared` switch: progress counts server-wide, with `minimum_contribution` per player (read in `TaskSettings.java`, `TaskProgress.java`). Example: "the server crafts 2,000 brass", live in the book. (b) Daily and weekly quest schedules with rotating pools: a bounty board inside the book. (c) Key-value tasks and rewards that a script or command can set | 2.0.3 (2026-12-06); ExtraLib 3.3.1 (2026-10-27) | ExtraLib (required) | both (ExtraLib server) | **Medium.** Mixins into FTB Quests task classes. Built against an FTB Quests CF file id (9298629) that I could not map to 2101.1.41 [unverified]. 148 k downloads; 8 issues, all closed. **Design trap:** a shared task completes for *every* team at once, so a quest with `ages_points` tags would pay once per team. Pay shared goals through the ledger, or leave them without point tags | Small |
| 3 | **Create: Central Kitchen** (`create-central-kitchen`) | Automates Farmer's Delight cooking (cooking pot, cutting board, feasts) with Create. Links tech and settlement: one factory feeds the colony and food donations. Gives "automated meal" quests a real path | 2.6.2b (2026-10-09) | Create, Create Dragons Plus (both in pack) | both | Low. Its `gradle.properties` targets Create `[6.0.10,)` and Dragons Plus `[1.11.9,)`, exactly ours. It overlaps Slice & Dice on cutting boards; check duplicate recipes in EMI (issue #95, "redundant cutting board recipes", closed) | Small–medium (items, recipes) |
| 4 | **Tide** (`tide`) | Non-combat adventure content: 100+ fish by biome, depth and dimension, and a fishing journal. Fits "make danger elective" (`ideation-astra.md`). Quests: "catch 8 different fish" (with FFS), "a fish from the Nether", fish as donations | 2.1.1 (2026-08-03) | Cloth Config (in pack) | both | Low–medium. Changes fishing loot. Effect on the MineColonies fisherman [unverified]; an issue search for "minecolonies" found nothing. 1.7 M downloads | Medium (textures, items) |
| 5 | **Mc2Discord** (`mc2discord`) | Relays chat and server messages to Discord. Age-up announcements and "the server still needs X" reach friends who are offline, which is what brings people back on a small server | 4.4.2 (2026-12-12) | none | server only | Low. Whether it relays KubeJS `tellraw`/broadcast lines is [unverified]; it may only relay chat, so test. Needs a bot token from the owner | None for clients |

Not recommended for the pack itself, but for the person writing scripts: **ProbeJS** (`probejs` 8.0.3, 2026-06-22, needs KubeJS, 833 k downloads). It generates typings and autocomplete for KubeJS in VS Code. Use it in a dev instance only and do not ship it.

---

## Maybe (worth a playtest)

| Mod (slug) | Why it might help | Version (date) | Notes / risk |
|---|---|---|---|
| **More Quest Types** (`more-quest-types`) | Break Block, Interact Entity, Hold Item and Timer tasks. A **`K` key opens the quest for the hovered item**, which is good for readability. A command can generate a chapter from a mod's advancements | 1.4.1 (2026-10-24) | 13.9 k downloads. Says "updated for FTB Quests 2101.1.37"; 2101.1.41 not stated. No deps |
| **EMI QoL Tweaks** (`emi-qol-tweaks`) | Closing a recipe opened from the quest book returns to the book. Bookmark items from inside the book | 1.0 (2026-09-01) | Client only, one release, 22 k downloads |
| **Certain Questing Additions** (`certain-questing-additions`) | Animations and small UI QoL for FTB Quests | 1.2.1.1 (2026-12-10) | Client only, needs Architectury (in pack), 2.1 M downloads. Cosmetic |
| **FTB Quests Optimizer** (`ftb-quests-optimizer`) | Debounced inventory checks and faster turn-ins. Server TPS with many item tasks | 3.2.0 (2026-02-08) | Server-side mixins into FTB Quests. Last build predates 2101.1.41 [unverified compat]. Add only if quest checks show up in `spark` |
| **Museum Curator** (`museum-curator`) | A checklist of every item, **"global and shared across all players"** (its page). Crouch-use on chests or item frames ticks items off. A natural server museum | 1.4.3 (2025-04-21) | 6.9 k downloads, unmaintained since April 2025. FTB Quests cannot see its state; a KubeJS bridge to its saved data is [unverified]. With 190 mods the list is huge |
| **Little Joys** (`little-joys`) | Dig spots, fishing spots, fallen stars, gold rushes. Low-combat things to find outdoors | 21.1.19 (2026-12-04) | Needs Balm (in pack). Hard to turn into quest tasks, so it is flavour rather than progress |
| **Create Cosmonautics** (`create-cosmonatics`) | Rockets built **with Aeronautics/Sable**, a space dimension, asteroids and the Moon. A spectacular final Age for the tech path, and it keeps "vehicles first" | 26.12.310 (2026-12-10) | **High risk.** Requires Sable `[2.0.3,)` (ours 2.0.6) and Aeronautics. 72 open issues, including block-entity data loss on dimension transfer (#191, #172), FPS loss from the star field (#157), a duplicate `dimensional_sable` jar-in-jar (#194) and "Lack of activity on repo" (#200). 148 k downloads. Only for a late update, after a long test |
| **Pathfinding Edition for MineColonies** (`pathfinding-edition-for-minecolonies`) | Better citizen pathing, so fewer stuck workers and a smoother settlement path | 1.0.6-BETA-1.1 (2026-11-30) | Beta, 63 versions in a short time, mixins into MineColonies. We run a MineColonies *snapshot*; test both together |
| **Compatibility addon for MineColonies** (CF `minecolonies-compatibility`) | Teaches colonies other mods' crops and items, which ATM10 also recommends (`atm10.md` §8, item 9) | 3.62 (2026-12-06, beta) | 3.2 M downloads (CF). What it covers for *our* mods [unverified] |
| **Create Factory Logistics** (`create_factory_logistics`) | Fluids in jars through Create 6 package logistics. Gives the logistics Age more depth | 1.6.1 (2026-10-05, beta) | 607 k downloads. Not needed for progression |
| **Ponder-KJS** (`ponder-kjs`) | Custom Ponder scenes for Age-specific machines or the hand-in flow | 2.4.0 (2026-01-09) | Client only; work to write scenes |
| **dimworldborder** (`dimworldborder`) | Per-dimension world borders, *only* if the Age-border idea below is adopted | 1.1.1 (2026-07-27) | Server only, 61 k downloads |

---

## Rejected

**Plumbing**
- **FTB Essentials** (CF, 2101.1.10): `/home`, `/rtp`, `/back` undercut trains and airships. ATM10 lesson (`atm10.md` §8 Avoid 3).
- **FTB Ranks**: a permission system, no progression use. Not found under the CF slug tried.
- **AStages FTB Quests bridge**, **ProgressiveStages**, **Chapters**: we already use History Stages. The AStages bridge crashes with FTB Quests ≥2101.1.37 (`gated-adventure-and-stages.md`).
- **ColonyRank** (`colonyrank` 2.0.1): ranks colonies *against each other* (competitive), and gives commands and Discord output only, nothing for FTB Quests. The MineColonies advancements below do the job better.
- **Open Quests API** (beta library, 2.3 k downloads): nothing uses it.
- **MoreJS** (2025-10-13): trade, enchant and structure events are nice, but nothing needed now; native KubeJS events cover the rest.
- **KubeJS Additions** (6.0.0): no specific need.
- **Chunky Border** (last build 2024-06): vanilla `/worldborder` is enough.
- **Starter Kit**: needs Collective; an FTB Quests "Start here" reward does the same.
- **sdlink**: needs CraterLib; Mc2Discord needs nothing.
- **Better Advancements / Advancement Plaques**: cosmetic, and the advancement screen is not our UI.
- **KubeJS addons for Ars Nouveau or MineColonies**: none exists on Modrinth for NeoForge 1.21.1 (searched).

**Shared-goal content**
- **Bountiful** (8.0.0-beta.2, beta since 2026-04): reward decrees lean towards an economy, and ExtraQuests rotation does the job inside the book.
- **Village Bounties** (4.7 k downloads): mostly kill bounties.
- **Map Atlases**: Xaero's maps already cover maps.
- **Antique Atlas 4** and its Create train-network addon: Fabric, needs Connector and Surveyor.
- **Atlasbound**: beta, 294 downloads.
- **Artifacts**: the helium flamingo (air swimming) and cloud in a bottle give early movement or flight, and mimics add combat. Every relic would need a lock.
- **Better Archeology**: yet more structures on a heavy worldgen stack (IDAS, D&T, WDA, CTOV, Structures Arise), plus Resourceful Config.
- **Sweety Archaeology**: small (79 k downloads); vanilla archaeology already gives quest targets.

**Path depth**
- **Create: New Age**: overlaps Crafts & Additions plus Power Grid (both in pack).
- **Diesel Generators**: overlaps Create Liquid Fuel.
- **Create Big Cannons**: combat.
- **Ethium**: tiny, no source link.
- **Northstar Redux**: beta, with its own rocket system next to Aeronautics.
- **Stellaris**: not Create-based, plus Architectury extras.
- **Create: Garnished**: more food items for little progression value; Central Kitchen is the better food pick.
- **Twilight Forest** (CF 4.8.3345): a boss-gated combat chain, heavy.
- **The Undergarden** (beta): combat dimension.
- **The Aether**: cloud parachutes, valkyrie gear and moas break "flight late"; needs owo-lib.
- **Deeper and Darker**: no NeoForge 1.21.1 build under that slug.
- **Immersive Gateways**: a teleport network found in the world, so early teleport.
- **Serene Seasons** (beta): seasons punish colony and Create farms, so the settlement path gets frustration, not depth.
- **MineColonies Caravans** (542 downloads): villager trading, an economy loop.
- **XaeroColonies**: one release, 1.1 k downloads.
- **MineColonies Build Mode**: owner flight and creative supply break progression.

**Out of scope but noted:** `ftbchunksaerospace` (1.0.1) and `aeroclaims` (0.9.5 beta) protect Sable ships inside FTB claims. They are not progression; check them separately if griefing or accidental ship damage becomes a topic.

---

## Ideas that need no new mod

1. **MineColonies advancements as settlement tasks (verified).** MineColonies 1.21 ships the triggers `minecolonies:colony_population` (`population_count`) and `minecolonies:complete_build_request` (`hut_name`, `level`). It also has `deep_mine`, `max_fields`, `army_population`, `building_add_recipe`, `place_supply` and more, plus ready advancements: population 5/10/25/50/75 and town hall 1 and 5 (`src/datagen/generated/.../advancement/`).
   - Use FTB `advancement` tasks.
   - For other thresholds, add our own advancements in `kubejs/data/shared_ages/advancement/` with these triggers, e.g. "a level-3 Warehouse" or "15 citizens".
   - Catch: `AdvancementUtils.TriggerAdvancementPlayersForColony` awards only **online colony managers** (owner and officers). Make settlement friends officers, or accept that the owner's team completes these.
2. **A public-works board.** Rotate 3–5 small jobs per day, drawn from missing donations and unclaimed quests: pies, a charted biome, 64 brass. ExtraQuests rotation can do it; KubeJS plus pinned quests can too. This gives casuals and late joiners a clear task every login (`ideation-astra.md` "Let newcomers start today").
3. **Server-wide counters in the book.** Vault Hunters' `team_tasks.json` (`gated-adventure-and-stages.md` §3) has huge team counters. Translated to us:
   - "The server smelts 5,000 ore"
   - "travels 100 km by train" (a vanilla/Create stat)
   - "assembles 25 airships" (`simulated:interact_with_assembler` stat, `atm10-aeronautics.md` §5)

   These run either as ExtraQuests shared tasks, or as a ledger counter that KubeJS sums from per-player stats.
4. **A museum hall at spawn.** One "Museum" chapter of non-consuming item tasks, such as one fish of each family, each dungeon relic or each biome's wood. The first bringer pays points to the ledger, and players place the item in a frame in a shared building. This needs no Museum Curator. It combines the relic idea (`adventure-1211.md` §7) with "the travelling museum" (`ideation-astra.md`).
5. **Age-sized world border [idea, untested].** Grow `/worldborder` per Age, e.g. 2k, 4k, 8k, then open. It makes exploration a shared frontier and makes airships matter for reaching the edge. **Risk [unverified]:** Sable may keep sub-levels at far-away coordinates in the same dimension, as VS2's shipyard does; a border could break ships. Test with one ship before deciding. Pre-generate with Chunky (in pack).
6. **Repeat what earlier reports found:**
   - Apotheosis world tier set by the Age (`atm10.md` §8).
   - One key Create component per tech Age, with recipes "moved, not deleted" (`create-pack.md` §8, `ftb.md` A6).
   - Aeronautics advancements as real vehicle milestones (`atm10-aeronautics.md` §8).
   - Relic donations through LootJS (`adventure-1211.md` §7).

## Not verified

- No mod was run together with this pack.
- ExtraQuests and FFS compatibility with FTB Quests 2101.1.41 was not confirmed from version metadata.
- Mc2Discord relay of script broadcasts, Tide with the MineColonies fisherman, and Sable with world borders are all untested.
- CurseForge dependency lists were not read (cfwidget gives no deps).
