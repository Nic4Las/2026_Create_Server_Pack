# Settlement path: review against other packs and our own files

Pass 2, 2026-12-18. Path file: `tools/quests/spec/quests/settlement.json` (80 quests).

**How this was checked.** All facts come from the jars in `build/test-server/mods`, the config in `build/test-server/config` and the registry in `docs/registry`. The game was not started. Anything marked `[unverified]` is not proven by a file.

**Id check done by script.** For all 27 new quests and all 26 changed quests a script checked every item, icon, advancement, building and research id. It also checked the lock Age of every item and icon, the order of the dependencies and double titles. Result: 0 problems. The fixes and proposals were then put into a copy of `tools/quests` in the scratch folder. `build.py --check` there says "The spec is valid". No repo file was changed, apart from this report.

## 1. Sources

| Pack | Version | Loader, Minecraft | What was read |
|---|---|---|---|
| MineColonies: A Dimensional Adventure (MDA) | 1.2.8 | NeoForge 1.21.1 | `minecolonies.snbt`, 76 quests. [zip](https://mediafilez.forgecdn.net/files/9922/462/MineColonies-Dimensional-Adventure-1.21.1-1.2.8.zip) |
| CNLG Colonies | 1.2.1 | not recorded | colony chapter, 93 quests, an extended copy of the MDA chapter. [zip](https://mediafilez.forgecdn.net/files/7228/546/CNLG%20Colonies-1.2.1.zip) |
| Homestead | 2.0.2 | Fabric 1.20.1 | `the_heart_of_the_homestead` (19, Farmer's Delight), `bread_and_butter` (48), `tidy_corners` (10, storage), `beginning_game` (24). [zip](https://mediafilez.forgecdn.net/files/10152/20/Homestead-2.0.2.zip) |
| Society: Sunlit Valley | 4.2.2 | Forge 1.20.1 | `getting_started` (23), `ii__building_up_the_farm` (67), `villagers` (14), `pantry` (6). [zip](https://mediafilez.forgecdn.net/files/9792/131/Society-Sunlit-Valley-4.2.2.zip) |
| All the Mods 10 | 8.7 | NeoForge 1.21.1 | `food_and_farming` (35), `productive_bees` (251), `storage` (90), `building_tips` (91). [zip](https://mediafilez.forgecdn.net/files/10130/60/All-the-Mods-10-8.7.zip) |
| Minecolonies Getting Started (MCGS) | 5.1.2 | not recorded | 13 quests, one straight line. CurseForge file 6726081 |

Notes:

- Chubby's Colonies 1.1.1 and Mystical Colonies 2.0.1 use the same colony chapter as MDA. Count MDA, CNLG, Chubby's and Mystical as **one** source.
- MineColonies Official reforged 1.19 and Farmers Colonies 2.0.1 contain no quest files.
- ATM10 has no MineColonies chapter and no Farmer's Delight chapter.
- Homestead and Sunlit Valley are for 1.20.1. They were used for ideas about order and depth, not for ids.
- The quest texts of these packs are not copied here.

## 2. Must fix

No quest is a full hard deadlock: nothing needs an item that is locked in its Age. There are **order traps**: the quest can look impossible, because the thing it needs is in a later quest or is not mentioned.

### 2.1 The citizen limit (the biggest problem)

MineColonies stops growth at a limit that depends on research. Source: `minecolonies-1.1.1445-1.21.1-snapshot.jar`, class `core/colony/managers/CitizenManager`, method `maxCitizensFromResearch`, and `data/minecolonies/researches/effects/citizencapaddition.json`. `maxcitizenpercolony` in the config is 250.

| Research | Limit | Needs | Cost |
|---|---|---|---|
| none | 25 | - | - |
| Outpost | 50 | Residence 4, University 2, Keen | 64 Steak |
| Hamlet | 100 | Residence 5, University 3 | 128 Steak |
| Village | 150 | Town Hall 4, University 4 | 256 Steak |
| City | 250 (500 cut to the config limit) | Town Hall 5, University 5 | 512 Steak |

### 2.2 List

| Key | Problem | Evidence | Fix |
|---|---|---|---|
| `settlement.fifty_citizens` (A5) | Impossible without Outpost, which is not a dependency. The how-to names the wrong research (Village) and the wrong Residence level. | class above | Add dep `settlement.room_to_grow`, new how-to |
| `settlement.seventy_five_citizens` (A7) | Needs Hamlet, not City. Hamlet is not a dependency. | class above | Add dep `settlement.village_charter`, new how-to |
| `settlement.village_charter` (A5) | Hamlet needs a Residence at level 5. The Builder's Hut caps every hut, so this needs Builder's Hut 5. That quest (`settlement.builder_5`) opens in Age 6. The how-to also leaves out the 128 Steak for Hamlet. | `data/minecolonies/researches/civilian/hamlet.json`; `AbstractBuilding.requestWorkOrder` | Move to Age 6, add dep `settlement.builder_5`, new how-to. Move `settlement.town_square` to Age 5 to keep 9 core quests in both Ages |
| `settlement.room_to_grow` (A4) | Outpost needs Residence 4, so Builder's Hut 4, and University 2. Neither is a dependency or in the text. | `researches/civilian/outpost.json` | Add deps `settlement.builder_4` and the new `settlement.beef_line`, new how-to |
| `settlement.university` (A2) | First Aid needs the Town Hall **built** to level 1. No quest asks for that: `settlement.town_hall` only checks that it is placed. | `researches/civilian/firstaid.json` (`single-building` townhall 1) | New core quest `settlement.town_hall_1`, add it as dep |
| `settlement.sugary_bread` (A3) | Wrong ingredients and wrong name. The recipe is 8 Durum and 1 honey bottle for 4 loaves. The game calls it "Sweet Bread". The quest says wheat and sugar. | `data/minecolonies/crafterrecipes/baker/sugary_bread.json` | New goal and how-to |
| `settlement.teaching_masters` (A7) | Higher Learning, More Books and a School at level 3 are missing from the text. Higher Learning allows only **one** child. A team that picks Nurture cannot reach Master. An undo costs an Ancient Tome, which only raiders drop. | `researches/civilian/higherlearning.json` (`exclusiveChildResearch`), `bookworm.json` (School 3) | New core quest `settlement.school` in Age 4 with a warning, add it as dep, new how-to |
| `settlement.home_scrolls` (A9) | The dependency on `settlement.open_nether` is wrong, and so is the note that says More Scrolls is needed. Neither teleport scroll needs research. More Scrolls only opens the guard-help and locate-worker scrolls. | `crafterrecipes/enchanter/scroll_tp.json`, `scroll_area_tp.json` (no `research-id`) | Set dep to `settlement.builder_5`, make it a core quest, delete the note |

Exact changes ("set" gives the new value of each field; "REMOVE FIELD" means delete it):

```json
{"key": "settlement.university", "set": {"howto": "first make sure that the Town Hall is built to level 1: First Aid needs it. Craft a University hut (planks, a Build Tool and two books) and build it. A citizen becomes the researcher. Open the University window, pick the Civilian tree and start First Aid. Research costs are taken from your inventory when you start: here 8 hay bales.", "deps": ["settlement.builder_2", "settlement.town_hall_1"]}}
{"key": "settlement.sugary_bread", "set": {"goal": "have a Bakery at level 3 and 8 Sweet Bread.", "howto": "build a Bakery and upgrade it to level 3. Stock Durum and honey bottles in the Warehouse: 8 durum and 1 honey bottle make 4 loaves. Find durum seeds by breaking tall grass with a hoe in your hand, and let the Farm grow it. Take the Sweet Bread from the baker's hut. Only the colony can make it."}}
{"key": "settlement.room_to_grow", "set": {"deps": ["settlement.university", "settlement.builder_4", "settlement.beef_line"], "howto": "upgrade a Residence to level 3 and research Keen in the Civilian tree (3 books). Upgrade the University to level 2 and a Residence to level 4, then research Outpost: 64 Steak. Outpost raises the limit from 25 to 50 citizens. Without it the town stops growing."}}
{"key": "settlement.fifty_citizens", "set": {"deps": ["settlement.twenty_five_citizens", "settlement.room_to_grow"], "howto": "the research Outpost raises the limit to 50. Residences at level 4 give four beds each, so you need about twelve. More people need more food: upgrade the Farm and add herders. Trains or packages can bring food from other bases to the Freight Depot."}}
{"key": "settlement.village_charter", "set": {"age": 6, "deps": ["settlement.town_hall_4", "settlement.room_to_grow", "settlement.builder_5"], "howto": "with the Builder's Hut at level 5, upgrade a Residence to level 5 and the University to level 3. Research Hamlet: 128 Steak. It raises the limit to 100 citizens. With the Town Hall and the University at level 4, research Village: 256 Steak, for 150 citizens. A Cowhand's Hut and a Create smoker line help."}}
{"key": "settlement.town_square", "set": {"age": 5}}
{"key": "settlement.teaching_masters", "set": {"deps": ["settlement.university_5", "settlement.school"], "howto": "each step needs the one before it. More Books comes from the School quest. Upgrade the School to level 3 and research Bookworm (6 bookshelves). Build the Library (Keen unlocks it), upgrade it to level 3 and research Bachelor (12 bookshelves). With the Library at level 5, research Master: 32 bookshelves."}}
{"key": "settlement.seventy_five_citizens", "set": {"deps": ["settlement.fifty_citizens", "settlement.village_charter"], "howto": "the research Hamlet raises the limit to 100. Residences at level 5 give five beds each, so you need about fifteen. Keep every kitchen supplied and the Mystical Site upgraded so people stay happy. Watch the Town Hall window for unhappy citizens."}}
{"key": "settlement.home_scrolls", "set": {"deps": ["settlement.builder_5"], "optional": "REMOVE FIELD", "note": "REMOVE FIELD", "howto": "build an Enchanter's Tower and upgrade it to level 2. Order the scrolls in the hut's crafting list: three teleport scrolls need 3 paper, a compass and a Build Tool, and the area scroll is made from 3 teleport scrolls. Read a scroll to travel to the Town Hall; the area scroll takes friends next to you along."}}
```

## 3. Should fix

| Key | Problem | Fix |
|---|---|---|
| `settlement.fertile_ground` | The text skips the first two researches and all their costs. Full chain: Biodegradable (64 bone meal), then wheat seeds: Bonemeal 64, Dung 128, Compost 256, Fertilizer 512. | New how-to |
| `settlement.know_the_end` | Costs are missing: 64 Chiseled Stone Bricks, 64 bricks. University 3 is missing. | New how-to |
| `settlement.trading_depot` | Only proves that the depot was crafted and looked at. `trading_floor:money_money_money` proves a real trade. It counts for the player who placed the depot and only while they are near it (class `TFAdvancementBehaviour`). | New tasks, goal and how-to |
| `settlement.precision_factory` | Wrong ingredients. The assembly uses a gold sheet, cogwheel, large cogwheel and iron nugget. No shafts. | New how-to |
| `settlement.gold_storage`, `diamond_storage`, `netherite_storage` | The text skips tiers. A Gold Chest is made from an **Iron** Chest. A Netherite Barrel needs a Diamond **Barrel**, not the chest from the quest before. | New how-tos |
| `settlement.busy_bees`, `simulator`, `modular_hive`, `great_centrifuge` | Item names do not match the game: "Upgrade: Speed", "Upgrade: Anti-Teleportation", "Upgrade: Simulator", "Upgrade: BaBee", "Upgrade: AdultBee", "Upgrade: Filter". Search in EMI fails with the old names. | New how-tos |
| `settlement.city_charter` and all charter texts | The item is called "Steak" in game (`minecraft:cooked_beef`), not "Cooked Beef". | New how-to |
| `settlement.open_nether` | The text does not say where the Ancient Tome and Gilded Blackstone come from. | Add the two recipes of section 5.4, new how-to |
| `settlement.five_star_town` | The Smeltery needs the research Hot!. | Add dep `settlement.hot_research` |
| `settlement.grand_city` | 120 citizens need Village (limit 150). | Add dep `settlement.village_charter` |
| `settlement.station_fair` | Age 10 has only one core quest. This one can be proven and fits the finale. | Make it a core quest |
| `settlement.drawers` | Age 1 would have 10 core quests with the new Town Hall quest. | Make it optional |

```json
{"key": "settlement.gold_storage", "set": {"howto": "craft a Sophisticated Storage chest, upgrade it to an Iron Chest, then to a Gold Chest with 8 gold ingots (press R on each). To upgrade a chest that is already placed, craft the tier upgrades in the same order and right-click the chest with them: the items stay inside."}}
{"key": "settlement.trading_depot", "set": {"goal": "craft a Trading Depot and let it make one trade.", "howto": "craft it from a Depot and two electron tubes. Place it yourself next to a villager's job block and feed it the items for a trade: the villager trades by himself during his working hours. Belts or funnels can feed and empty the depot. Stay near it until the first trade is done.", "tasks": [{"type": "item", "item": "trading_floor:trading_depot"}, {"type": "advancement", "advancement": "trading_floor:money_money_money"}]}}
{"key": "settlement.precision_factory", "set": {"howto": "craft the hut from a Deployer, a Builder's Hut and a Mechanical Press, and build it. Its worker assembles Precision Mechanisms and keeps a stock in the hut. Stock the Warehouse with gold sheets, cogwheels, large cogwheels and iron nuggets."}}
{"key": "settlement.diamond_storage", "set": {"howto": "upgrade a Gold Chest with diamonds (press R on the Diamond Chest), or right-click a placed Gold Chest with a gold-to-diamond tier upgrade. Put it in the town's storage room for bulk goods."}}
{"key": "settlement.busy_bees", "set": {"goal": "craft an \"Upgrade: Speed\" for a beehive.", "howto": "craft an Upgrade Base from sticks, emeralds, a diamond and a honeycomb. Craft \"Upgrade: Speed\" from the base, clocks and honeycomb blocks. Right-click an Advanced Beehive to open it and put the upgrade in: the bees work faster."}}
{"key": "settlement.netherite_storage", "set": {"howto": "a barrel goes through every tier: iron, gold, diamond, then netherite. Upgrade a Diamond Barrel with a netherite ingot (press R on the Netherite Barrel), or right-click a placed Diamond Barrel with the netherite tier upgrade. It holds the most of all tiers."}}
{"key": "settlement.open_nether", "set": {"note": "&7Optional: the Ancient Tome drops from raiders that attack the colony, or craft it. Gilded Blackstone comes from bastions, or craft it.", "howto": "build an Enchanter's Tower at level 3. Research More Scrolls: 64 paper, 64 lapis and an Ancient Tome. Raiders drop the tome; you can also craft it (press R on it). Then research Open the Nether: 3 Gilded Blackstone, from bastions or crafted."}}
{"key": "settlement.fertile_ground", "set": {"howto": "five steps in the Technology tree, one after the other. Biodegradable (64 bone meal) and Bonemeal (64 wheat seeds) need a Farm at level 3, Dung needs level 4 and Compost needs level 5. With a Smeltery at level 3 and the University at level 5, research Fertilizer: 512 wheat seeds. The University window shows the cost of each step."}}
{"key": "settlement.simulator", "set": {"howto": "craft \"Upgrade: Anti-Teleportation\" from an Upgrade Base, ender pearls and honeycomb blocks. Then craft \"Upgrade: Simulator\" from it, ender pearls, blaze rods and honeycomb blocks. Bees in a simulated hive work without flying out."}}
{"key": "settlement.modular_hive", "set": {"howto": "craft \"Upgrade: BaBee\" from an Upgrade Base, flowers and honeycomb blocks, and turn it into \"Upgrade: AdultBee\". Craft Scented Planks from wax, Honey Jelly and planks. Combine the Simulator, the AdultBee upgrade, iron bars, an Advanced Beehive and Scented Planks into the core. EMI shows the hive shape."}}
{"key": "settlement.know_the_end", "set": {"howto": "with a Mine at level 3, research Stone Cake (64 Chiseled Stone Bricks) and build a Stonemason's Hut. Research The Flintstones (64 bricks). With a Bakery at level 3 and the University at level 3, research Know the End: 64 Chorus Fruit from the End islands. It teaches the baker Chorus Bread, which opens in Age 9."}}
{"key": "settlement.great_centrifuge", "set": {"howto": "craft an Inactive Dragon Egg from 8 Draconic Chunks around an egg. Craft \"Upgrade: Filter\". Combine 4 netherite ingots, the filter, the egg, a Centrifuge and 2 wax blocks into the core. Build it next to the bee yard and feed it combs by belt."}}
{"key": "settlement.station_fair", "set": {"optional": "REMOVE FIELD", "note": "REMOVE FIELD"}}
{"key": "settlement.city_charter", "set": {"howto": "with the Town Hall and the University at level 5, research City in the Civilian tree: 512 Steak. It raises the limit to 250 citizens. Set up a cow farm and a smoker line early, and ask everyone to bring beef."}}
{"key": "settlement.five_star_town", "set": {"deps": ["settlement.town_hall_5", "settlement.hot_research"]}}
{"key": "settlement.drawers", "set": {"optional": true}}
{"key": "settlement.grand_city", "set": {"deps": ["settlement.hundred_citizens", "settlement.village_charter"]}}
```

### Checked and correct

- All 80 quests: every item id, hut, building name and research exists. Every hut can be crafted in its Age.
- `settlement.twenty_five_citizens`: 25 is exactly the limit without research.
- `settlement.hundred_citizens`: fits the Hamlet limit of 100.
- The Supply Camp contains a Town Hall and a Build Tool. Four citizens arrive.
- Tavern has at most 3 levels. Most Create factories have 3, the Industrial Complex has 5, Dock, Elevator and Horse Station have 1. No quest asks for more.
- Plain honeycomb always gives wax in the centrifuge.
- Draconic bees can be reached from Age 8.
- `settlement.mystical_site`, `rails`, `stock_tablets`, `allied_towns` and `hot_research` match their research files.

### Donations in `ages.json`

Checked with the recipe script: bread, honeycomb, vegetable soup, pumpkin pie, beef stew, emerald, chicken soup, golden apple, End Stone Bricks, End Rod, cake, spyglass and track. None of these items or their ingredients is locked in the Age that has to hand it in. No change needed.

Tip for the 16 honeycombs of Age 3: the donation and `settlement.centrifuge` both use them up. The quest text already warns about this.

### Do not use these advancements as gates

- `minecolonies:.../colony_population_*` fires only when a child is born, not when a visitor is recruited. MDA uses it as a gate. Keep our `citizens` metric.
- All MineColonies advancements go only to the owner and officers who are online. `settlement.town_hall` uses one, so keep the text about making everyone an officer, and let the owner place the hall.

## 4. Comparison

### 4.1 By topic

| Topic | Other packs | Ours (80) | Verdict |
|---|---|---|---|
| First camp and food | Homestead: about 24 small steps (torches, stone tools, 8 of each crop, meat). ATM10: seeds, wheat, bread, lead, shears, milk, eggs | campfire, bread, kitchen, drawers (4) | **enough**. Vanilla basics need no more |
| Founding the colony | MDA: styles, camp or ship, Build Tool, Town Hall, builder. MCGS: the same in one line | camp, hall, builder (3) | **thin**. Town Hall level 1 is missing |
| Housing and citizens | MCGS: 3 residences before the mine. MDA: residence, tavern, population 5/10/25/50/75 | tavern, 10/15/25/50/75/100/120 (8), charters (3) | **enough**. Best part of our path after the limit fix |
| Gatherers | MDA: forester, miner, fisher, farmer each get a quest, and they come first | miner 2 (A3), fisher 3 (A4) | **missing** farm, forester and herders |
| Crafters | MDA: sawmill, composter, stonemason, crusher, sifter, smeltery 1/3/5, blacksmith, dyer, florist. CNLG adds 10 more | smeltery only, at level 5 in A10 | **missing** |
| Food chain of the colony | MDA: cook, baker, kitchen, first meal | dining hall, baker 3/4/5, chef (6) | **enough**, richer than MDA |
| Military | MDA: guard tower, barracks, archery, academy, army of 8/30/80 | none | **missing**, but the owner dislikes combat. Two optional quests are enough |
| Health and graves | MDA: hospital, graveyard, burial, resurrection | none | **thin**. One hospital quest |
| Education and research | MDA: university, library. CNLG adds school | university 1/5, library 5 and 18 researches | **enough**. School is missing |
| Logistics and Create | MDA: warehouse, courier, postbox and stash. No Create link | warehouse 1/5, freight depot 1/3, rails, 6 Create huts, Foremen's Hut | **enough**, unique to our pack. Postbox and stash are missing |
| Bees | ATM10: 251. Bee cage, hive, nests, upgrades, then one quest per bee | 9 | **thin** at the start. Bee Cage and safe harvest are missing. Do not copy one quest per bee |
| Cooking | Homestead: 19 in one line: straw, 5 crops, tools, soup, eggs, rich soil, compost, stews, feast, pie, 64 of two meals, crates, full kitchen | kitchen, feast, server feast, fair (4) | **thin**. Knife, straw, rich soil and crates are missing |
| Trading and villagers | Sunlit Valley: 14 (friendship, optional). MDA: none | trading depot (1) | **thin** |
| Building and decoration | ATM10: 91 tips by tool. Homestead: checkmark ideas | market street, town square, End quarter, lamps, landing pad (5) | **enough** |
| Storage | ATM10: 90, mostly optional upgrades. Homestead: 10 | 6 | **enough** for one path |

### 4.2 Order in the colony packs and in ours

| Step | MDA | Ours today | Ours with this report |
|---|---|---|---|
| 1 | camp or ship | camp | camp |
| 2 | Town Hall, builder | Town Hall, builder | Town Hall, builder, **Town Hall level 1** |
| 3 | farmer, forester, fisher, miner | tavern | tavern, farm, forester, fisher |
| 4 | residence, tavern | 10 citizens | 10 citizens |
| 5 | warehouse, courier | Builder 2, university, warehouse | same, plus guard tower |
| 6 | cook, baker, herders | dining hall, windmill | same; beef line in Age 4 |
| 7 | university, sawmill and other crafters | Builder 3, Town Hall 3, bakery, mine | same; school and crafters in Age 4 |
| 8 | hospital, graveyard, library, mystical site | later Ages | hospital in Age 3, rest as today |

### 4.3 Patterns they use and we do not

- **Useful rewards.** MDA gives the hut or tool for the next step. Homestead gives the next ingredient. Our spec has no reward field, so this is only a hint for the owner.
- **Tool quests.** MDA teaches Clipboard, Resource Scroll, Builder's Goggles and Postbox early. New players need these more than another hut.
- **Teach a recipe.** MDA has a quest for teaching a hut its first recipe. We put this into the text of `settlement.crafters_row`.
- **Two small tasks before one big one.** Homestead asks for one soup, then later for 64 meals.
- **Collections.** Homestead and Sunlit Valley close a chapter with a full set (all crates, all crops). We use this for `settlement.full_pantry` and `settlement.master_chef`.
- **Jokes.** MDA has small optional quests like rotten flesh for citizens.

## 5. Structures, trades, bees and loot

### 5.1 Structure tasks

The settlement path has **no** structure task. Nothing to repair here.

`kubejs/data/shared_ages/tags/worldgen/structure/villages.json` was checked for `adventure.village`, because this path needs villagers.

| Mod | Covered |
|---|---|
| Vanilla | all 5 village types |
| ChoiceTheorem's Overhauled Village | all sizes of all 21 variants |
| Biomes We've Gone | all 6, the swamp village by its own id |
| Dungeons and Taverns | birch, jungle, swamp |
| Create Mini Sky Village | yes |

Left out on purpose and correct: Dungeons Arise bandit and mushroom village, Incendium piglin village, Nova hamlet. They have no normal villagers.

`ctov:village_underground` is in the tag, but the mod's config does not enable it. That does no harm.

**Change to `villages.json`: none.**

### 5.2 One change for the Adventure path

`adventure.illager_holds` accepts only `minecraft:pillager_outpost`. ChoiceTheorem's adds 11 more outposts, which look the same to players but do not count. Add this to `tools/quests/spec/structure_tags.json` and point the task to `#shared_ages:outposts`:

```json
"outposts": ["#minecraft:pillager_outpost", "#ctov:pillager_outpost"]
```

Both tags were found in the jars. `structure_tags.json` already uses tags this way (for example `#minecraft:village`).

### 5.3 Villagers and bees

- Not every village has every job block. A cauldron for the leatherworker is missing almost everywhere. The Forgotten, Pumpkin Patch and Swamp villages of Biomes We've Gone lack the lectern and several more. Savanna villages of ChoiceTheorem's lack a loom, desert ones a cartography table.
- So no quest should ask for a profession that the next village must have. Tell players to place their own job block. Our quests do this right.
- Bee nests for `settlement.bee_hive`: the text is right for plain bees.
- Draconic bees: `productivebees` file `bee_spawning/draconic_obsidian_nest.json`. The obsidian nest must be in an End biome. It needs dragon's breath. One comb gives Draconic Dust with a 30 % chance, and 9 dust make one chunk. Two chunks need about 60 combs. This is slow but fits Age 9.
- Useful calm structures of IDAS: Beekeeper's House, Farmhouse, Fisherman's Lodge, Pumpkin Cafe. They are small and rare. Do not make them core tasks.

### 5.4 Ancient Tome without combat

Only MineColonies raiders drop `minecolonies:ancienttome` (18 loot tables under `data/minecolonies/loot_table/entities/`). It is needed for `settlement.open_nether` and to undo a research. Gilded Blackstone comes from bastions and a few Incendium chests. Add two recipes.

New file `kubejs/data/shared_ages/recipe/ancient_tome.json`:

```json
{
  "type": "minecraft:crafting_shaped",
  "category": "misc",
  "pattern": ["ELE", "LBL", "ELE"],
  "key": {
    "E": { "item": "minecraft:emerald" },
    "L": { "item": "minecraft:lapis_block" },
    "B": { "item": "minecraft:book" }
  },
  "result": { "id": "minecolonies:ancienttome", "count": 1 }
}
```

New file `kubejs/data/shared_ages/recipe/gilded_blackstone.json`:

```json
{
  "type": "minecraft:crafting_shaped",
  "category": "building",
  "pattern": ["NNN", "NBN", "NNN"],
  "key": {
    "N": { "item": "minecraft:gold_nugget" },
    "B": { "item": "minecraft:blackstone" }
  },
  "result": { "id": "minecraft:gilded_blackstone", "count": 1 }
}
```

If the owner prefers loot over a recipe, use LootJS in `kubejs/server_scripts/`. The method names were checked in `lootjs-neoforge-1.21.1-3.7.0.jar`. The script was not run `[unverified]`.

```js
LootJS.modifiers(event => {
  event.addTableModifier('minecraft:chests/simple_dungeon').randomChance(0.15).addLoot('minecolonies:ancienttome')
  event.addTableModifier('minecraft:chests/village/village_cartographer').randomChance(0.25).addLoot('minecolonies:ancienttome')
})
```

No other loot or trade change is needed.

## 6. New quest proposals

Pack rule: 7 to 9 core quests per Age, 5 to 7 in Ages 9 and 10. Result with the fixes above:

| Age | Core now | Core after | Optional now | Optional after |
|---|---|---|---|---|
| 1 | 9 | 9 | 0 | 4 |
| 2 | 9 | 9 | 0 | 3 |
| 3 | 9 | 9 | 0 | 2 |
| 4 | 7 | 9 | 0 | 2 |
| 5 | 9 | 9 | 0 | 4 |
| 6 | 9 | 9 | 2 | 4 |
| 7 | 8 | 8 | 0 | 1 |
| 8 | 7 | 7 | 0 | 1 |
| 9 | 4 | 6 | 2 | 1 |
| 10 | 1 | 5 | 4 | 5 |


| Age | Key | Mark | Tasks | Where the idea comes from |
|---|---|---|---|---|
| 1 | `settlement.town_hall_1` | core | Town Hall, level 1 | gap in our own path |
| 1 | `settlement.first_farm` | optional side quest | Farm, level 1 | MDA, MCGS |
| 1 | `settlement.first_jobs` | optional side quest | Forester's Hut, level 1; Fisher's Hut, level 1 | MDA, MCGS |
| 1 | `settlement.straw_and_steel` | optional side quest | farmersdelight:main/craft_knife; farmersdelight:main/harvest_straw | Homestead |
| 2 | `settlement.town_tools` | optional side quest | minecolonies:clipboard; minecolonies:resourcescroll | MDA |
| 2 | `settlement.honey_harvest` | optional side quest | minecraft:husbandry/safely_harvest_honey; productivebees:bee_cage | ATM10 |
| 2 | `settlement.night_watch` | optional side quest | Guard Tower, level 1 | MDA |
| 3 | `settlement.black_gold` | optional side quest | farmersdelight:main/get_rich_soil | Homestead |
| 3 | `settlement.hospital` | optional side quest | Research: Stamina; Hospital, level 1 | MDA |
| 4 | `settlement.beef_line` | core | Cowhand's Hut, level 2; minecraft:cooked_beef x64 | MDA herders; our charter costs |
| 4 | `settlement.school` | core | Research: Higher Learning; School, level 1; Research: More Books | CNLG; fixes the Master trap |
| 4 | `settlement.crafters_row` | optional side quest | Sawmill, level 1; Blacksmith's Hut, level 1 | MDA, CNLG |
| 4 | `settlement.post_office` | optional side quest | minecolonies:blockpostbox; minecolonies:blockstash | MDA |
| 5 | `settlement.barnyard` | optional side quest | Shepherd's Hut, level 1; Cowhand's Hut, level 1; Chicken hut, level 1; Pig hut, level 1; Rabbit Hutch, level 1 | MDA |
| 5 | `settlement.compost_heap` | optional side quest | Research: Biodegradable; Composter's Hut, level 1 | MDA |
| 5 | `settlement.smelter` | optional side quest | Smeltery, level 3 | MDA |
| 5 | `settlement.create_farm` | optional side quest | Create Farm, level 1; Create Tree Farm, level 1 | our own Create huts |
| 6 | `settlement.drop_shipper` | optional side quest | trading_floor:drop_shipper | our own mod |
| 6 | `settlement.barracks` | optional side quest | Research: Tactic Training; Barracks, level 1 | MDA |
| 7 | `settlement.steam_quarter` | optional side quest | Steam Power Plant, level 3 | our own Create huts |
| 8 | `settlement.dock_and_stable` | optional side quest | Dock, level 1; Horse Station, level 1 | our own Create huts |
| 9 | `settlement.town_lift` | core | Colony Elevator, level 1 | our own Create huts |
| 10 | `settlement.work_for_all` | core | Farm, level 5; Forester's Hut, level 5; Mine, level 5; Cowhand's Hut, level 5 | MDA (high hut levels) |
| 10 | `settlement.full_pantry` | core | farmersdelight:carrot_crate x4; farmersdelight:potato_crate x4; farmersdelight:beetroot_crate x4; farmersdelight:cabbage_crate x4; farmersdelight:tomato_crate x4; farmersdelight:onion_crate x4; farmersdelight:rice_bag x4 | Homestead |
| 10 | `settlement.old_school` | core | School, level 5; Hospital, level 5 | CNLG |
| 10 | `settlement.master_chef` | optional side quest | farmersdelight:main/master_chef | Homestead, Sunlit Valley |
| 10 | `settlement.emerald_empire` | optional side quest | trading_floor:happy_jeff | our own mod |


Full JSON, ready for `settlement.json`. Quests with `"optional": true` are optional side quests, the others are core.

```json
[
  {"key": "settlement.town_hall_1", "age": 1, "title": "Cut the ribbon", "goal": "have the Town Hall at level 1.", "howto": "placing the Town Hall only founds the colony: the building itself must still be built. Right-click the Town Hall block and press Build. The builder needs a finished Builder's Hut first. Level 1 opens the first research, so do not skip it.", "points": 20, "icon": "minecolonies:blockhuttownhall", "deps": ["settlement.builder"], "tasks": [{"type": "colony", "metric": "building", "building": "townhall", "value": 1, "title": "Town Hall, level 1", "icon": "minecolonies:blockhuttownhall"}]},
  {"key": "settlement.first_farm", "age": 1, "title": "Field work", "goal": "have a Farm at level 1.", "howto": "craft a Farm hut (planks, a Build Tool and a wooden hoe) and build it. Craft a Field (a hay bale, leather and sticks), place it on open land next to water and right-click it to choose the crop and the size. Then pick the Field in the Farm window. The farmer asks for a hoe and seeds.", "points": 20, "icon": "minecolonies:blockhutfarmer", "deps": ["settlement.builder"], "tasks": [{"type": "colony", "metric": "building", "building": "farmer", "value": 1, "title": "Farm, level 1", "icon": "minecolonies:blockhutfarmer"}], "optional": true},
  {"key": "settlement.first_jobs", "age": 1, "title": "Help wanted", "goal": "have a Forester's Hut and a Fisher's Hut at level 1.", "howto": "craft both huts (press R on them) and build them: the Forester's Hut near trees, the Fisher's Hut at a lake or river. The forester plants new trees by himself. Hand both workers a tool when they ask for one. Now logs and fish arrive without you.", "points": 20, "icon": "minecolonies:blockhutlumberjack", "deps": ["settlement.builder"], "tasks": [{"type": "colony", "metric": "building", "building": "lumberjack", "value": 1, "title": "Forester's Hut, level 1", "icon": "minecolonies:blockhutlumberjack"}, {"type": "colony", "metric": "building", "building": "fisherman", "value": 1, "title": "Fisher's Hut, level 1", "icon": "minecolonies:blockhutfisherman"}], "optional": true},
  {"key": "settlement.straw_and_steel", "age": 1, "title": "Straw and steel", "goal": "craft a knife and cut straw with it.", "howto": "craft a Flint Knife from one flint and one stick. Cut tall grass with the knife in your hand: it drops Straw. Straw makes rope, baskets and compost. The knife also works on the Cutting Board.", "points": 10, "icon": "farmersdelight:flint_knife", "deps": ["settlement.kitchen"], "tasks": [{"type": "advancement", "advancement": "farmersdelight:main/craft_knife"}, {"type": "advancement", "advancement": "farmersdelight:main/harvest_straw"}], "optional": true},
  {"key": "settlement.town_tools", "age": 2, "title": "The mayor's desk", "goal": "craft a Clipboard and a Resource Scroll.", "howto": "each needs a Build Tool, sticks and leather. Right-click the Town Hall with the Clipboard: it then lists every open request of the colony. Right-click a Builder's Hut with the Resource Scroll: it then lists what that builder still needs. Keep both in your backpack.", "points": 10, "icon": "minecolonies:clipboard", "deps": ["settlement.builder"], "tasks": [{"type": "item", "item": "minecolonies:clipboard"}, {"type": "item", "item": "minecolonies:resourcescroll"}], "optional": true},
  {"key": "settlement.honey_harvest", "age": 2, "title": "Smoke and honey", "goal": "take honey from a hive without making the bees angry, and craft a Bee Cage.", "howto": "put a lit Campfire under a full hive and right-click the hive with a glass bottle: the smoke keeps the bees calm. Craft a Bee Cage from the honey bottle and planks (press R on it). Right-click a bee with the cage to carry it home.", "points": 10, "icon": "minecraft:honey_bottle", "deps": ["settlement.bee_hive"], "tasks": [{"type": "advancement", "advancement": "minecraft:husbandry/safely_harvest_honey"}, {"type": "item", "item": "productivebees:bee_cage"}], "optional": true},
  {"key": "settlement.night_watch", "age": 2, "title": "First on the wall", "goal": "have a Guard Tower at level 1.", "howto": "craft a Guard Tower hut (planks, a Build Tool and a bow) and build it at the edge of town. The guard fights the monsters and raiders, so you do not have to. Open the hut window to choose a knight or an archer and to set the patrol.", "points": 20, "icon": "minecolonies:blockhutguardtower", "deps": ["settlement.builder"], "tasks": [{"type": "colony", "metric": "building", "building": "guardtower", "value": 1, "title": "Guard Tower, level 1", "icon": "minecolonies:blockhutguardtower"}], "optional": true},
  {"key": "settlement.black_gold", "age": 3, "title": "Black gold", "goal": "make Rich Soil.", "howto": "craft Organic Compost from dirt, straw, bone meal and either rotten flesh or tree bark (press R on it). Place it next to water and mushrooms and wait: it turns into Rich Soil. Dig it up with a shovel. Crops grow faster on it, and mushrooms become whole colonies.", "points": 10, "icon": "farmersdelight:rich_soil", "deps": ["settlement.straw_and_steel"], "tasks": [{"type": "advancement", "advancement": "farmersdelight:main/get_rich_soil"}], "optional": true},
  {"key": "settlement.hospital", "age": 3, "title": "House calls", "goal": "finish the research Stamina and have a Hospital at level 1.", "howto": "in the University, Civilian tree, start Stamina: it costs one carrot. Craft the Hospital hut (planks, a Build Tool and a carrot) and build it. The healer treats hurt and sick citizens and asks for the cures. Sick citizens do not work, so build it before the town grows.", "points": 20, "icon": "minecolonies:blockhuthospital", "deps": ["settlement.university"], "tasks": [{"type": "colony", "metric": "research", "research": "minecolonies:civilian/stamina", "title": "Research: Stamina", "icon": "minecraft:carrot"}, {"type": "colony", "metric": "building", "building": "hospital", "value": 1, "title": "Hospital, level 1", "icon": "minecolonies:blockhuthospital"}], "optional": true},
  {"key": "settlement.beef_line", "age": 4, "title": "The beef line", "goal": "have a Cowhand's Hut at level 2 and 64 Steaks.", "howto": "craft a Cowhand's Hut (planks, a Build Tool and raw beef) and build it. Lead two cows into the pen and stock wheat: the cowhand breeds them. Cook the beef in a smoker or with a Create fan over fire. The charter research eats beef: 64 for Outpost, 128 for Hamlet, 256 for Village and 512 for City.", "points": 20, "icon": "minecraft:cooked_beef", "deps": ["settlement.builder_3"], "tasks": [{"type": "colony", "metric": "building", "building": "cowboy", "value": 2, "title": "Cowhand's Hut, level 2", "icon": "minecolonies:blockhutcowboy"}, {"type": "item", "item": "minecraft:cooked_beef", "count": 64}]},
  {"key": "settlement.school", "age": 4, "title": "First day of school", "goal": "finish the researches Higher Learning and More Books and have a School.", "howto": "upgrade a Residence to level 3 and research Higher Learning in the Civilian tree (3 books). Build the School. With the University at level 2, research More Books (6 books). Do not start Nurture: you can only take one of the two, and the way to the Master research goes through More Books.", "points": 20, "icon": "minecolonies:blockhutschool", "deps": ["settlement.university", "settlement.builder_3"], "tasks": [{"type": "colony", "metric": "research", "research": "minecolonies:civilian/higherlearning", "title": "Research: Higher Learning", "icon": "minecraft:book"}, {"type": "colony", "metric": "building", "building": "school", "value": 1, "title": "School, level 1", "icon": "minecolonies:blockhutschool"}, {"type": "colony", "metric": "research", "research": "minecolonies:civilian/morebooks", "title": "Research: More Books", "icon": "minecraft:bookshelf"}]},
  {"key": "settlement.crafters_row", "age": 4, "title": "Crafters' row", "goal": "have a Sawmill and a Blacksmith's Hut.", "howto": "with a Forester's Hut at level 3, research Woodwork (64 planks) and build the Sawmill. With a Mine at level 3, research Hitting Iron (one anvil) and build the Blacksmith's Hut. Teach them recipes in the hut window: they then craft planks, tools and parts whenever the builder asks.", "points": 20, "icon": "minecolonies:blockhutsawmill", "deps": ["settlement.hot_research"], "tasks": [{"type": "colony", "metric": "building", "building": "sawmill", "value": 1, "title": "Sawmill, level 1", "icon": "minecolonies:blockhutsawmill"}, {"type": "colony", "metric": "building", "building": "blacksmith", "value": 1, "title": "Blacksmith's Hut, level 1", "icon": "minecolonies:blockhutblacksmith"}], "optional": true},
  {"key": "settlement.post_office", "age": 4, "title": "The post office", "goal": "craft a Postbox and a Stash.", "howto": "both are made from chests, planks and a Build Tool. Place them inside the colony. At the Postbox you order items from the Warehouse and a courier brings them. Whatever you throw into the Stash is carried back to the Warehouse.", "points": 10, "icon": "minecolonies:blockpostbox", "deps": ["settlement.warehouse"], "tasks": [{"type": "item", "item": "minecolonies:blockpostbox"}, {"type": "item", "item": "minecolonies:blockstash"}], "optional": true},
  {"key": "settlement.barnyard", "age": 5, "title": "The whole barnyard", "goal": "have a hut for sheep, cows, chickens, pigs and rabbits.", "howto": "build a Shepherd's Hut, a Cowhand's Hut, a Chicken Farmer's Hut, a Swineherd's Hut and a Rabbit Hutch. Bring two animals into each pen and stock their feed in the Warehouse. The town then has wool, leather, eggs, feathers and meat of its own.", "points": 20, "icon": "minecolonies:blockhutshepherd", "deps": ["settlement.beef_line"], "tasks": [{"type": "colony", "metric": "building", "building": "shepherd", "value": 1, "title": "Shepherd's Hut, level 1", "icon": "minecolonies:blockhutshepherd"}, {"type": "colony", "metric": "building", "building": "cowboy", "value": 1, "title": "Cowhand's Hut, level 1", "icon": "minecolonies:blockhutcowboy"}, {"type": "colony", "metric": "building", "building": "chickenherder", "value": 1, "title": "Chicken hut, level 1", "icon": "minecolonies:blockhutchickenherder"}, {"type": "colony", "metric": "building", "building": "swineherder", "value": 1, "title": "Pig hut, level 1", "icon": "minecolonies:blockhutswineherder"}, {"type": "colony", "metric": "building", "building": "rabbithutch", "value": 1, "title": "Rabbit Hutch, level 1", "icon": "minecolonies:blockhutrabbithutch"}], "optional": true},
  {"key": "settlement.compost_heap", "age": 5, "title": "Nothing goes to waste", "goal": "finish the research Biodegradable and have a Composter's Hut.", "howto": "with a Farm at level 3, research Biodegradable in the Technology tree: 64 bone meal. Build the Composter's Hut. The worker turns spare food and plants into compost, which helps the farmer. This is also the first step to the Fertilizer research of Age 7.", "points": 20, "icon": "minecolonies:blockhutcomposter", "deps": ["settlement.first_farm", "settlement.university"], "tasks": [{"type": "colony", "metric": "research", "research": "minecolonies:technology/biodegradable", "title": "Research: Biodegradable", "icon": "minecraft:bone_meal"}, {"type": "colony", "metric": "building", "building": "composter", "value": 1, "title": "Composter's Hut, level 1", "icon": "minecolonies:blockhutcomposter"}], "optional": true},
  {"key": "settlement.smelter", "age": 5, "title": "Molten core", "goal": "have a Smeltery at level 3.", "howto": "the research Hot! unlocks the Smeltery. Craft the hut (planks, a Build Tool and an iron ingot), build it and upgrade it to level 3. Couriers bring it ore and fuel. The Fertilizer and Glassblower research ask for this level.", "points": 20, "icon": "minecolonies:blockhutsmeltery", "deps": ["settlement.hot_research"], "tasks": [{"type": "colony", "metric": "building", "building": "smeltery", "value": 3, "title": "Smeltery, level 3", "icon": "minecolonies:blockhutsmeltery"}], "optional": true},
  {"key": "settlement.create_farm", "age": 5, "title": "Harvest by machine", "goal": "have a Create Farm and a Create Tree Farm in the colony.", "howto": "craft the Create Farm hut (Andesite Casing, planks and a wooden hoe) and the Create Tree Farm hut (a Mechanical Saw, Andesite Casing, planks and a sapling). Build both. The workers run Create harvesters and saws and fill the Warehouse with crops and logs.", "points": 20, "icon": "coloniescreate:blockhutcreatefarm", "deps": ["settlement.cobble_factory"], "tasks": [{"type": "colony", "metric": "building", "building": "createfarm", "value": 1, "title": "Create Farm, level 1", "icon": "coloniescreate:blockhutcreatefarm"}, {"type": "colony", "metric": "building", "building": "treefarm", "value": 1, "title": "Create Tree Farm, level 1", "icon": "coloniescreate:blockhuttreefarm"}], "optional": true},
  {"key": "settlement.drop_shipper", "age": 6, "title": "Emerald machine", "goal": "earn 64 emeralds with one Trading Depot.", "howto": "place the Trading Depot yourself next to a villager's job block and feed it by belt with something your factory makes too much of. Take the emeralds out with a funnel. The game counts for the player who placed the depot, so stay near it until the message appears.", "points": 20, "icon": "minecraft:emerald", "deps": ["settlement.trading_depot"], "tasks": [{"type": "advancement", "advancement": "trading_floor:drop_shipper"}], "optional": true},
  {"key": "settlement.barracks", "age": 6, "title": "Call to arms", "goal": "finish the research Tactic Training and have Barracks at level 1.", "howto": "upgrade a Guard Tower to level 3 and research Tactic Training in the Combat tree: 3 iron blocks. Build the Barracks with their towers on flat land. More guards mean that raids end without your help. Feed the guards and give them armour.", "points": 20, "icon": "minecolonies:blockhutbarracks", "deps": ["settlement.night_watch", "settlement.university"], "tasks": [{"type": "colony", "metric": "research", "research": "minecolonies:combat/tactictraining", "title": "Research: Tactic Training", "icon": "minecraft:iron_block"}, {"type": "colony", "metric": "building", "building": "barracks", "value": 1, "title": "Barracks, level 1", "icon": "minecolonies:blockhutbarracks"}], "optional": true},
  {"key": "settlement.steam_quarter", "age": 7, "title": "Steam quarter", "goal": "have a Steam Power Plant at level 3.", "howto": "craft the Steam Power Plant hut from a Steam Engine, a Builder's Hut, a Fluid Tank and planks. Build it near water and upgrade it to level 3. Its worker keeps the boiler running. It makes a great skyline next to the Industrial Complex.", "points": 20, "icon": "coloniescreate:blockhutsteamplant", "deps": ["settlement.industrial_complex"], "tasks": [{"type": "colony", "metric": "building", "building": "steamplant", "value": 3, "title": "Steam Power Plant, level 3", "icon": "coloniescreate:blockhutsteamplant"}], "optional": true},
  {"key": "settlement.dock_and_stable", "age": 8, "title": "All aboard, all astride", "goal": "have a Dock and a Horse Station in the colony.", "howto": "craft the Dock hut (a Builder's Hut, a barrel, a boat and planks) and build it at the water. Craft the Horse Station hut (a Builder's Hut, a hay bale, a lead and planks) and build it at the main road. Both have only one level.", "points": 20, "icon": "coloniescreate:blockhutdock", "deps": ["settlement.harbour"], "tasks": [{"type": "colony", "metric": "building", "building": "dock", "value": 1, "title": "Dock, level 1", "icon": "coloniescreate:blockhutdock"}, {"type": "colony", "metric": "building", "building": "horsestation", "value": 1, "title": "Horse Station, level 1", "icon": "coloniescreate:blockhuthorsestation"}], "optional": true},
  {"key": "settlement.town_lift", "age": 9, "title": "Going up", "goal": "have a Colony Elevator.", "howto": "craft the Colony Elevator hut from an Elevator Pulley, a Builder's Hut, Andesite Casing and planks, and let the builder build it. Place it where the town meets the sky port, so that crews and guests ride up to the airships.", "points": 20, "icon": "coloniescreate:blockhutelevator", "deps": ["settlement.builder_5"], "tasks": [{"type": "colony", "metric": "building", "building": "elevator", "value": 1, "title": "Colony Elevator, level 1", "icon": "coloniescreate:blockhutelevator"}]},
  {"key": "settlement.work_for_all", "age": 10, "title": "Work for all", "goal": "have a Farm, a Forester's Hut, a Mine and a Cowhand's Hut at level 5.", "howto": "press Upgrade at each hut block. A level 5 Farm works more fields and a level 5 Mine digs at full depth. Put glass, stone and planks into the Warehouse first, and let two builders share the list.", "points": 20, "icon": "minecolonies:blockhutfarmer", "deps": ["settlement.builder_5", "settlement.beef_line"], "tasks": [{"type": "colony", "metric": "building", "building": "farmer", "value": 5, "title": "Farm, level 5", "icon": "minecolonies:blockhutfarmer"}, {"type": "colony", "metric": "building", "building": "lumberjack", "value": 5, "title": "Forester's Hut, level 5", "icon": "minecolonies:blockhutlumberjack"}, {"type": "colony", "metric": "building", "building": "miner", "value": 5, "title": "Mine, level 5", "icon": "minecolonies:blockhutminer"}, {"type": "colony", "metric": "building", "building": "cowboy", "value": 5, "title": "Cowhand's Hut, level 5", "icon": "minecolonies:blockhutcowboy"}]},
  {"key": "settlement.full_pantry", "age": 10, "title": "The full pantry", "goal": "store 4 crates each of carrots, potatoes, beetroot, cabbage, tomatoes and onions and 4 Bags of Rice.", "howto": "craft 9 of one crop into a crate or a bag. Split the crops in chat: each task is done when one player holds all 4. Then stack the crates in the market hall: they are also good decoration.", "points": 20, "icon": "farmersdelight:tomato_crate", "deps": ["settlement.server_feast"], "tasks": [{"type": "item", "item": "farmersdelight:carrot_crate", "count": 4}, {"type": "item", "item": "farmersdelight:potato_crate", "count": 4}, {"type": "item", "item": "farmersdelight:beetroot_crate", "count": 4}, {"type": "item", "item": "farmersdelight:cabbage_crate", "count": 4}, {"type": "item", "item": "farmersdelight:tomato_crate", "count": 4}, {"type": "item", "item": "farmersdelight:onion_crate", "count": 4}, {"type": "item", "item": "farmersdelight:rice_bag", "count": 4}]},
  {"key": "settlement.old_school", "age": 10, "title": "Class reunion", "goal": "have a School and a Hospital at level 5.", "howto": "press Upgrade at both hut blocks. At level 5 the School teaches the most children at once and the Hospital has the most beds. Then the town looks after itself while the server celebrates.", "points": 20, "icon": "minecolonies:blockhutschool", "deps": ["settlement.school", "settlement.builder_5"], "tasks": [{"type": "colony", "metric": "building", "building": "school", "value": 5, "title": "School, level 5", "icon": "minecolonies:blockhutschool"}, {"type": "colony", "metric": "building", "building": "hospital", "value": 5, "title": "Hospital, level 5", "icon": "minecolonies:blockhuthospital"}]},
  {"key": "settlement.master_chef", "age": 10, "title": "Master chef", "goal": "eat every Farmer's Delight meal.", "howto": "one player must eat all 27 meals. Open the advancement \"Master Chef\" in the Farmer's Delight tab to see which ones are missing. Most are cooked in the Cooking Pot; five are servings from feast blocks. Share leftovers with your friends.", "points": 40, "icon": "farmersdelight:pasta_with_meatballs", "deps": ["settlement.server_feast"], "tasks": [{"type": "advancement", "advancement": "farmersdelight:main/master_chef"}], "optional": true},
  {"key": "settlement.emerald_empire", "age": 10, "title": "Emerald empire", "goal": "earn 1000 emeralds with one Trading Depot.", "howto": "use the same depot as before and keep it fed: the counter runs on. Two depots at one villager handle trades that need two items. Stay near it when it passes 1000.", "points": 20, "icon": "minecraft:emerald_block", "deps": ["settlement.drop_shipper"], "tasks": [{"type": "advancement", "advancement": "trading_floor:happy_jeff"}], "optional": true}
]
```

Not proposed, and why:

- **One quest per bee or per hut.** ATM10 and CNLG do this. It makes long lists and no new ideas.
- **Army size quests.** The owner dislikes advanced combat.
- **Graveyard.** It only matters after citizens die.
- **Villager friendship.** Our pack has no such system.

## 7. Open questions for the owner

1. **Share of points.** The new quests raise the points on offer, so each Age goal becomes a smaller part of the total (Age 10: from 53 % to 50 %). Is that fine, or should the goals rise a little?
2. **Ancient Tome.** Recipe, loot, or leave it as a raid reward?
3. **Raids.** They are on (difficulty 5, about every 14 nights). Keep them, or set the difficulty lower for a peaceful server?
4. **Beef.** The four charters cost 960 Steak together. Is that a good server project, or too much for 6 players?
5. **Officer rule.** MineColonies advancements only count for officers who are online. Should a script make every player an officer?
