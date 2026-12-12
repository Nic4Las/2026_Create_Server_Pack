# Settlement / Colony path: research for the Age ladder

Scope: MineColonies and its add-ons, Farmer's Delight, bees, villages and trading, building and
deco mods, town storage, FTB Chunks, Comforts. Pack: NeoForge 1.21.1, design in
[../../shared-ages.md](../../shared-ages.md), how-to in [../../building-ages.md](../../building-ages.md).

Sources, in order of trust:
1. **Mod jars** in `build/test-server/mods` (read as zip; class files read with `javap`, nothing run).
   Paths below such as `minecolonies:data/.../x.json` mean "file inside that jar".
2. **Registry dump** `docs/registry/items.tsv` and `advancements.tsv`. Every item and advancement
   id in this report was checked against it (see "Id check" at the end).
3. **Generated server configs** in `build/test-server/config/` (these are mod defaults; the repo
   ships no MineColonies config).
4. **Earlier reports** in `docs/research/`, cited by file and section.
5. **Web**: minecolonies.com wiki, only where stated. Where the wiki and the jar disagree, the jar wins
   (example: the wiki lists the "Academic" research at 1 book, the jar at 128).

Marks: **[unverified]** = not confirmed in jar, dump or config. **[inferred]** = follows from code I
read, but not tested in game.

---

## 0. Short answer

- **The pack's colony mods are deeper than expected.** Besides MineColonies there are three
  integration mods. `coloniescreate` (shown as "Create&colonies") adds 19 Create-powered colony buildings
  (windmill, watermill, cobblestone/andesite/alloy/brass/precision factories, Create farm, tree
  farm, bee farm, dock, elevator, horse station, steam plant) and a **market** on the warehouse.
  `cclogistics` (Create: Colony Logistics) links the colony warehouse to Create's package/train
  logistics. `createcolony` (Create: Colony) lets builders place Create blocks (belts, tracks,
  stations) from blueprints. Together they give a natural "town meets factory" late game.
- **MineColonies gates itself** through Builder's Hut level, University research (costs in items,
  some from the Nether and End), and beds. The Town Hall does **not** cap other huts; the Builder does.
- **Detecting colony progress:** the built-in advancements are a weak signal. They go only to
  colony owner/officers **who are online** at that moment, and the citizen-count ones fire only when a
  **child is born**. The reliable way is a **KubeJS custom task that reads the MineColonies API**
  (citizen count, hut levels, completed research), the same pattern `shared_ages.js` already uses.
  The best fallback with no code is item tasks on **colony-only items**: foods and tools that only
  colony workers can craft.
- **History Stages does not stop colony workers** in most cases. It hooks player events and the
  recipe manager. Builders place blocks without player events. Crafters use stored recipes, and
  teaching a locked recipe is blocked [inferred from code, section 4.1].
- The path can fill **8-9 Ages**, from Age 1 to the End Age.

---

## 1. What the mods really add (verified)

| Mod (jar) | What it adds | Gate it creates |
|---|---|---|
| MineColonies 1.1.1445 | 61 hut types (`ModBuildings` constants), research tree with 4 branches, ~60 colony foods, own crops (`minecolonies:tomato`, `durum`, `onion` ...), colony quests (`data/minecolonies/colony/quests/`), raids | Builder level, research, beds, items |
| Structurize 1.0.840 | Build Tool `structurize:sceptergold` (stick + stick + any stone), Scan Tool, Shape Tool | Every hut recipe needs the Build Tool |
| Domum Ornamentum | `domum_ornamentum:architectscutter`, the "material-swap" blocks that many blueprints use | none; **must stay unlocked** |
| SmallColonies v1.8 | Two blueprint style packs, `littleton` and `sandyton`, plus decorations. No code, no items | none. Small houses suit a 6-player server |
| TownTalk 1.2.0 | Resource pack with voice lines for citizens (`respack/assets/minecolonies`). No gameplay | none |
| JadeColonies 1.6.1 | Jade tooltips for citizens and huts | none |
| **Create&colonies** (`coloniescreate` 1.2.4, CurseForge 1814496) | 19 colony huts that build and run Create machines, Factory Courier job, co-op building (several builders on one site), market module on the warehouse (emerald prices, auto-buy), andesite/brass/copper casing recipes for the Forester | Hut recipes need Create parts (table 1a) |
| **Create: Colony Logistics** (`cclogistics` 1.3.3) | Freight Depot and Foremen's Hut buildings, Logistics Controller, ballast and fast "logistics path" blocks, track blocker for citizens, 2 research (branch "Logistics") | Research costs Create items, incl. 16 precision mechanisms |
| **Create: Colony** (`createcolony` 1.0.0) | Only placement handlers (belts, chain conveyors, gears, encased shafts/pipes, deployers, copycats, tracks, bogeys, train stations) so builders can build Create blocks in blueprints, plus clipboard notes of builder needs. No items | none |
| FTB XMod Compat 21.1.15 | Only stage providers (GameStages, KubeJS). **No MineColonies tasks** (no class mentions `minecolonies`) | - |
| FTB Quests 2101.1.41 | 16 task types; no colony task. `AdvancementTask` re-checks on player tick (`autoSubmitOnPlayerTick`), so a player who already has the advancement completes it later | - |

### 1a. Create&colonies hut recipes (from `coloniescreate:data/coloniescreate/recipe/`)

| Hut item | Key ingredients (plus planks) | Earliest sensible tier |
|---|---|---|
| `coloniescreate:blockhutwindmill` | `create:windmill_bearing`, `create:white_sail`, `create:andesite_casing` | S3 |
| `coloniescreate:blockhutwatermill` | `create:water_wheel`, andesite casing | S3 |
| `coloniescreate:blockhutcreatefarm` | wooden hoe, andesite casing (crops: wheat, carrot, potato, beetroot, durum) | S3 |
| `coloniescreate:blockhuttreefarm` | sapling, `create:mechanical_saw`, andesite casing | S3 |
| `coloniescreate:blockhutcobblefactory` | `create:mechanical_drill`, andesite casing | S4 |
| `coloniescreate:blockhutgravelwash` | `create:crushing_wheel`, andesite casing | S4 |
| `coloniescreate:blockhutandesitefactory` | `create:mechanical_press`, andesite casing (needs piped lava) | S4 |
| `coloniescreate:blockhutalloyfactory` | `create:mechanical_mixer`, andesite casing | S4 |
| `coloniescreate:blockhutbeefarm` | beehive, Builder's Hut, `create:mechanical_pump` | S4 |
| `coloniescreate:blockhutfactorycourier` | barrel, Courier's Hut, andesite casing | S4 |
| `coloniescreate:blockhutdock` | boat, Builder's Hut, barrel | S4 |
| `coloniescreate:blockhuthorsestation` | lead, Builder's Hut, hay bale (needs a Quark post nearby) | S4 |
| `coloniescreate:blockhutelevator` | `create:elevator_pulley`, Builder's Hut, andesite casing | S5 |
| `coloniescreate:blockhutfluidhub` | `create:fluid_tank`, Builder's Hut, pump | S5 |
| `coloniescreate:blockhutspoutfactory` | `create:spout`, Builder's Hut, `create:depot` | S5 |
| `coloniescreate:blockhutsteamplant` | `create:steam_engine`, Builder's Hut, fluid tank | S5 |
| `coloniescreate:blockhutindustrialcomplex` | press, Builder's Hut, `create:millstone` (5 levels) | S5 |
| `coloniescreate:blockhutbrassfactory` | mixer, Builder's Hut, **`create:blaze_burner` (Nether)** | S5 |
| `coloniescreate:blockhutprecisionfactory` | `create:deployer`, Builder's Hut, press; makes precision mechanisms (stock 16 by config `precisionStock`) | S6 |
| `coloniescreate:factory_controller` | 4 andesite alloy, 4 redstone, comparator | S3 |

None of these is gated by research or Town Hall level. They are gated only by the Create parts,
which ties the settlement path to the tech path. Blueprints have 3 levels (industrial complex 5,
dock and elevator 1) (`coloniescreate_blueprints/createfactories/`).
Building registry names inside the mod: `createfarm`, `cobblefactory`, `gravelwash`,
`andesitefactory`, `alloyfactory`, `watermill`, `windmill`, `treefarm`, `factorycourier`,
`elevator`, `horsestation`, `dock`, `fluidhub`, `beefarm`, `spoutfactory`, `steamplant`,
`brassfactory`, `industrialcomplex`, `precisionfactory`, with namespace `coloniescreate` [inferred].

Config defaults (`config/coloniescreate-common.toml`): `marketEnabled = true`,
`marketDailyAutoBuyLimit = 200`, `netherLavaBuckets = 16`, `coopEnabled = true`.

### 1b. Colony Logistics (from `cclogistics:data/`)

- `cclogistics:freight_depot`: Build Tool, 2 chests, andesite casing, planks. A Packer Agent moves
  items between depot and warehouse. A Logistics Coordinator at the Town Hall forwards colony
  requests to the Create logistics network (lang `cclogistics:*.job.desc`).
- `cclogistics:logistics_controller`: Build Tool, `create:electron_tube`, `create:brass_casing`,
  `create:precision_mechanism`, redstone.
- `cclogistics:foremens_hut`: Build Tool, logs, bookshelves. Placing it needs research.
- Research `cclogistics:logistics/stock_tablets`: 64 paper, 32 glass panes, **16 precision
  mechanisms**, needs Freight Depot level 3.
- Research `cclogistics:logistics/call_a_friend` (unlocks Foremen's Hut, "cross-colony alliances
  and trade"): `create:schedule`, `create:track_signal`, `create:packager`, needs Warehouse level 3.
- Advancements: all `inventory_changed` (have the item), e.g. `cclogistics:efficiency_best`
  (Freight Depot), `cclogistics:same_day_shipping` (Logistics Controller), `cclogistics:paper_pusher`
  (Foremen's Hut). They prove crafting, not building.

---

## 2. How MineColonies gates progress (verified in jar)

### 2.1 Building levels

- **The Builder's Hut level caps everything.** `AbstractBuilding.requestWorkOrder` checks
  `canBeBuiltByBuilder(level)` and otherwise shows `entity.builder.messagebuildernecessary`:
  "This building requires a Builder's Hut of level %d or higher". The wiki agrees: "The Builder can
  only build or upgrade any other hut up to the level of their own hut"
  ([wiki](https://minecolonies.com/wiki/buildings/builder/)).
- **No Town Hall cap was found.** The string `com.minecolonies.coremod.gui.townhall.toolow`
  exists only in `TranslationConstants`. No class uses it. The Town Hall level matters for
  research requirements and for ally teleport (`minthleveltoteleport = 3`).
- Max level 5 for most huts. Materials depend on the chosen style pack (25 styles, plus SmallColonies). A
  level-5 hut needs hundreds of blocks, often glass, stone, Domum Ornamentum blocks, and in some
  styles quartz or other Nether blocks [unverified per style].
- Hut items are cheap: 7 planks + Build Tool + one themed item
  (`minecolonies:data/minecolonies/recipe/blockhut*.json`). Examples: Town Hall = 2 Build Tools;
  Farm = wooden hoe; Tavern = barrel; University = 2 books; Mystical Site = diamond; Nether Mine =
  obsidian; Stable = golden apple; Kitchen = smoker; Apiary = beehive.

### 2.2 Citizens

Server config (`minecolonies-server.toml`, defaults): `initialcitizenamount = 4`,
`maxcitizenpercolony = 250`, `allowinfinitecolonies = false` (one colony per player as owner),
`enablecolonyraids = true`, `raidDifficulty = 5`, `forceloadcolony = true`,
`canplayerusecolonytpcommand = false`, `canplayeruseallytownhallteleport = true`.
The cap is the number of beds, plus research. A Residence houses 1 citizen per level, up to 5
(colony quest text `minecolonies.quests.tutorial.housing2.obj0`). The Tavern brings visitors
who can be recruited for items (`data/minecolonies/colony/recruitment_items/`, e.g. bread,
cooked beef, books, gold, diamonds). Citizen-cap research: `outpost` (+2, Residence L4, 64 cooked
beef), `hamlet` (+3, Residence L5, 128 cooked beef), `village` (+4, Town Hall L4, 256 cooked
beef), `city` (+5, Town Hall L5, 512 cooked beef).

### 2.3 Huts locked behind research

These huts cannot be placed until their research is done (`researches/effects/blockhut*.json`).
Huts not in this list are free from the start: Town Hall, Builder, Residence, Tavern, Farm,
Forester, Fisher, Mine, Courier, Warehouse, Dining Hall (`cook`), Bakery, Kitchen, herders,
Apiary, University, Enchanter, Guard Tower, Shepherd/Cowhand/Chicken/Swineherd/Rabbit huts,
Gatehouse.

| Hut | Research | Cost | Building needed |
|---|---|---|---|
| Sawmill | `technology/woodwork` | 64 planks | Forester L3 |
| Fletcher | `technology/stringwork` | 16 string | Sawmill L1 |
| Sifter | `technology/sieving` | 64 string | Fisher L3 |
| Smeltery | `technology/hot` | 4 lava buckets | Mine L2 |
| Glassblower | `technology/thoselungs` | 64 glass | Smeltery L3 |
| Stonemason | `technology/stonecake` | 64 chiseled stone bricks | Mine L3 |
| Brick Yard | `technology/theflintstones` | 64 bricks | Stonemason L1 |
| Crusher | `technology/rockingroll` | 64 stone | Stonemason L1 |
| Concrete Mixer | `technology/pavetheroad` | 32 concrete | Crusher L1 |
| Blacksmith | `technology/hittingiron` | 1 anvil | Mine L3 |
| Mechanic | `technology/whatyaneed` | 64 redstone | Blacksmith L3 |
| Composter | `technology/biodegradable` | 64 bone meal | Farm L3 |
| Plantation | `technology/letitgrow` | 16 compost | Farm L3 |
| Flower Shop | `technology/flowerpower` | 64 compost | Composter L3 |
| Dyer | `technology/rainbowheaven` | 64 poppies | Composter L3 |
| Library | `civilian/keen` | 3 books | Residence L3 |
| School | `civilian/higherlearning` | 3 books | Residence L3 (exclusive pick) |
| Hospital | `civilian/stamina` | 1 carrot | - (exclusive pick) |
| Graveyard | `civilian/remembrance` | 8 bones | Town Hall L2 |
| Mystical Site | `civilian/ambition` | 1 diamond | - |
| Nether Mine | `technology/opennether` | **3 gilded blackstone** (Nether, bastions) | needs `morescrolls`: Enchanter L3, 64 paper, 64 lapis, 1 ancient tome |
| Alchemist | `technology/alchemist` | **16 nether wart** | after `opennether` |
| Barracks | `combat/tactictraining` | 1 iron block | Guard Tower L3 |
| Archery / Combat Academy | `combat/improvedbows` / `improvedswords` | 1 iron block each | Barracks L3 |
| Stable | `combat/mountedcombat` | saddle, lead | - |

The research costs come from the jar (`researches/<branch>/<id>.json`); ids are
`minecolonies:<branch>/<id>`. Research columns need University level = column (columns 5 and 6
need University L5; column 6 is one exclusive pick per branch)
([wiki](https://minecolonies.com/wiki/systems/research/)). The University itself is free.

### 2.4 Nether and End items in the colony tree

| Item | Where needed | Realm |
|---|---|---|
| gilded blackstone x3 | `technology/opennether` (Nether Mine) | Nether |
| nether wart x16 | `technology/alchemist` | Nether |
| nether wart block x8 | `civilian/gravedecaybonus2` | Nether |
| ghast tear | `civilian/resurrectchance1` | Nether |
| ender eye x16 + ancient tome | `technology/netherlog` | Nether (blaze) |
| crimson + warped fungus x16 each | `technology/gargamel` (Nether plantation) | Nether |
| blaze burner | Create&colonies Brass Factory hut | Nether |
| chorus fruit x64 | `technology/knowtheend` (End knowledge, chorus bread) | **End** |
| chorus fruit x16 | `civilian/resurrectchance2` | **End** |
| heart of the sea | `civilian/air`, `technology/oceanheart` | Overworld (treasure) |
| totem of undying | `civilian/raisingthedead` | Overworld (raid/evoker) |
| enchanted golden apple x16 | `civilian/theater` (column 6) | loot only |

Note: the **Nether Mine sends citizens to the Nether without a player going there**. Its
research needs gilded blackstone from a bastion, so in practice the Nether comes first. Gilded
blackstone from loot elsewhere would let the colony mine the Nether before the Nether Age.

### 2.5 Colony-only items (useful as quest proof)

These have **no player recipe**. Only a colony worker makes them
(`minecolonies:data/minecolonies/crafterrecipes/`, compared with `recipe/`):

| Worker and level | Items |
|---|---|
| Chef's Kitchen L4 (`chef_crafting`) | `minecolonies:borscht`, `steak_dinner`, `sushi_roll`, `tacos`, `ramen`, `schnitzel`, `fish_dinner`, `lamb_stew`, `hand_pie`, `pita_hummus`, `stuffed_pita`, `stuffed_pepper`, `eggplant_dolma`, `spicy_eggplant`, `stew_trencher` |
| Bakery L3 / L4 / L5 | `minecolonies:sugary_bread` (L3), `milky_bread`, `mushroom_pizza`, `mintchoco_cheesecake` (L4), `golden_bread` (L5); `chorus_bread` needs `knowtheend` research |
| Blacksmith L4 + research | `minecolonies:plate_armor_chest` etc. |
| Enchanter | `minecolonies:scroll_tp` (any level), `scroll_area_tp` (L2) |
| Composter | `minecolonies:compost` (no crafting recipe) [inferred: only the barrel makes it] |

---

## 3. How FTB Quests can detect colony progress

### 3.1 MineColonies advancements (verified)

All ids exist in `docs/registry/advancements.tsv`. Triggers come from the JSON in
`minecolonies:data/minecolonies/advancement/`.

| Advancement id | Trigger |
|---|---|
| `minecolonies:minecolonies/root`, `minecolonies:minecraft/craft_supply` | supply camp or ship placed |
| `minecolonies:minecolonies/place_townhall` | Town Hall placed with the Build Tool |
| `minecolonies:minecolonies/start_builder` | build order for Builder L1 created |
| `minecolonies:minecolonies/fulfill_request` | clicked "fulfill" in a request window |
| `minecolonies:minecolonies/build_builder`, `build_builder_2` | Builder's Hut L1 / L2 finished |
| `minecolonies:minecolonies/build_town_hall`, `build_town_hall_5` | Town Hall L1 / L5 finished |
| `minecolonies:minecolonies/build_tavern` | Tavern L1 |
| `minecolonies:minecolonies/build_citizen` | Residence L1 |
| `minecolonies:minecolonies/build_guard_tower` | Guard Tower L1 |
| `minecolonies:minecolonies/build_mysticalsite`, `build_mysticalsite_5` | Mystical Site L1 / L5 |
| `minecolonies:minecolonies/citizen_eat_food_first` | a citizen ate |
| `minecolonies:minecolonies/colony_population_5` / `_10` / `_25` / `_50` / `_75` | see warning below |
| `minecolonies:production/root` | Builder's Hut L1 finished |
| `minecolonies:production/build_farmer`, `build_lumberjack`, `build_miner`, `build_fisherman`, `build_cook`, `build_baker`, `build_warehouse`, `build_delivery_person`, `build_sawmill`, `build_smeltery`, `build_smeltery_3`, `build_smeltery_5`, `build_stonemason`, `build_stone_smeltery`, `build_crusher`, `build_sifter`, `build_blacksmith`, `build_composter`, `build_florist`, `build_library`, `build_enchanter` | that hut finished at L1 (smeltery also L3, L5) |
| `minecolonies:production/build_all_herders` | sheep, cow and chicken herder huts |
| `minecolonies:production/max_fields` | a farmer has the maximum number of fields |
| `minecolonies:production/deep_mine` | the miner reached a deep level |
| `minecolonies:production/post_and_stash` | placed a Postbox and a Stash |
| `minecolonies:military/root`, `build_barracks`, `build_barracks_tower`, `build_all_barracks_towers`, `build_archery`, `build_combat_academy`, `army_8`, `army_30`, `army_80` | military huts and guard counts |

Missing: no advancement for University, Residence above L1, Warehouse above L1, Kitchen,
Apiary, Hospital, any research, or any Create&colonies hut.

**Who receives them:** `AdvancementUtils.TriggerAdvancementPlayersForColony` hands the advancement
to players returned by `getPermissions().getFilteredPlayers(Rank::isColonyManager)` and only if
`getPlayerList().getPlayer(uuid)` is not null. In other words, **only owner and officers who are
online at that moment** receive it. A player who was offline never gets it later, because the
trigger fires once (on `WorkOrderBuilding.onCompleted`).

**Population advancements fire only when a child is born.** The only call site of
`COLONY_POPULATION` is `ReproductionManager.trySpawnChild`, which runs only if the "move in"
setting is on, there is a spare bed and the population is at least a config minimum. A colony that
grows by Tavern recruits never triggers `colony_population_*`. **Do not use them as quest gates.**

Verdict: the advancement task type (FTB) works for "first hut of type X at level 1" when the
owner is online. Use it only as a bonus, or with a fallback.

### 3.2 Hut items as a signal

Weak. A hut item costs planks, a Build Tool and one cheap item, and can be crafted before its
research is done. It proves intent, not a building. Good only for the "Start here" quest (craft
`minecolonies:supplycampdeployer` or `minecolonies:blockhuttownhall`) and as a teaching step.

### 3.3 Colony-only items (good fallback, no code)

An item task such as `minecolonies:steak_dinner` x4 proves a Chef's Kitchen L4 that is staffed,
supplied and working. `minecolonies:golden_bread` proves a Bakery L5. It works for any team, offline
or not, and anyone can deliver it. Gap: a player from another colony can trade the item to you.
On a friendly server that is fine.

### 3.4 KubeJS custom task reading the colony (recommended)

Feasible with what the pack already does: `shared_ages.js` calls `Java.loadClass` on FTB classes
and attaches checks with `FTBQuestsEvents.customTask` (ftb.md, Part B "B2", custom tasks pull live
numbers; checks run per online player every `checkTimer` ticks).

API in our jar (verified with `javap`):

| Need | Call |
|---|---|
| All colonies | `IColonyManager.getInstance().getAllColonies()` (`com.minecolonies.api.colony.IColonyManager`) |
| Colony of a player | `getIColonyByOwner(level, player)` or filter `colony.getPermissions().isColonyMember(player)` |
| Citizens | `colony.getCitizenManager().getCurrentCitizenCount()`, `getMaxCitizens()` |
| Huts and levels | `colony.getServerBuildingManager().getBuildings()` (Map pos -> `IBuilding`), `b.getBuildingType().getRegistryName()`, `b.getBuildingLevel()`, `hasTownHall()`, `getTownHall()` |
| Research | `colony.getResearchManager().getResearchTree().isComplete(ResourceLocation)` |
| Happiness | `colony.getOverallHappiness()` |
| Claims (FTB Chunks) | `FTBChunksAPI.api().getManager().getOrCreateData(player).getClaimedChunks().size()` |

Building registry names (constants in `ModBuildings`): `townhall`, `builder`, `residence`,
`tavern`, `university`, `warehouse`, `deliveryman`, `farmer`, `lumberjack`, `fisherman`, `miner`,
`cook`, `kitchen`, `baker`, `beekeeper`, `library`, `school`, `hospital`, `sawmill`, `smeltery`,
`stonemason`, `blacksmith`, `composter`, `plantation`, `enchanter`, `mysticalsite`,
`netherworker`, `alchemist`, `glassblower`, `concretemixer`, `crusher`, `sifter`, `graveyard`,
`guardtower`, `barracks`, `stable`, ... all under namespace `minecolonies`.

Sketch (not run):

```js
// Quest task tags: "colony", "need=hut:minecolonies:townhall:3" | "need=citizens:25"
//                  | "need=research:minecolonies:civilian/keen" | "need=huts:8"
const ColonyMgr = Java.loadClass('com.minecolonies.api.colony.IColonyManager')
const RL = Java.loadClass('net.minecraft.resources.ResourceLocation')
let colonyOf = (player) => {
  let best = null
  ColonyMgr.getInstance().getAllColonies().forEach((c) => {
    if (!c.getPermissions().isColonyMember(player)) return
    if (!best || c.getCitizenManager().getCurrentCitizenCount() > best.getCitizenManager().getCurrentCitizenCount()) best = c
  })
  return best
}
let hutLevel = (c, type) => {
  let max = 0
  c.getServerBuildingManager().getBuildings().values().forEach((b) => {
    if (String(b.getBuildingType().getRegistryName()) === type && b.getBuildingLevel() > max) max = b.getBuildingLevel()
  })
  return max
}
let colonyValue = (player, need) => {           // returns [value, goal]
  let c = colonyOf(player); let p = need.split(':')
  if (p[0] === 'citizens') return [c ? c.getCitizenManager().getCurrentCitizenCount() : 0, parseInt(p[1])]
  if (p[0] === 'hut') return [c ? hutLevel(c, p[1] + ':' + p[2]) : 0, parseInt(p[3])]
  if (p[0] === 'research') return [c && c.getResearchManager().getResearchTree().isComplete(RL.parse(p[1] + ':' + p[2])) ? 1 : 0, 1]
  return [0, 1]
}
// in the existing FTBQuestsEvents.customTask handler: if the task has tag "colony",
// setMaxProgress(goal) once, setCheckTimer(100), setCheck((data, player) => data.setProgress(value))
```

Notes:
- Keep the maximum fixed per quest (ftb.md B2 "sync trap": a max changed at runtime does not reach
  clients).
- The task is per team, checked for any **online** team member; progress then stays. Offline
  teams catch up the next time a member is online. This beats advancements.
- **Colony membership is the link.** `isColonyMember` is true for any rank in the colony's
  permission list. Officers and friends of a shared colony all count.
- Untested risks: Rhino calling generic interfaces (`getBuildings().values()`), and
  `getAllColonies()` cost if called every second for many players. A 100-tick timer is enough.

### 3.5 Other task types that work today

| Task type | Use |
|---|---|
| `item` | colony-only items (2.5), FD meals, bee products, hut items, building blocks |
| `observation` | look at a placed block, e.g. `minecolonies:blockhutuniversity`, for 2 s. Shows the hut exists, not its level |
| `structure` | find a village: `#shared_ages:villages` (exists in `kubejs/data/shared_ages/tags/worldgen/structure/villages.json`) |
| `advancement` | 3.1, and FD (`farmersdelight:main/...`) |
| `checkmark` | honour-system tasks, e.g. "hold a town festival" |
| `dimension` | not needed here |

FTB XMod Compat adds no colony task. `ftbfiltersystem` smart filters, which ATM10 uses (atm10.md
§6.1), are **not** in our pack.

### 3.6 Ranking by reliability

1. **KubeJS custom task on the MineColonies API.** Exact (levels, citizens, research), live, works
   for offline teams later. Needs about 60 lines and a test. **Recommended for every "big" colony
   goal.**
2. **Item task on colony-only items** (2.5). No code. Proves a working, supplied hut. Tradeable.
3. **Advancement task** on `complete_build_request` advancements. No code, but only for online
   owner/officers, only first time, only for some huts. Use for small L1 quests, ideally with
   an `optional_task` or a checkmark alternative.
4. **Observation task** on a hut block. Proves placement only.
5. **Hut item tasks.** Teaching only.
6. **Never**: `colony_population_*` advancements as gates.

---

## 4. Locks

### 4.1 Do MineColonies workers respect History Stages? (from the jar, not tested)

What History Stages 6.2.0 hooks (`historystages.mixins.json` and the event classes in `events/lock/`):
- **Recipe manager** (`RecipeManagerMixin`): filters `getRecipeFor`, `getRecipesFor`,
  `getAllRecipesFor`, `getRecipes` on the server.
- **Player menus**: crafting, stonecutter, smithing, anvil, enchanting, brewing, villager trades.
- **Player events only**: `PlayerInteractEvent.RightClickBlock/RightClickItem/LeftClickBlock`,
  `BlockEvent.BreakEvent`, `ItemEntityPickupEvent.Pre`, `AttackEntityEvent`, entity interact,
  dimension travel, Curios equip.
- Inventory "slot lock" mixins on player inventories, hoppers and item handler wrappers. What they
  do to non-player containers was not checked.
- `BlockEvent.EntityPlaceEvent` is used **only** in `AutoTriggerEventBridge`. It is not a lock.
- No class mentions `FakePlayer`.

What MineColonies does:
- **Builders** place blocks through Structurize, without player events [inferred]. So **a
  builder will place a locked block** from a blueprint if the warehouse can supply it.
- **Teaching a crafter recipe** uses `ContainerCrafting`, which calls `getRecipeFor`. History
  Stages filters that, so **a locked recipe cannot be taught** [inferred]. This matches
  gated-adventure-and-stages.md ("MineColonies support ... won't fix (issue #123) ... teaching a
  vanilla recipe uses the recipe manager, so it is blocked").
- **Crafting by a worker** uses stored recipes (`IRecipeStorage`), not the recipe manager. **Already
  taught recipes and datapack `crafterrecipes` (scrolls, chef meals, casings from the Forester)
  keep working while locked** [inferred].
- `RecipeCraftingType` and `CompatibilityManager` call `getAllRecipesFor` to build lists. If that
  runs while a stage is locked, the list may miss locked recipes until the next reload [unverified].
- Citizens' inventories are MineColonies' own class, so pickup locks do not apply.
- **Hut placement** happens through the Build Tool GUI and a server message, not a right-click with
  the hut item. An item lock on a hut may **not** stop its placement; the recipe lock does stop
  crafting it [inferred]. Test this.
- Create&colonies factories run real Create machines (mixer, press, deployer). Those use the recipe
  manager, so **a locked recipe (e.g. precision mechanism) also stops the colony factory**
  [inferred, consistent with gated-adventure-and-stages.md "Automation"].

Conclusion: lock **recipes and player use**, not what workers do. Use research costs and
building levels as the colony's own gates, and the Ages for what players craft.

### 4.2 Lock candidates

`unlock_actions: ["pickup", "loot"]` unless noted.

| Content | Lock until | How | Why / hazard |
|---|---|---|---|
| `minecolonies:scroll_tp`, `minecolonies:scroll_area_tp` | late (travel Age) | item lock, **also block `use`** | Teleport. Made by the Enchanter from crafterrecipes, so the recipe lock does nothing; block use. Also set `minthleveltoteleport = 5` in `minecolonies-server.toml` for ally teleport (gated-adventure-and-stages.md, "Waystone-like teleports") |
| `coloniescreate:blockhutbrassfactory` | the Age that opens brass in tech | item lock | Automated brass; needs a blaze burner anyway |
| `coloniescreate:blockhutprecisionfactory` | the Age that opens `create:precision_mechanism` | item lock | Otherwise the colony makes precision mechanisms (stock 16); the Create recipe lock should stop it as well |
| `coloniescreate:blockhutelevator`, `coloniescreate:blockhutdock`, `coloniescreate:blockhuthorsestation` | optional, mid | item lock | Citizen travel only, harmless. Keep open unless you want rewards |
| `cclogistics:logistics_controller` | same Age as `create:precision_mechanism` | item lock | Its recipe needs precision mechanism and brass casing anyway |
| `cclogistics:foremens_hut` | mid-late | item lock | Cross-colony alliances and trade; its research needs `create:packager` |
| `productivelib:upgrade_productivity_2`, `productivelib:upgrade_productivity_3`, `productivelib:upgrade_productivity_4` | Nether Age / End Age | item lock | 2 needs a nether star, 3 needs echo shards, 4 needs a heart of the sea: naturally late. ATM10 moved tier 4 to its end metal (atm10.md §5.2) |
| `modularbees:modular_beehive_core`, `modularbees:modular_centrifuge_core` | End Age | item lock | Centrifuge core already needs netherite and `productivebees:inactive_dragon_egg` (draconic chunks: End). ATM10 also gates Modular Bees late (atm10.md, table in §4) |
| `minecolonies:blockhutnetherworker` | Nether Age | item lock (crafting) | Expeditions mine the Nether without players. Research already needs gilded blackstone |
| `trading_floor:trading_depot` | early-mid tech Age | item lock | Automated villager trading with Create. Needs an electron tube anyway |
| `storagedrawers:controller`, `sophisticatedstorage:controller` | mid | item lock | Town warehouse convenience; optional |
| `farmersdelight:netherite_knife` | Nether Age | nothing needed | already needs netherite |

### 4.3 Never lock (hazards)

- `structurize:sceptergold` (Build Tool): every hut recipe needs it.
- `minecolonies:blockhuttownhall`, `blockhutbuilder`, `supplycampdeployer`, `supplychestdeployer`,
  `blockhutcitizen`, `blockhuttavern`, `blockhutwarehouse`: the colony start.
- **The whole MineColonies or Domum Ornamentum mod.** Blueprints use DO blocks
  (`domum_ornamentum:architectscutter` crafts them), and builders request any block of the
  blueprint. A locked block that players can't craft leaves a builder stuck forever.
- Any vanilla building block or tag a hut blueprint needs (glass, stone bricks, wool, lanterns,
  ladders, chests, doors, beds, carpets). Same reason.
- `create:andesite_casing`, `create:andesite_alloy`, `create:mechanical_saw`, water wheel, windmill
  bearing: the Create&colonies starter huts and Colony Logistics need them. They are "basic
  Create" anyway (building-ages.md: "Always free: basic Create").
- Farmer's Delight core blocks (`farmersdelight:cooking_pot`, `cutting_board`, `skillet`,
  `stove`, knives): food is the settlement path's first content.
- Research cost items (books, cooked beef, hay bales, cookies, cakes, golden carrots, bookshelves,
  emeralds, redstone, iron). Locking one freezes a research branch.
- Colony crops and FD crops: different items with the same names (`minecolonies:tomato` and
  `farmersdelight:tomato`). Do not lock either; consider ATM10's crop-tag swap so colony recipes
  accept other mods' crops (atm10.md §5.2 and idea 9).

### 4.4 Configs worth setting (not History Stages)

| File | Key | Suggestion | Why |
|---|---|---|---|
| `minecolonies-server.toml` | `enablecolonyraids` | `false`, or raise `averagenumberofnightsbetweenraids` | The owner dislikes advanced combat (BRIEF.md). Default `raidDifficulty = 5`, `maxRaiders = 80` |
| same | `minthleveltoteleport` | 5 | Ally teleport only from Town Hall L5 |
| same | `canplayeruseallytownhallteleport` | `false` until the travel Age, or keep with the level 5 rule | Free teleport undercuts trains (shared-ages.md, "Movement is fun but finite") |
| `coloniescreate-common.toml` | `marketEnabled` | decide | The market buys and sells for emeralds. Design says "No economy layer". It is colony-internal (buy with emeralds what the warehouse lacks), so it may be acceptable, but it can buy items around Age locks [unverified which items the catalog holds; default catalog starts with stone, cobble, dirt, gravel, sand, flint] |
| `ftbchunks-world.snbt` | `max_claimed_chunks` 500, `max_force_loaded_chunks` 25 | keep | Claims are generous; the colony has its own protection (`maxColonySize = 20` chunks) |

---

## 5. Natural tier ladder (S1-S9)

The Age numbers are a proposal. The designer fits them to the other paths. "Citizens" means what a
reasonably played colony reaches in that tier.

| Tier | Name | MineColonies gate | Food and bees | Other | Suggested Age |
|---|---|---|---|---|---|
| **S1** | Camp | Supply camp/ship placed, Town Hall placed, Builder ordered. 4 starting citizens | FD knife, cutting board, cooking pot; first meals; wild crops | Sleeping bag (Comforts), first claim (FTB Chunks), find a village (CTOV) | Age 1 |
| **S2** | Hamlet | Builder L1, Town Hall L1, Residence L1, Farm, Forester, Fisher, Tavern, Courier + Warehouse. 6-10 citizens. Research `civilian/firstaid` (8 hay bales) | FD meals in pots; rich soil, organic compost; vanilla beehive, Apiary | Village trading, deco tables (Chipped, Macaw's) | Age 1-2 |
| **S3** | Village | Builder L2-L3, Residence L3, Mine L2-3, Forester L3, University L1-2. Research: `keen` (Library), `woodwork` (Sawmill), `hot` (Smeltery, 4 lava), `stonecake` (Stonemason), `hittingiron` (Blacksmith). Dining Hall. 10-15 citizens | FD feasts; Productive Bees advanced hive, centrifuge; bee cage | Create&colonies windmill/watermill/Create farm/tree farm; roads (Macaw's paths) | Age 2 |
| **S4** | Town | Builder L3, Town Hall L3, Warehouse L3, University L3, Farm L3 + Composter/Plantation, Library, School, Bakery, herders, Enchanter L3. 15-25 citizens | All FD meals; Bakery L3 breads; bee farm hut; resource bees from nests | Cobble/andesite/alloy factories, factory courier, dock, horse station; Freight Depot | Age 3 |
| **S5** | Market town (Nether) | Builder L4, Residence L4-5 (`outpost`, `hamlet` research), Chef's Kitchen L4, Smeltery L3, Blacksmith L2+, `morescrolls` then `opennether` (3 gilded blackstone) -> Nether Mine, `alchemist` (16 nether wart). 25-35 citizens | Chef meals (colony-only), Nether bees, honey treat economy | Brass factory (blaze burner), steam plant, fluid hub, spout factory, industrial complex; Trading Floor depot | Age 4 (after Nether opens) |
| **S6** | Rail town | Town Hall L4 (`village` research, 256 cooked beef), Courier L3 + `rails` research (64 rails), Warehouse L3 + `call_a_friend`, Freight Depot L3 + `stock_tablets` (16 precision mechanisms). 35-50 citizens | Bakery L4 (`milky_bread`, `mushroom_pizza`); productivity upgrade I | Train line to the colony (Create: Colony lets builders build tracks and stations), logistics controller, precision factory, Foremen's Hut | Age 5 |
| **S7** | City | Builder L5, Town Hall L5 (`city` research, 512 cooked beef), University L5, Mystical Site L5, Smeltery L5, Bakery L5 (`golden_bread`). 50+ citizens | Server feast: many FD meals and colony meals; bee yard with upgrades | Elevator, big markets, decorated districts (Create Deco, Design n Decor, Copycats, FramedBlocks) | Age 6 |
| **S8** | Capital | Column-5 research everywhere (e.g. `civilian/master`, `technology/seemsautomatic` 512 iron, `technology/fertilizer` 512 seeds). Column-6 pick per branch. 65-75 citizens | Productivity II (nether star), simulator upgrade, Modular Beehive | Several colonies allied (Foremen's Hut), connected by rail | Age 7 |
| **S9** | Beyond the End | `technology/knowtheend` (64 chorus fruit) -> `chorus_bread`, `civilian/resurrectchance2` (16 chorus). 75+ citizens | Modular Centrifuge (netherite + inactive dragon egg), Productivity III/IV, draconic bees | Showcase capital | End Age |

S1-S2 together are a full Age 1 row; S8 is optional if the ladder is short.

---

## 6. Quest candidates per tier

Columns: title idea | task (type + exact id) | points | how-to.
Points: 10 small, 20 normal, 40 big group goal. **[C]** = custom KubeJS colony task (3.4);
shown as `custom need=...`. **[shared]** = assumes one shared colony (or several teams in one
colony) and pays each team that is a member; see "Team note" below.
Advancement task ids are in `docs/registry/advancements.tsv`.

**Team note.** Quests pay once per team (building-ages.md). If 3 teams are members of one colony,
a [C] quest pays 3 times for the same town. Options: (a) one server team; (b) a shared colony
with its own "colony" team; (c) a script rule that pays a `colony` tagged quest once per colony id.
(c) is the cleanest; it is a small addition to `shared_ages.js` [design suggestion].

### S1 Camp (Age 1)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Start here: A place to belong | item `minecolonies:supplycampdeployer` (or `minecolonies:supplychestdeployer`) | 10 | 5 chests (camp) or 5 boats (ship). Place it on flat land / in water |
| The founding | advancement `minecolonies:minecolonies/place_townhall` | 20 | Craft a Town Hall (planks + 2 Build Tools), place it with the Build Tool |
| Call the builder | advancement `minecolonies:minecolonies/start_builder` | 10 | Place a Builder's Hut, open it, "Build" |
| The Build Tool | item `structurize:sceptergold` | 10 | 2 sticks + 1 stone |
| A bed of your own | item `comforts:sleeping_bag_white` (any colour) | 10 | Wool + carpet; sleep anywhere without setting spawn |
| Stake a claim | custom FTB Chunks claim count >= 4, or checkmark | 10 | Open the map (M), drag over chunks to claim |
| Kitchen knife | item `farmersdelight:flint_knife` | 10 | Flint + stick |
| Board and pot | item `farmersdelight:cutting_board` + `farmersdelight:cooking_pot` | 20 | Cooking pot over a campfire or stove |
| Not alone out here | structure `#shared_ages:villages` | 20 | Find any village; CTOV villages count |
| First soup | item `farmersdelight:vegetable_soup` | 10 | Cooking pot: carrot, potato, beetroot, cabbage/leaf + bowl |

### S2 Hamlet (Age 1-2)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Builder's Hut | advancement `minecolonies:minecolonies/build_builder` | 20 | Give the builder what the request window asks for |
| Answer a request | advancement `minecolonies:minecolonies/fulfill_request` | 10 | Open a citizen's request and click "Fulfill" |
| Town Hall raised | advancement `minecolonies:minecolonies/build_town_hall` [C alt: `need=hut:minecolonies:townhall:1`] | 20 | Order the Town Hall build in its window |
| Daily bread | advancement `minecolonies:production/build_farmer` | 20 | Farm hut + `minecolonies:blockhutfield` fields |
| Timber! | advancement `minecolonies:production/build_lumberjack` | 10 | Forester's hut; give it an axe |
| Fish for all | advancement `minecolonies:production/build_fisherman` | 10 | Fisher's hut next to water |
| A roof for everyone | advancement `minecolonies:minecolonies/build_citizen` | 10 | Residence L1 |
| The tavern | advancement `minecolonies:minecolonies/build_tavern` | 20 | Tavern brings visitors you can recruit |
| Logistics 101 | advancement `minecolonies:production/build_warehouse` + `minecolonies:production/build_delivery_person` | 20 | Warehouse and Courier; couriers move items between huts |
| Rich soil | item `farmersdelight:rich_soil` | 10 | Organic compost turns to rich soil over time |
| Hay for the healers | [C] `need=research:minecolonies:civilian/firstaid` | 20 | University L1, research First Aid (8 hay bales) |
| Ten citizens [shared] | [C] `need=citizens:10` | 40 | Residences + Tavern recruits; feed them |

### S3 Village (Age 2)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Second-storey builder | [C] `need=hut:minecolonies:builder:2` (or adv. `minecolonies:minecolonies/build_builder_2`) | 20 | Upgrade the Builder's Hut first; it caps all other huts |
| House the family | [C] `need=hut:minecolonies:residence:3` | 20 | Unlocks Library and School research |
| A school of thought | [C] `need=hut:minecolonies:university:1` | 20 | University: 6 planks, 2 books, Build Tool |
| Down the mine | advancement `minecolonies:production/build_miner` | 10 | Mine hut; ladder and shaft are built by the miner |
| Sawmill research | [C] `need=research:minecolonies:technology/woodwork` | 20 | Forester L3, 64 planks |
| Hot stuff | [C] `need=research:minecolonies:technology/hot` | 20 | Mine L2, 4 lava buckets: unlocks the Smeltery |
| Dining hall | advancement `minecolonies:production/build_cook` | 20 | Cook feeds citizens from the warehouse |
| Bee yard, part 1 | item `productivebees:advanced_oak_beehive` (tag `#productivebees:advanced_beehives`) | 10 | Planks, honeycomb, beehive, campfire, shears |
| Spin the honey | item `productivebees:centrifuge` | 20 | Iron + grindstone; splits combs into wax and honey |
| A windmill that works | [C] `need=hut:coloniescreate:windmill:1` [unverified namespace] or item `coloniescreate:blockhutwindmill` | 20 | Sail + windmill bearing + andesite casing; the builder makes the mill |
| Fields by machine | item `coloniescreate:blockhutcreatefarm` | 20 | Wooden hoe + andesite casing |
| Pick a style | checkmark | 10 | Tell players about SmallColonies' small houses (`littleton`, `sandyton`) |
| Fifteen citizens [shared] | [C] `need=citizens:15` | 40 | |

### S4 Town (Age 3)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Builder L3 | [C] `need=hut:minecolonies:builder:3` | 20 | |
| A real town hall | [C] `need=hut:minecolonies:townhall:3` | 40 | |
| Bigger stores | [C] `need=hut:minecolonies:warehouse:3` | 20 | Needed later for `call_a_friend` |
| Keep it green | [C] `need=research:minecolonies:technology/biodegradable` then advancement `minecolonies:production/build_composter` | 20 | Farm L3, 64 bone meal |
| Bakery | advancement `minecolonies:production/build_baker` | 10 | |
| Bakery L3 bread | item `minecolonies:sugary_bread` x8 (colony-only) | 20 | Bakery L3 |
| Herders | advancement `minecolonies:production/build_all_herders` | 20 | Sheep, cow and chicken huts |
| Library | advancement `minecolonies:production/build_library` | 10 | Research `keen` first |
| FD feast | advancement `farmersdelight:main/place_feast` | 10 | Place a feast block (e.g. roast chicken) |
| Cobble on demand | item `coloniescreate:blockhutcobblefactory` | 20 | Mechanical drill + casing |
| Freight depot | item `cclogistics:freight_depot` (adv. `cclogistics:efficiency_best`) | 20 | Build Tool, 2 chests, andesite casing |
| Bee farm hut | item `coloniescreate:blockhutbeefarm` | 20 | Beehive, Builder's Hut, mechanical pump |
| Twenty-five citizens [shared] | [C] `need=citizens:25` | 40 | Ignore the `colony_population_25` advancement: it fires only on births |

### S5 Market town (Age 4, after the Nether)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Builder L4 | [C] `need=hut:minecolonies:builder:4` | 20 | |
| Room to grow | [C] `need=research:minecolonies:civilian/outpost` | 20 | Residence L4, 64 cooked beef |
| Chef's Kitchen | item `minecolonies:steak_dinner` x4 (colony-only) | 40 | Kitchen L4 staffed and supplied |
| Into the deep red | [C] `need=research:minecolonies:technology/opennether` | 40 | Needs `morescrolls` (Enchanter L3, 64 paper, 64 lapis, ancient tome) then 3 gilded blackstone |
| Nether expeditions | [C] `need=hut:minecolonies:netherworker:1` | 20 | |
| Potions for the people | [C] `need=research:minecolonies:technology/alchemist` | 20 | 16 nether wart |
| Brass for the town | item `coloniescreate:blockhutbrassfactory` | 20 | Needs a blaze burner |
| Steam power | item `coloniescreate:blockhutsteamplant` | 20 | Steam engine + fluid tank |
| Trading floor | item `trading_floor:trading_depot` | 20 | Electron tube + depot; Create sells to villagers |
| Master chef | advancement `farmersdelight:main/master_chef` | 40 | Eat all 27 FD meals |
| Nether bees | item `productivebees:nether_quartz_nest` or comb block of a Nether bee | 10 | |
| Thirty-five citizens [shared] | [C] `need=citizens:35` | 40 | |

### S6 Rail town (Age 5)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Town Hall L4 | [C] `need=hut:minecolonies:townhall:4` | 20 | |
| Village charter | [C] `need=research:minecolonies:civilian/village` | 40 | Town Hall L4, 256 cooked beef |
| Couriers on rails | [C] `need=research:minecolonies:civilian/rails` | 20 | Courier L3, 64 rails |
| Stock tablets | [C] `need=research:cclogistics:logistics/stock_tablets` | 40 | Freight Depot L3, 16 precision mechanisms |
| Call a friend | [C] `need=research:cclogistics:logistics/call_a_friend` | 20 | Warehouse L3, schedule, track signal, packager |
| Express packages | item `cclogistics:logistics_controller` (adv. `cclogistics:same_day_shipping`) | 20 | |
| The colony makes mechanisms | [C] `need=hut:coloniescreate:precisionfactory:1` or item `coloniescreate:blockhutprecisionfactory` | 40 | Deployer + press |
| Rail-connected town [shared] | checkmark + item `create:track_station` | 40 | A train line from the main base to the colony; builders can build tracks and stations (Create: Colony) |
| Mind the gap | item `cclogistics:track_clearance` | 10 | Keeps citizens off the tracks |
| Bakery L4 | item `minecolonies:mushroom_pizza` x4 | 20 | |
| Productive hives | item `productivelib:upgrade_productivity` | 20 | Needs draconic fragments: see the bee notes |
| Fifty citizens [shared] | [C] `need=citizens:50` | 40 | |

### S7 City (Age 6)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Master builder | [C] `need=hut:minecolonies:builder:5` | 20 | |
| The capital's hall | advancement `minecolonies:minecolonies/build_town_hall_5` / [C] `need=hut:minecolonies:townhall:5` | 40 | |
| City charter | [C] `need=research:minecolonies:civilian/city` | 40 | Town Hall L5, 512 cooked beef |
| Full university | [C] `need=hut:minecolonies:university:5` | 20 | Column-5 research needs it |
| Mystic heart | advancement `minecolonies:minecolonies/build_mysticalsite_5` | 20 | Research `ambition` (1 diamond) |
| Golden bread | item `minecolonies:golden_bread` x8 | 20 | Bakery L5 |
| Smeltery L5 | advancement `minecolonies:production/build_smeltery_5` | 20 | |
| Lift up | item `coloniescreate:blockhutelevator` | 10 | |
| Server feast [shared] | item tasks: 10 different FD meals x4 each (e.g. `farmersdelight:beef_stew`, `roast_chicken`, `shepherds_pie`, `honey_glazed_ham`, `ratatouille`, `fish_stew`, `mushroom_rice`, `stuffed_pumpkin`, `pasta_with_meatballs`, `vegetable_noodles`) | 40 | One task per meal; anyone in the team can deliver |
| A town square | checkmark (+ item `supplementaries:notice_board`, `supplementaries:bunting_red`, any colour) | 10 | Decorate with Supplementaries, Create Deco, Copycats |
| Sixty-five citizens [shared] | [C] `need=citizens:65` | 40 | |

### S8 Capital (Age 7)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Teaching masters | [C] `need=research:minecolonies:civilian/master` | 20 | Library L5, 32 bookshelves |
| Automation of hands | [C] `need=research:minecolonies:technology/seemsautomatic` | 40 | Blacksmith L5, 512 iron |
| Fertile fields | [C] `need=research:minecolonies:technology/fertilizer` | 20 | Smeltery L3, 512 seeds |
| Pick a path | [C] one of the column-6 researches (e.g. `minecolonies:civilian/theater`) | 40 | Exclusive picks |
| Allied towns [shared] | item `cclogistics:foremens_hut` + checkmark | 40 | Two colonies allied |
| Industrial complex L5 | [C] `need=hut:coloniescreate:industrialcomplex:5` | 40 | |
| Simulated bees | item `productivelib:upgrade_simulator` | 20 | Blaze rods, ender pearls, anti-teleport upgrade |
| Modular hive | item `modularbees:modular_beehive_core` | 40 | Simulator + adult upgrades, advanced hive |
| Seventy-five citizens [shared] | [C] `need=citizens:75` | 40 | |

### S9 Beyond the End (End Age)

| Title | Task | Pts | How-to |
|---|---|---|---|
| Knowledge of the End | [C] `need=research:minecolonies:technology/knowtheend` | 40 | Bakery L3, 64 chorus fruit |
| Chorus bread | item `minecolonies:chorus_bread` x8 | 20 | |
| Second chance | [C] `need=research:minecolonies:civilian/resurrectchance2` | 20 | Graveyard L5, 16 chorus fruit |
| Dragon's hive | item `productivebees:dragon_egg_hive` or `productivebees:inactive_dragon_egg` | 20 | |
| The great centrifuge | item `modularbees:modular_centrifuge_core` | 40 | Netherite, inactive dragon egg, centrifuge |
| Omega hives | item `productivelib:upgrade_productivity_4` | 40 | |
| One hundred citizens [shared] | [C] `need=citizens:100` | 40 | |

---

## 7. Donation candidates per tier (~6 players)

Donations are taken from the donating player's inventory (`/ages handin`). Amounts assume 6 active
players and the 0.5x-2x scaling from the design.

| Tier / Age | Item 1 | Item 2 | Item 3 |
|---|---|---|---|
| S1-S2 / Age 1->2 | `minecraft:bread` 16 (already used in Age 2) | `farmersdelight:vegetable_soup` 8 | `minecraft:oak_log` 64 |
| S3 / Age 3 | `minecraft:honeycomb` 32 | `farmersdelight:cabbage_rolls` 16 | `minecraft:stone_bricks` 128 |
| S4 / Age 4 | `minecolonies:sugary_bread` 16 (colony-only) | `productivebees:wax` 64 | `minecraft:glass` 128 |
| S5 / Age 5 | `minecolonies:steak_dinner` 8 (colony-only) | `minecraft:cooked_beef` 128 (also feeds `village`) | `minecraft:honey_block` 16 |
| S6 / Age 6 | `minecolonies:mushroom_pizza` 8 | `farmersdelight:honey_glazed_ham_block` 4 | `minecraft:bookshelf` 32 |
| S7 / Age 7 | `minecolonies:golden_bread` 16 | 4 different FD feast blocks, 2 each (e.g. `farmersdelight:shepherds_pie_block`, `farmersdelight:roast_chicken_block`) | `minecraft:honeycomb_block` 64 |
| S8-S9 / End Age | `minecolonies:chorus_bread` 8 | `productivebees:honey_treat` 64 | `minecraft:quartz_block` 128 |

---

## 8. What other packs did (borrowed)

- **No pack examined uses MineColonies as a progression gate.** ATM10 has it as plain content: supply
  camp/ship recipe changes, 26 ingredient swaps to common crop tags, one Supply Camp entry
  (atm10.md §5.2). create-pack.md ("Apotheosis, MineColonies, dungeon loot"): "in none of these
  packs". ftb.md §A5: "None of the four examined packs has it". So this path is new design work.
- **Crop tags for colony recipes** (atm10.md idea 9): our pack has duplicate crops (MineColonies
  and FD tomato, onion, cabbage, rice). Worth doing so FD farms feed the colony.
- **Productive Bees and Modular Bees late** (atm10.md §4/§5.2: productivity IV and Modular Bees
  parts moved to end metals). Our recipes already put them behind nether star, echo shards, heart
  of the sea, netherite and draconic items, so plain Age locks are enough.
- **Custom tasks with live numbers** (ftb.md §A4: AERO counts blocks flown; C2 configures tasks by
  tags) is the model for the [C] colony tasks.
- **MineColonies and History Stages** (gated-adventure-and-stages.md, History Stages section and
  test 5): support "won't fix"; teleport button only via `minthleveltoteleport`. Section 4.1 above
  adds code-level detail.
- **Stability notes for MineColonies** (atm10-aeronautics.md table): rack dupes when assembled on
  an Aeronautics ship (#683), a Sable startup crash, a pathfinding crash every few hours. Test them.

---

## 9. Risks and open questions

1. **Create&colonies is young and obscure** (1.2.4, "All Rights Reserved", CurseForge 1814496).
   It mixes into builder, courier, lumberjack and herder AI (`mixin/*`). A breaking bug would hit
   the whole colony path. Test a full S3-S5 run before building quests on it.
2. **Team payout.** [C] and advancement quests pay once per team. With a shared colony and several
   teams the same town pays several times. Decide: one team, or a "once per colony" rule.
3. **Advancements are lossy**: online owner/officers only, fired once. Population ones only on
   births.
4. **History Stages vs workers**: builders place locked blocks; taught recipes and datapack
   crafter recipes keep working; hut placement via Build Tool may skip the item lock. All
   inferred from code; run the test from gated-adventure-and-stages.md (test 5).
5. **Raids are on** with difficulty 5. A combat-averse owner may want them off or rare.
6. **Market** (`marketEnabled = true`) is an emerald economy inside the colony. The design says "No
   economy layer". Decide; and check its catalog for items that an Age locks.
7. **Teleport**: scrolls from the Enchanter, and ally Town Hall teleport at level 3 by default.
8. **Nether Mine** brings Nether goods without players in the Nether. Gilded blackstone keeps it
   honest unless found as loot elsewhere.
9. **Performance**: 50-100 citizens on a small server, plus Create factories run by the colony.
   `forceloadcolony = true` keeps colony chunks loaded while members are online.
10. **Blueprint materials per style** were not checked. Some styles need Nether or rare blocks at
    level 5, which would interact with Age locks [unverified].
11. The `coloniescreate` building namespace is inferred; confirm in game (`/minecolonies colony
    info` or the script's log) before writing [C] tasks for those huts.
12. Rhino and generic Java collections in the colony script (`getBuildings().values()`) need a test.

---

## Id check

Every item id in this report is listed in `docs/registry/items.tsv` and every advancement id in
`docs/registry/advancements.tsv` (checked by script on 2026-12-12). Research ids are not
registry entries; they come from the jar files `data/<mod>/researches/<branch>/<name>.json`.
Building registry names come from `com.minecolonies.api.colony.buildings.ModBuildings` and the
`coloniescreate` class `ModBuildingsCC` (namespace inferred).
