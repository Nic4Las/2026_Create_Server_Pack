# Create-centric packs: how progression is gated

Researched 2026-12-12 from real pack files. Nothing was launched.

## 0. Which packs, and why

| Role | Pack | Version | Files used |
| --- | --- | --- | --- |
| **Main pick (gating quality)** | **CABIN** (Create: Above & Beyond In Newer), 399k downloads ([cfwidget](https://api.cfwidget.com/932741)) | Forge 1.20.1, Create 6.0.8, v2.1.9 | [repo](https://github.com/ThePansmith/CABIN) at commit `3a49c6e` |
| Reference | **Create: Above and Beyond** (A&B) | 1.16.5 | [repo](https://github.com/simibubi/Above-and-Beyond) at `f551e98` |
| **Closest to our mod list** | **Create Chronicles: The Endventure** 2.0.0, 900k downloads ([cfwidget](https://api.cfwidget.com/minecraft/modpacks/create-chronicles-the-endventure)) | **NeoForge 1.21.1**, with Aeronautics, Apotheosis, Waystones | [zip](https://mediafilez.forgecdn.net/files/8114/127/Create%20Chronicles-%20The%20Endventure-2.0.0.zip) |
| Only found pack that *recipe-gates* Aeronautics | **Create: Precision Progression** 0.4.5. Tiny: 196 downloads, author says "only 2/4 Stages are done" ([Modrinth](https://api.modrinth.com/v2/project/create-precision-progression)) | NeoForge 1.21.1 | [mrpack](https://cdn.modrinth.com/data/myjZfwFg/versions/oYqpgD7V/Create-%20Precision%20Progression.mrpack) |

No popular 1.21.1 pack I checked has CABIN-quality Create gating, so the main pick is 1.20.1.
Checked and rejected as references: Create Ultimate Selection 2 12.0.0 (517 quests, 349 bytes of
KubeJS) and Create Aeronautics: Skybound 5.0.0 (482 quests; scripts are only ponders). Both are guided,
not gated. "All of Aeronautics" claims real tiers, but is
[launcher-only](https://millida.net/en/modpacks/aeronautics), so its files could not be read.

Path prefixes below: `CABIN:`, `AB:`, `END:` (Endventure `overrides/`), `PP:` (Precision Progression
`overrides/`). `chapters.js` means `CABIN:kubejs/server_scripts/recipes/chapters.js`.

**Licence:** CABIN is "All Rights Reserved" (`CABIN:LICENSE.md`). Borrow the pattern; write our own
code and art.

## 1. Structure

### CABIN / A&B: one component per tier

Every tier has the same shape (`chapters.js`):

1. A **mechanism**, made by sequenced assembly on top of the previous mechanism.
2. A **machine block**: casing surrounded by 8 mechanisms (`donutCraft`).
3. The machine block plus one cheap item gives a whole **cluster** of real machines.

| Chapter | Mechanism (built on) | Machine block | What it makes craftable |
| --- | --- | --- | --- |
| 1 | Kinetic (wooden slab, andesite alloy, saw) | Andesite | press, mixer, fan, drill, saw, deployer, harvester, plough, roller, portable storage interface, andesite funnel (124-143) |
| 1A bonus | Sealed (kinetic + rubber) | Copper | spout, item drain, hose pulley, smart pipe, backtank, fluid interface (225-234) |
| 1B bonus | Reinforced (kinetic + obsidian) | Gold | **trains**: controls, station, signal, schedule, observer (271-275) |
| 2 | Precision (kinetic + 2 electron tubes) | Brass | crafter, arm, sequenced gearshift, rotation controller, **steam engine**, elevator, brass funnel/tunnel (419-432) |
| 2A bonus | Infernal (precision + soul + lava) | Zinc | Thermal devices, megatorch (500-505) |
| 2B bonus | Logistic (precision + haste potion + pulp) | Lead | Create 6 logistics: packager, frogport, requester, factory gauge (585-589); CC computers |
| 3 | Inductive (precision + radiant coils) | Invar | Thermal (electric) tier |
| 3A bonus | Abstruse (inductive + enderium) | Enderium | **Ender Storage**, AE2 quantum ring (739-743) |
| 4 / 4A | Calculation (two alternative routes) | Fluix | AE2 (979-990) |
| 5 | Data centre | none | Moon rocket (1295) |

Main chain: 1 -> 2 -> 3 -> 4 -> 5. The bonus branches are dead ends by design: the quest text says
Sealed Mechanisms "are an ingredient to nothing else" (`CABIN:kubejs/assets/ftbquests/lang/en_us.json`,
quest `342BB6EF80EBFDCA`). You want trains or teleport storage, so you choose that branch.

**Chapter gating in the book.** `overview.snbt` is the hub: milestone -> checkmark "Chapter N" ->
chapter start quest with `hide_until_deps_complete: true`. The chapter becomes visible only after the
tick. Milestones ("Andesite Machinery") depend on the mechanism quest, and their task is the
statistic `minecraft:play_time` with value 1. That is a trick: the quest completes itself once its
dependencies are done.

**The book gates nothing in the game.** Quest "Completely Optional": "Completing Quests is not
required to progress through the game."

**Pacing.** Kinetic, Sealed and Reinforced mechanisms have hand recipes (`chapters.js` 96, 214, 261),
so the first machines come quickly and automation is encouraged, not forced. Precision and later
are sequenced assembly only (403-413). One player summary: "nothing is hard-locked"
([r/feedthebeast](https://reddit.com/r/feedthebeast/comments/111249l/_/j8ck2uv)).

**A&B vs CABIN.** Same design; CABIN keeps the chapters and adds the Gold (trains) and Lead
(logistics) branches for newer Create (`CABIN:README.md`). A&B has 454 quests, CABIN 486 (my count of
the snbt). A&B's End-tier branch also sold Portality portals next to Ender Storage
(`AB:kubejs/server_scripts/recipes.js` 2202-2204).

### Endventure: free play plus one big goal

Almost all recipes stay normal (the author says 95%,
[r/CreateMod](https://reddit.com/r/CreateMod/comments/1le2vm9/_/myg7kqx)). One real lock: the **End needs 12
custom eyes**.

- Each eye = 3 fragments + an ender eye (`END:kubejs/server_scripts/main.js`, top).
- 5 of 12 eyes (15 fragments) are bought with **contract tokens**: Infernal (basic), Black and
  Corrupted (medium), Oblivion and Spy (advanced). Files:
  `END:kubejs/data/the_endventure/recipe/market/contract_*`.
- Tokens come from chapter `order_of_engineers`: 48 tasks that **consume items**, 256 of each
  (e.g. 256 belts, 256 grilled salmon, 256 `aeronautics:white_envelope`). Automation does the work.
- The other seven eyes come mainly from boss fights (`adventure_progression.snbt`, 19 kill tasks).

So the gate needs **both** factory output and adventure. This is the closest real example of our
"path diversity" rule.

### Precision Progression: ages named by mechanism

Stages Andesite, Brass, Steel, Endgame, each with one key part: `simulated:gyroscopic_mechanism`
(renamed "Andesite Mechanism"), `create:precision_mechanism`, `tfmg:steel_mechanism`,
`create_things_and_misc:vibration_mechanism` (`PP:config/questlog/chapters/stage*.json`,
`endgame.json`). The quest book is empty apart from a test page, so only the recipes are useful.

## 2. Locking mechanisms, with snippets

**A. Replace the recipe through one helper** (`CABIN:kubejs/server_scripts/_helper.js` 53-82). The helper
removes *every* recipe for the output first:

```js
event.remove({ output: outputIngredient })
// with a second item: create:item_application; without: stonecutting
```

Then each gate is one line: `andesiteMachine(event, Item.of("create:mechanical_mixer", 1), "create:whisk")`.

**B. Nuke list** (`CABIN:kubejs/startup_scripts/nukeLists/item.js`, applied in
`server_scripts/nukelists.js`): removes recipes that make or use the item, *and its tags*. The tags
matter: otherwise a removed metal still works through `#c:ingots/...`.

**C. Swap one input** (`PP:kubejs/server_scripts/changes/`). Much lighter than CABIN:

```js
event.replaceInput({ id: 'create:crafting/kinetics/mechanical_mixer'},
  'create:cogwheel', 'simulated:gyroscopic_mechanism')
```

**D. Dimension lock by ingredients** (`END:`): End Remastered, with its loot and recipes disabled, and
custom eyes as the only source (`config/EndRemastered-NeoForge/endrem.json`,
`config/paxi/datapacks/enrem_remove_loot_recipes.zip`).

**E. Apotheosis world-tier lock by datapack** (`END:kubejs/data/apotheosis/advancement/progression/`).
`frontier`, `ascent` and `summit` are disabled with `"conditions":[{"type":"neoforge:false"}]`;
`pinnacle` gets the trigger `minecraft:impossible`. The dragon quest then grants it with two
auto-claimed rewards: advancement `apotheosis:progression/pinnacle`, and command
`/apoth set_world_tier @s pinnacle` (`adventure_progression.snbt`, quest `3052F9967211F448`).

**F. Loot.** CABIN sets only the loot needed for its ore chain (`loot.js`). PP strips a bypass item from
every table: `.addTableModifier(/.*/).removeLoot('create_dragons_plus:blaze_upgrade_smithing_template')`.

**G. No stage mods found.** CABIN's only stage is `starting_items`, used to hand out the quest book once
(`CABIN:kubejs/server_scripts/startingitems.js`).

**H. A lock that only looks active.** `CABIN:config/quark-common.toml` contains
`"Enable Dimension Locked Elytra" = true`, allowed only in the End. But the parent module is off
(line 1670: `"Game Nerfs" = false`), so it should do nothing. Check parent switches before we trust
a Quark setting.

## 3. Unlocking, and whose progress counts

- CABIN/A&B: **whoever holds the component**. World state is simply the items and machines that exist.
  On a shared server this already behaves like group progress: one factory supplies all.
- Quest rewards are small item gifts. CABIN has only 3 command rewards: two open a ponder scene and
  one posts a guide link. `default_reward_team: true`.
- Endventure: `default_reward_team: false`, and the pinnacle command uses `@s` (one player).
- None of these packs has a server-wide stage, points, contributor counts or scaling. That part of
  Shared Ages must be our own work.

## 4. Quest-book features

| | CABIN | A&B | Endventure |
| --- | --- | --- | --- |
| Chapters / quests | 13 / 486 | 13 / 454 | 23 / 951 |
| Tasks | 467 item, 164 checkmark, 13 stat, 6 dimension, 4 kill | 466 item, 153 checkmark, 11 stat, 4 kill | 1006 item, 48 consuming item, 55 checkmark, 26 advancement, 23 kill |
| Unusual | 132 repeatable quests, mostly Shipments shop | 124 custom rewards in Shipments; a `reset` tag resets a quest (`AB:.../quests.js`) | `progression_mode: "linear"` default, `flexible` in many chapters |

- CABIN's chapter quests form a **flowchart of the production line** ("Contraption 1 ... 8"). Most steps
  have an item task plus a checkmark: "I have one" is separate from "I automated it".
- Tooltips on each mechanism name its chapter
  (`CABIN:kubejs/client_scripts/tooltips.js`: "Chapter 2", "Chapter 1B").
- Incomplete items and dead parts are hidden from the recipe viewer (`client_scripts/bulkhide.js`).
- A shop gives slow players a way round a step: crops or logs -> coins -> resources (market, shipments).

## 5. What happens to mods we also have

### Create itself

**Free from the start in CABIN.** I found no override in the server scripts for: water wheel, windmill
bearing, mechanical bearing, millstone, basin, depot, chute, gearbox, cart assembler, rope pulley,
blaze burner, schematicannon, fluid tank, pump, track, chain conveyor, redstone link, extendo grip,
potato cannon. "Free" means default recipe: some still need a gated ingredient such as brass,
andesite alloy or a precision mechanism.

**Changed base parts:**

- Andesite alloy: all default routes removed, replaced by andesite + algal brick (`chapters.js`
  58-83). This is the first automation puzzle, and hits everything.
- Belts need cured rubber (194-199).
- Precision mechanism: 1 loop and no random failure, on a kinetic mechanism (403-413). It is
  *easier* to finish than default Create's, but sits deeper. [default recipe unverified]
- Sturdy sheet removed; reinforced mechanisms replace it (244-245).
- Casings are easier: 2 per craft (`key_mods/create.js`). Crushing wheels are cheap: cobblestone and
  sticks (626-636).

The pattern: make the *gate* interesting, and make everything around it cheaper.

**Trains** are an optional mid-early branch (1B). The quest text calls them "a super useful option ...
especially with how cheap they are". Steam 'n' Rails parts go behind the same Gold Machine (277-285).

### Create addons

CABIN's answer to addon conflicts is **one small file per addon**, active only if the mod is present:
`if (Platform.isLoaded("createaddition")) {...}` in `CABIN:kubejs/server_scripts/server_compatability/`.
Its policy, from `FAQ.md`: other added mods "may break progression".

| Addon | CABIN | Precision Progression (1.21.1) | Endventure |
| --- | --- | --- | --- |
| **Enchantment Industry** | Disenchanter and printer need a Zinc Machine (2A) | Blaze enchanter/forger need a precision mechanism | Present; grinding recipes added |
| **Crafts & Additions** | Rolling mill: Andesite. Tesla coil, accumulator: Brass. **Electric motor: Invar (3). Alternator: Enderium (3A).** Duplicate electrum unified | Motor and alternator recipes removed | Charging recipes added |
| **Ore Excavation** | Sample drill: Brass. Drilling machine: 5x5 with Brass/Copper machines. Drill heads: Zinc -> Invar -> Enderium; yields rebalanced | Drilling machine includes netherite; addon "ultimate drill" at endgame | Not in mod list |
| **Connected** | Pulse generator re-recipe'd; control chip recipe removed | Not changed | Not gated |
| **Encased** | Every casing variant is upgraded *from* the gated base machine | Andesite sheets unified | n/a |
| **Hypertubes** | Entrance needs a Brass Machine | Not gated | Not gated |
| **Extra Gauges** | Precision mechanism input -> factory gauge (so 2B) | n/a | n/a |
| **Railways Navigator** | Gold Machine (1B) | Not gated | n/a |
| **CC: Tweaked** | Computers: Lead (2B); turtles upgrade from them | Sequenced assembly; advanced needs steel | n/a |

### Aeronautics

- **CABIN:** none. It is a 1.20.1 pack; a request is open, but the comments say it is not really
  possible ([#440](https://github.com/ThePansmith/CABIN/issues/440)).
- **Precision Progression gates it at its *third* tier** (`PP:.../changes/steel_age.js`):
  `simulated:physics_assembler` needs a heavy machinery casing and a magnet;
  `aeronautics:propeller_bearing` needs a steel mechanism; the gyroscopic bearing upgrades from the
  normal one; `simulated:swivel_bearing` needs a physics assembler. Levitite is moved to a chemical vat.
- **Endventure leaves it free** (no Aeronautics recipe changes in its scripts) and
  uses 256 envelopes as a delivery contract.
- **Default recipes in our exact jar** (`create-aeronautics-bundled-1.21.1-1.3.3.jar`, read from
  its `data/*/recipe/`):

| Default needs | Items |
| --- | --- |
| Andesite tier only | physics assembler, adjustable burner, wooden/andesite propellers, steering wheel, altitude and velocity sensor, torsion spring, wheel mount |
| Brass casing | propeller bearing, gyroscopic bearing, smart propeller, throttle lever, gimbal sensor, docking connector, linked receivers |
| Precision mechanism | navigation table, linked typewriter, plunger launcher |
| End material | levitite blend (4 end stone powder + zinc) |

So the mod already has a good ladder: **balloons at andesite, powered propellers at brass, levitite
after the End** [the gameplay reading is inferred from recipes]. We can keep "Aeronautics is never
locked" and still get a natural curve without changing anything.

### Flight, teleport, storage

- **Ender Storage:** CABIN and A&B both put it in bonus 3A, after the Thermal tier
  (`chapters.js` 739-740; `AB:recipes.js` 2202-2203). The quest sells it as a reward: "The power of
  instant transportation is in your hands at last."
- **Jetpacks:** Endventure sets `create-stuff-additions.toml` -> `[Jetpack Height Restriction]`:
  andesite 16, copper 18, brass 24, netherite 30. **We have this mod** (v2.1.5a). I did not check that
  these values differ from the default.
- **Waystones-like:** Endventure removes the warp stone recipe (`remove.js`) and sells it for 3 gold
  coins. Distance costs XP, cross-dimension costs 27 levels, inventory button disabled
  (`waystones-common.toml`).
- **Other flight:** CABIN's optional Flight Anchor needs a beacon, a Gold Machine, 2 inductive
  mechanisms and an elytra or jetpack; the flight ring is removed (`balancedflight.js`).
- **Elytra:** no working lock in CABIN (see 2H). In Endventure the End gate delays it.
- **Ars Nouveau** flight/glide/warp: no pack here gates it. Only PP has the mod, and it changes one tuff recipe.

### Apotheosis, MineColonies, dungeon loot

- **Apotheosis** (Endventure): world tiers locked (2E), most Apothic Enchanting shelves and tomes
  removed (`constants.js`, `REMOVE_ITEMS`), boss summoner, potion charms and several sigils removed,
  some utilities moved to the shop. Good fit for an owner who dislikes advanced combat.
- **MineColonies:** in none of these packs.
- **Dungeon loot:** Endventure adds *starter* Create parts to village chests (belts, shafts, andesite
  alloy) and coins by difficulty, not finished machines (`END:kubejs/server_scripts/loot.js`).
- **Sophisticated Storage:** CABIN ties stack upgrades to tier metals (andesite, brass, invar,
  enderium, calculation) and the controller to Enderium (`mods/sophstorage.js`).

## 6. Recipe gates vs hard locks: what players say

Evidence is thin: a few Reddit comments and reviews, no survey, and I found no direct head-to-head.

**For A&B-style recipe gates**

- "the primary things you'll need to automate are used to craft big clusters of Create items, which
  streamlines lots of things *and* makes for satisfying goals"; "pretty tame and freeform beyond the
  primary progression gating" ([r/CreateMod](https://reddit.com/r/CreateMod/comments/1fokgau/_/lotq860)).
- "progression is pretty rigid but the challenges are unique and rewarding"; chapters "not too long so
  that the limitations are not too annoying" ([ModDex](https://moddex.gg/modpack/create-above-and-beyond)).

**Against**

- A +81 comment criticises "arbitrary gating": "Gating one mod's key resource behind another mod's
  machines but leaving how that mod's progression works alone is not an interesting way to design
  packs" ([r/feedthebeast](https://reddit.com/r/feedthebeast/comments/upnf01/_/i8m2pku)). That is mostly
  what PP's input swaps do.
- If digital storage is late, some players "brute force their way to it until they burn out"; the
  same comment praises A&B for late item teleport but says Pretty Pipes made logistics trivial
  ([r/feedthebeast](https://reddit.com/r/feedthebeast/comments/shk1qx/_/hv3egcx)).
- A CABIN reviewer found the Tinkers' step "seemingly haphazard"; their group stopped in chapter 3
  because of real life ([ModDex](https://moddex.gg/modpack/cabin/reviews/1148)). Small groups fade, so
  early chapters must already feel complete.

**Hard stages:** I found descriptions of SevTech's behaviour (items hidden in JEI and thrown from the
inventory, [r/feedthebeast](https://reddit.com/r/feedthebeast/comments/hg8ahr/_/fw3c5qo)), but not enough
opinion to claim players dislike them.

**My reading [inference]:** a recipe gate answers "how do I get this?" with a thing to build; a stage
lock answers with "wait". Shared Ages *needs* some waiting, because it paces the group. So keep hard
locks few, visible, and always paired with something the player can do right now.

## 7. What went badly

1. **Addons bypass the gates.** "Create Encased machines bypass CABIN progression"
   ([#394](https://github.com/ThePansmith/CABIN/issues/394)). With ~30 Create addons this is our biggest risk.
2. **Compat recipe at the wrong tier:** the Factory Logistics bottler is meant for the Lead tier but
   needs an Enderium ingredient ([#407](https://github.com/ThePansmith/CABIN/issues/407), open).
3. **Over-removal leaves dead ends:** tin-based Thermal items uncraftable
   ([#427](https://github.com/ThePansmith/CABIN/issues/427)); Logistic Mechanisms uncraftable
   ([#319](https://github.com/ThePansmith/CABIN/issues/319)).
4. **Plain recipe conflicts block progress:** CC wired modem vs a Chisel block in A&B, fixed in 1.2
   ([#43](https://github.com/simibubi/Above-and-Beyond/issues/43)).
5. **Package and chain-conveyor dupes** in Create 6.0.4 and older skip any material gate
   ([#281](https://github.com/ThePansmith/CABIN/issues/281)).
6. **Unclear loop counts:** players could not see how often a sequenced step repeats
   ([#306](https://github.com/ThePansmith/CABIN/issues/306)).

## 8. Recommendations for Shared Ages

1. **One key component per tech Age, opening a cluster.** Do not lock 200 items; lock 4-6 components.
   Create already has three natural ones: andesite alloy, precision mechanism, sturdy sheet. Prefer these
   to new items.
2. **Hybrid lock [design proposal, untested].** The Age (server state) blocks only the key component and
   the few special items (Ender Storage, ender transmission, Ars warp/flight, dimension entry).
   Everything else follows from recipes. Fewer leaks to find, and locked things still show a recipe.
3. **Free from Age 1:** all rotation, andesite machines, belts, trains and balloon airships. Do not copy
   the algal alloy or rubber belts: those suit a solo expert pack, not our relaxed server.
4. **Suggested tech order:** andesite + balloons + trains -> brass + propellers -> Create logistics
   packages / Enchantment Industry -> electricity / Ore Excavation diamond drill -> ender logistics and
   netherite drill -> levitite.
5. **Use dead-end branches.** "Everyone gets something" works well when trains, fluids or logistics are
   optional side branches that the main line never requires.
6. **Donations from automated goods, as in Endventure**, but not a flat 256: scale to our active players.
   Mix consuming tasks (factory, farm) with exploration items.
7. **Copy the Apotheosis tier lock** (2E). Grant the tier to *all* players when an Age opens, and to late
   joiners at login; `@s` alone would split the group.
8. **Cap jetpack height** in `create-stuff-additions.toml` so airships stay worthwhile.
9. **One compat file per addon**, guarded by `Platform.isLoaded`, using a single helper that removes all
   recipes for an output.
10. **Automated leak check.** For each gated item, list *all* recipes by output, all loot tables and all
    trades, and fail if one route avoids the key component. This would catch problems 1-4 above.
11. **Quest book:** self-completing milestones (`play_time` = 1), separate "have one" and "automated"
    ticks, and the Age name in item tooltips. CABIN hides future chapters; we should *not*, because
    our design says locked content stays visible.

## 9. Limits of this report

- Recipe order is read from scripts. I did not play or load any pack.
- "Not gated" means I found no script change in that pack; a default recipe may still need a gated part.
- Issue titles and text were read from GitHub; not every thread was read in full. Issues #306, #319 and
  #427 are cited from their titles.
- Reddit comments were read through the PullPush archive; scores may be outdated.
