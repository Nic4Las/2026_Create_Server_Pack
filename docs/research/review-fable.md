# Review of the full quest path (second designer)

Scope: `tools/quests/out/plan.json` (354 quests, 10 Ages, 36 donations), `tools/quests/spec/ages.json`,
the design docs and the path research. Branch `quests/full-path`, commit `cae3999`.

How I checked: all 354 quests read in full. Recipes, colony research, colony crafter recipes, loot
tables and advancements were read from the jars in `build/test-server/mods` (22 644 data files
indexed, nested jars included). Vanilla recipes are not in those jars; statements about vanilla items
(no recipe for enchanted golden apple and gilded blackstone, 4 honeycomb per block) come from vanilla
knowledge. Nothing was run in game. Hour estimates are my judgment, not measurements.

Notation: `path.key` is a quest key in `plan.json`. "Peaceful" means: no optional quest, no boss, raid,
bastion, Wither or dragon, and no quest that needs ghast tears, Wilden drops or a witch.

## Verdict in five lines

- No donation is strictly impossible. Three are cliffs: raw diamond (Age 6), the colony food chain
  (Ages 4 to 7) and End materials without the dragon (Age 9).
- One required quest cannot be done in its Age (`magic.brass_bookshelf`), and six "as a group" quests
  cannot be shared the way their text says.
- "Combat is never required" holds for opening Ages, but not for the quests marked required: 12 required
  quests need a boss, a raid, a bastion or the dragon.
- Magic is mandatory through donations and the weakest path for points: 940 peaceful points of 1630.
- The "3 paths" rule and `minPathPoints` never bind. The donations already force all four paths.

---

## Blockers

### B1. `magic.brass_bookshelf` (Age 6, required) cannot be made before Age 8

- Recipe `data/create_enchantment_industry/recipe/sequenced_assembly/brass_bookshelf.json`: the input
  item is `apothic_enchanting:pearl_endshelf`.
- `data/apothic_enchanting/recipe/pearl_endshelf.json`: Endshelf + 4 End Rods + 2 ender pearls.
- `apothic_enchanting:endshelf` is locked until `age_8`, and needs end stone bricks and Infused Breath
  (dragon's breath infused at 80 Eterna).
- The build check missed it: it tests the task item only, not its ingredients.
- Consequences: the quest sits open and impossible for two Ages. The Age 6 unlock text "Affix templates
  and Brass Bookshelf" promises an item nobody can craft. `magic.hundred` (Age 10, big) depends on it,
  so the level 100 table needs dragon's breath while `magic.endshelf` is marked optional.

Fix: move `magic.brass_bookshelf` to Age 8 with `deps: ["endshelf"]`, move the lock of
`create_enchantment_industry:brass_bookshelf` from `age_6` to `age_8`, and remove it from the Age 6
unlock text. Either make `magic.hundred` and `magic.ender_library` optional, or make `magic.endshelf`
required and tell players that ancient city chests also hold dragon's breath (see S6).

### B2. Age 6 donation: 16 Raw Diamond needs a diamond vein that is very hard to find

- `data/createoreexcavation/recipe/ore_vein_type/diamond.json`: `"placement": {"spacing": 256,
  "separation": 64}`. Iron, copper and zinc use spacing 128 and separation 8. If the unit is chunks, as
  in vanilla structure placement, there is one diamond vein per 4096 x 4096 blocks.
- The Vein Finder only reports veins inside its near and far range (`Config$Server`: `veinFinderNear`,
  `veinFinderFar`, "range in chunks"). It is not a locator.
- `docs/research/paths/tech.md` line 473 says the veins and their config were never checked.
- The drilling itself is cheap (any drill, 1200 ticks per raw diamond). The search is the cliff: hours
  of walking and clicking with no guidance, and the whole server waits on it.
- `tech.diamond_drill` says the Diamond Drill "drills harder veins, such as diamond veins". Wrong: the
  diamond vein takes any drill (`"drill": {"tag": "createoreexcavation:drills"}`). Only hardened diamond
  and netherite veins need the Netherite Drill.
- `tech.vein_finder` says it finds "the nearest ore vein". It does not.

Fix (pick one):
1. Change the donation to `createoreexcavation:raw_redstone` x64 (spacing 128, separation 16, also a
   drill-only item), or
2. keep diamonds and lower the diamond vein spacing with a datapack override
   (`"spacing": 48, "separation": 16`), then test in game how long a search takes.

Correct both quest texts either way. Have the headless test log vein positions around spawn.

### B3. Six "as a group" quests need one single player to do everything

Advancements are stored per player. A team quest with one advancement task completes when one member
has the whole advancement. These tell players to split up, which cannot work:

| Quest | Advancement | Criteria, all for one player |
|---|---|---|
| `adventure.illager_holds` (A5, 40) | `nova_structures:adventure/find_all_illager_structures` | 13 structures |
| `adventure.soul_searcher` (A6, 40) | `incendium:misc/soul_searcher` | 8 biomes |
| `adventure.piglins` (A6, 20) | `nova_structures:nether/find_piglins` | 4 structures |
| `adventure.explore_end` (A8, 40) | `enderscape:explore_end` | 11 biomes |
| `adventure.wanderer` (A10, 40) | `biomesoplenty:biomesoplenty/all_biomes` | 69 biomes |
| `adventure.minibosses` (A7, optional) | `nova_structures:adventure/kill_all_minibosses` | 4 killing blows |

Also: `adventure.frontier` needs one player to wear all five pieces (fine, but say so).
`adventure.dragon` says "Everyone who joins gets the advancement": false, `kill_dragon` goes to the
killer only. The team quest still completes.

`adventure.wanderer` has a second risk: the 69 criteria include `end_corruption`, `end_reef` and
`end_wilds`. Enderscape's own `explore_end` list has no Biomes O' Plenty End biome, so these may not
generate. One missing biome makes the quest impossible. Not verified in game.

Fix: build these quests like `adventure.doorstep` and `adventure.biome_tourist`: one `structure` or
`biome` task per target, which the team shares. For `wanderer`, pick 12 biomes as tasks or make it
optional. Change the dragon text to "the quest counts for everyone".

---

## Should fix

### S1. Twelve required quests need a boss, a raid, a bastion or the dragon

`docs/quest-path.md` says hard fights are `optional: true`. These are not:

| Quest | Points | Why | Evidence |
|---|---|---|---|
| `settlement.open_nether` (A4) | 20 | Ancient Tome drops only from colony raiders. 3 Gilded Blackstone come from a bastion | `researches/technology/morescrolls.json`, `opennether.json`. `minecolonies:ancienttome` appears in 18 loot tables, all `minecolonies:entities/*`. Gilded blackstone has no recipe; loot only in `incendium:castle/*` |
| `settlement.nether_mine` (A4) | 20 | depends on `open_nether` | |
| `settlement.home_scrolls` (A9) | 20 | depends on `open_nether` | |
| `tech.dragon_breath` (A8) | 20 | how-to sends players into the dragon fight | |
| `tech.chunk_loader` (A10) | 20 | Beacon, so a Nether Star | `createendertransmission/recipe/crafting/chunk_loader.json` |
| `tech.overpowered_core` (A10) | 20 | Nether Star | `advancedperipherals/recipe/overpowered_weak_automata_core.json` |
| `tech.affix_augmentor` (A10) | 20 | Nether Star and Godforged Pearl | `create_enchantment_industry/recipe/crafting/affix_augmentor.json` |
| `adventure.gateway_hop` (A8) | 20 | End gateways exist only after the dragon dies | |
| `adventure.dragon_egg` (A10) | 20 | dragon | |
| `magic.brass_bookshelf`, `magic.hundred`, `magic.ender_library` | 80 | dragon's breath, see B1 | |

Extra problems with `open_nether`: the adventure path treats bastions as Age 6 content
(`adventure.bastion`, optional `adventure.loot_bastion`), yet settlement sends players there in Age 4.
`docs/research/paths/settlement.md` line 466 advises turning raids off for this owner; then the Ancient
Tome does not exist and three quests plus the Age 4 unlock "Nether Mine" are dead.

Fix: set `optional: true` on `open_nether`, `nether_mine`, `home_scrolls`, `tech.dragon_breath`,
`tech.chunk_loader`, `tech.overpowered_core`, `tech.affix_augmentor`, `adventure.gateway_hop` and
`adventure.dragon_egg`. Move `open_nether` and `nether_mine` to Age 6. Remove "Nether Mine" from the
Age 4 unlocks, or move that lock to `age_6`. Age 10 tech then has three Wither-only unlocks of four:
add one peaceful toy.

### S2. Points without combat, per Age (computed from `plan.json`)

Points available before each Age: all / required only / without S1 quests / peaceful.

| Age | Goal | Tech | Settlement | Adventure | Magic | Goal as share of peaceful total |
|---|---|---|---|---|---|---|
| 2 | 150 | 210 | 190 | 170/150 | 170 | 21% |
| 3 | 380 | 430 | 380 | 360/320 | 330/330/330/260 | 27% |
| 4 | 680 | 640 | 590 | 560/480 | 490/490/490/400 | 32% |
| 5 | 1070 | 840 | 800/800/760 | 760/660 | 660/660/660/470 | 39% |
| 6 | 1550 | 1060 | 1010/1010/970 | 970/830 | 830/790/790/520 | 46% |
| 7 | 2110 | 1260 | 1220/1220/1180 | 1210/990 | 1000/920/900/590 | 52% |
| 8 | 2750 | 1450/1440 | 1420/1420/1380 | 1450/1170 | 1170/1050/1030/700 | 59% |
| 9 | 3400 | 1650/1640/1620 | 1570/1570/1530 | 1640/1320/1300 | 1320/1180/1160/790 | 65% |
| 10 | 4040 | 1760/1750/1730 | 1730/1730/1670 | 1790/1430/1410 | 1460/1310/1290/860 | 71% |

Findings:
- No Age is blocked by combat. Every `minPathPoints` is met by three paths without a fight.
- `minPathPoints` and "3 of 4 paths" never bind: tech, settlement and adventure are each far above the
  minimum in every Age.
- The shares are computed on all points, optional ones included (adventure has 410 optional points).
  For a peaceful server the real curve is 21% to 71%, not 20% to 60%.
- A server without an active mage must finish 84% of the peaceful quests of the other three paths for
  Age 10 (4040 of 4810).

Fix: let `build.py` compute the share on required points and print that column. Lower the late goals:
Age 8 2750 to 2500, Age 9 3400 to 3000, Age 10 4040 to 3500 (about 50%, 53%, 57% of the points without
hard fights).

### S3. Magic: mandatory, weakest, and half of it is behind light combat

Numbers: tech 1930 points / 99 quests, settlement 1860 / 80, adventure 1940 / 98 (410 optional),
magic 1630 / 77 (180 optional). Peaceful magic is 940.

- Every Age has a magic donation: source gems, fire essences, calibrated mechanisms, manipulation
  essences, deepshelves, magebloom fiber, source gem blocks, ender source jars, warp scrolls. Somebody
  must play magic in every Age, whatever the path rule says.
- The whole enchanting chain hangs on ghast tears. `apothic_enchanting/recipe/hellshelf.json` needs a
  Potion of Regeneration. `magic.red_reading_room` needs 8, so 8 ghast tears and 8 blaze rods. Its
  dependents are `infused_hellshelf`, `sixty`, `deepshelf`, `eighty`, `library`: 190 points. The Age 6
  donation of 4 Deepshelves needs a table at 60 Eterna, 40 Quanta and 40 Arcana
  (`infusion/deepshelf.json`), which in practice needs those infused shelves.
- Wilden drops are in seven required quests: `drygmy` (A3), `leap` (A4), `college` (A6, big),
  `warp_relay` (A8), `flight_ritual`, `jump_ring`, `planarium` (A9). Air Essence needs a Wilden Wing
  (`ars_nouveau/recipe/imbuement_air_essence.json`). The only other source is the Archmage's Tower
  chest: 3 rolls at weight 10 of 180 each, about 0.17 wings per chest.
- `magic.wixie` needs a witch beaten to half health; `wixie_kitchen` and `potion_lab` depend on it.
- Age 5 opens only 50 peaceful magic points, Age 6 70. Age 6 is named "the Archmage", but the Archmage
  book needs the Wither and the Chimera. The Age 6 magic unlocks are Blink (needs that book), air foci
  (need wings) and caster tomes (loot). A peaceful mage gets nothing in Age 6.
- Three magic quests repeat tech quests, against "each feature has one owner path":
  `magic.blaze_enchanter` uses the same advancement as `tech.blazing_enchantment`
  (`create_enchantment_industry:blazing_enchantment`); `magic.liquid_xp` repeats `tech.grindstone`;
  `magic.sigils` repeats `tech.blaze_forger`. One build pays in two paths.
- `magic.arcane_vault` (A10, "the last group goal") asks for 32 Source Gem Blocks, the same as the
  Age 8 donation.

Does the fourth path work? As content, yes: Ages 1 to 4 are good. As a score it dilutes. It added 1630
points to a book whose goals are a share of the book, with no more players, and its path minimum never
matters.

Fix:
- Keep four chapters. Either drop the path rule to "2 paths" for all Ages and say openly that donations
  carry the diversity, or keep it and accept that it is decoration.
- `magic.red_reading_room`: 8 hellshelves to 4. Put the ghast tear into the how-to as a job for the
  adventurer.
- Add a peaceful Wilden Wing source with KubeJS, for example a recipe from a phantom membrane and a
  feather, or a villager or piglin trade. Otherwise mark `leap`, `college`, `flight_ritual` and
  `jump_ring` optional.
- Replace `magic.blaze_enchanter`, `magic.liquid_xp` and `magic.sigils` with Ars content for Ages 5 and
  6, which are thin.
- Replace `magic.arcane_vault` with a real capstone, for example the portal hub with one portal per base.

### S4. The colony's builder is the pacemaker of Ages 4 to 7

All four colony food donations can only be made by a colony building at a fixed level:

| For Age | Donation | Needs | Evidence (`data/minecolonies/crafterrecipes/`) |
|---|---|---|---|
| 4 | 16 Sugary Bread | Bakery 3, durum, honey bottles | `baker/sugary_bread.json`, `min-building-level: 3` |
| 5 | 8 Steak Dinner | Chef's Kitchen 4, garlic, onion, manchet bread | `chef/steak_dinner.json`, level 4 |
| 6 | 8 Mushroom Pizza | Bakery 4, tomato, garlic, cheddar | `baker/mushroom_pizza.json`, level 4 |
| 7 | 16 Golden Bread | Bakery 5, so Builder 5 | `baker/golden_bread.json`, level 5 |

That is about 14 building upgrades on the critical path (Builder 1 to 5, Bakery 1 to 5, Kitchen 1 to
4), done by one or two NPC builders. No amount of player effort elsewhere speeds it up. Age 4 will not
open on day 1 because of Bakery 3, even if everything else is ready.

Tomato is biome-bound: in `loot_table/crops/blocks/short_grass.json` it drops only under
`#minecolonies:temperatebiomes`, and the crop tooltip reads "Only suitable for Temperate Biomes". A town
in a desert, taiga, jungle or savanna cannot grow it at home. `settlement.station_fair` also needs rice
for sushi (humid biomes).

Fix: keep Sugary Bread (Age 4) and Golden Bread (Age 7) as the two colony milestones. Change Age 5 to a
Farmer's Delight dish a player can cook, for example 16 `farmersdelight:steak_and_potatoes` (check the
id in `items.tsv`), and Age 6 to 16 `minecolonies:manchet_bread` or another durum-only food. Add one
line to `settlement.supply_camp`: "found the town in a plains or forest biome; some colony crops only
grow in temperate biomes".

### S5. Age 9 in practice requires the dragon, or a 1000-block bridge

- Age 9 donations: 128 Purpur Blocks, 64 Chorus Fruit, 4 Ender Source Jars (16 popped chorus fruit,
  `ars_additions/recipe/apparatus/ender_source_jar.json`). Chorus grows on the outer islands.
- `adventure.dragon` is optional. Without the kill there is no gateway.
- Affected required quests in Age 8: `settlement.know_the_end` (64 chorus), `purpur_quarter`,
  `chorus_garden`, `end_lights`, `magic.ender_jar`, `warp_relay`, `remote`, `source_reserve`,
  `adventure.explore_end`, `drift_jelly`, `rustle`, `nebulite`, `mirestone`.

Fix: give the peaceful route in the text of Age 8, of `adventure.the_end` and of
`adventure.explore_end`: "Build an airship on the main island and fly it to the outer islands; no
dragon fight is needed." This is the best use of airships in the whole ladder. Test once that a Sable
ship assembles in the End. Lower purpur from 128 to 64.

### S6. Dragon's breath is needed by three paths but offered by an optional event

Needed for: `tech.dragon_breath`, `magic.endshelf` and so `brass_bookshelf` and `hundred`,
`settlement.draconic_hives` and `great_centrifuge` (the Draconic Bee spawns from an obsidian nest in the
End with dragon's breath: `productivebees/recipe/bee_spawning/draconic_obsidian_nest.json`).
Peaceful sources exist: `minecraft:chests/ancient_city_center`, `nova_structures:chests/ancient_city`,
`idas:chests/dread_citadel/*`.

Fix: name the ancient city chests in those how-tos. Add to `adventure.dragon`: "Bring glass bottles:
tech, magic and the beekeepers need the breath."

### S7. Unlock texts that the locks do not deliver

| Age | Text | Problem |
|---|---|---|
| 3 adventure | "Structure Compass" | `omnicompass:compass` is not locked. Its structure compass is a compass and 4 bricks (`data/omnicompass/recipe/structure_compass.json`), free in Age 1. No doc mentions OmniCompass |
| 4 adventure | "Sea voyages" | nothing is locked; diving gear and sea structures are free from Age 1 |
| 4 settlement | "Nether Mine" | needs raid loot and a bastion (S1) |
| 6 tech | "Brass Bookshelf" | B1 |
| 6 magic | "Glyph of Blink", "Air foci" | Wither plus Chimera, and Wilden Wings |
| 6 settlement | "Netherite Backpack and chests" | a storage tier only |
| 7 settlement | "Productivity upgrades Beta and Gamma" | Beta needs 2 Nether Stars and Productivity Alpha (`productivelib/recipe/upgrades/productivity_2.json`). Alpha needs draconic chunks, so the End (Age 8) |
| 7 adventure | "Ender Pouch", "Remote Lens and Entity Launcher" | tech items; the adventurer gets nothing |
| 10 settlement | "Productivity Omega" | Wither only |

Fix: disable `enable_structure_compass` in the OmniCompass config, or lock `omnicompass:compass` in
`age_3`. Move `productivelib:upgrade_productivity_2` and `_3` to `age_9`. Give adventure a real unlock
in Ages 4 and 7; candidates already in the pack: `createthrusters:powered_zipline` (now Age 7) to Age 4,
`create_sa:grapplin_whisk` (now Age 6 tech) as the Age 7 adventure unlock. Rewrite the Age 6 magic line
to what a peaceful mage really gets.

### S8. Donations that need a how-to, or a smaller number

| For Age | Donation | Problem | Fix |
|---|---|---|---|
| 2 | 32 Source Gems | 500 source each (`imbuement_amethyst.json`), on a chamber without jars, after finding Archwood. The slowest item of Age 2, and Age 2 should open in 1 to 2 hours | 16 |
| 4 | 16 Mysterious Scrap Metal | Only from salvaging common affix gear, 1 to 4 each (`apotheosis/recipe/salvaging/affix_item/common.json`). The quest that teaches salvaging, `adventure.salvager`, opens in Age 5 | Move `salvager` to Age 3 and make its task 4 scrap metal |
| 5 | 32 Prismarine Crystals | Reads as "kill guardians". Peaceful routes exist: haunting lapis (`create/recipe/haunting/lapis_recycling.json`, 12.5%) and sea lanterns | Name both routes in `adventure.monument`, or lower to 16 |
| 6 | 8 Echo Shards | Forces the ancient city, the most dangerous place for this server, on everyone | 4. Keep the stealth text of `adventure.ancient_city` |
| 8 | 24 Eyes of Ender | With `adventure.twelve_eyes`, the portal and the tech recipes that use eyes, about 60 pearls: endermen or slow cleric trades | 12 |
| 8 | 2 Enchanted Golden Apples | Loot only, pure luck. Present in 80 loot tables (YUNG dungeons, strongholds, sky dungeons), so not a lock | Keep at 2 and add where to look, or change to 8 Golden Apples |
| 8 | 64 Honeycomb Blocks | 256 honeycomb | 32 |

Checked and fine: electrum (Tesla Coil charging, opens in Age 4, `charging/electrify_gold_ingot.json`),
precision and calibrated mechanisms, fire and manipulation essences, blackstone alloy, ancient debris,
magebloom, end stone powder, levitite, enderite scrap, warp scrolls, chorus bread (needs
`settlement.know_the_end`, which is consistent).

### S9. Pacing

Estimates for 6 players:

| Age | New points needed | Gate in practice | Estimate |
|---|---|---|---|
| 2 | 150, 8 quests | 32 source gems, 24 bread | 2 to 3 h; 1.5 h with S8 |
| 3 | +230 | Nether, 128 brass, 32 honeycomb, 12 fire essences | 4 to 6 h more; end of day 1 |
| 4 | +300 | Bakery 3; 24 precision mechanisms | day 2; cliff, see S4 |
| 5 | +390 | Chef's Kitchen 4 and Builder 4; Tesla Coil | day 3 to 4; cliff |
| 6 | +480 | diamond vein, ancient city, 60/40/40 table, Bakery 4 | day 5 to 7; hardest Age, four separate gates |
| 7 | +560 | Bakery 5 and Builder 5; the rest is cheap | waits for the builder |
| 8 | +640 | pearls, honeycomb, luck | steady |
| 9 | +650 | outer End | dragon or airship |
| 10 | +640 | Age 9 opens only 560 points, 490 without hard fights | backlog only |

- Day 1 reaches Age 3, not Age 4.
- Age 6 stacks four gates from four paths at once. Age 7 is nearly free apart from the bakery.
- Ages 9 and 10 need more new points than their previous Age offers. The server must return to
  leftovers, which by then are the tedious and the hard quests.
- Age 10 quests pay points that count for nothing, and the book has no final goal.

Fix: S4 and B2 flatten Ages 5 and 6. Move one gate from Age 6 to Age 7, for example the Deepshelves.
Add a last ladder quest "Homecoming" that needs the capstone quests, so the book ends.

### S10. Flight and teleport before Age 9

- `ars_nouveau:caster_tome` opens in Age 6. Loot tomes include Launch plus Glide and two Blink spells
  (`docs/research/paths/magic.md` line 392). The Glide effect is removed by the script; Blink is not an
  effect and works. Fix: move `caster_tome` and `ars_elemental:air_caster_tome` to `age_end`.
- `ars_nouveau:glyph_blink` in Age 6 is personal teleport three Ages early, although only for a server
  that beat the Wither and the Chimera. Decide on purpose; I would move it to `age_end`.
- Leap, Launch and Slowfall in Age 4 are strong vertical movement, not flight. Acceptable.
- Not leaks: `create_high_seas:seaglide` needs an elytra; jetpacks, Mirror, scrolls and Happy Ghast are
  locked; the potion effect `apothic_attributes:flying` is in `flight.effects`.

---

## Nice to have

### N1. One-team model

- No quest has a reward (0 of 354). In a shared book five of six players never complete anything
  themselves. Add small per-player rewards to the four start quests and to each Age quest. A late joiner
  can still claim rewards of finished quests, so rewards on the Age quests work as a catch-up kit.
- Tutorials are used up by the first player. When the tech lead finishes `tech.water_wheel`, it is done
  for the beginner too. Say in the Age 1 text that finished quests stay readable.
- Work done ahead of the book pays nothing until its Age opens, then all at once. Not locked but
  scheduled late: Stock Ticker and Factory Gauge (`tech.high_logistics`, A5), the 1000-track factory
  (A5), the maxed steam engine (A10), every "find" advancement (`keep_kayra`, `shiraz`, `kisegi` in A7
  can be done in Age 1). Expect a burst of points at each Age opening.
- Item tasks need one inventory to hold the full count: 256 hypertubes, 32 source gem blocks. Say it
  once in the Age 1 text.
- A hand-in takes the items from whoever clicks. A player carrying 24 precision mechanisms for a build
  loses them on a misclick. Mention it in the Age text.
- Late joiners must be added to the colony as Officer by hand. That instruction is inside
  `settlement.town_hall`. Repeat it in the Age 1 text.
- The Age 1 text says "by the first team that finishes a quest. Other teams still complete it". With
  one team this confuses. Write "Points are paid once, for the whole server."

### N2. Wrong or weak quest texts

- `magic.source_reserve`: "Craft 9 Source Gems into a block". The recipe is 2 x 2, 4 gems
  (`ars_nouveau/recipe/source_gem_block.json`).
- `tech.diamond_drill` and `tech.vein_finder`: see B2.
- `adventure.dragon`: see B3.
- `adventure.first_steps`: the start quest tells players not to sprint for 500 blocks. Use the torches
  alone, or a `structure` task.
- How-tos that only say "find the recipe in the recipe viewer": `tech.grapplin_whisk`,
  `tech.launch_and_zip`, `tech.drone`, `tech.pearlescent`, `tech.chorium`, `tech.brass_jetpack`.
- Four names for the recipe viewer: "EMI" (adventure, magic), "JEI" (`settlement.modular_hive`,
  `draconic_hives`), "press R" (settlement), "recipe viewer" (tech). Pick one.
- Tasks that prove crafting, not the goal: `tech.hypertube_network` (hold 256 tubes),
  `tech.power_plant` (hold 8 accumulators), `settlement.market_street`, `settlement.town_square`.
  Acceptable; an `observation` task on the placed block would prove more.

### N3. Duplicates across paths

- `adventure.trade` (A1) and `settlement.trading_depot` (A4) use the same advancement
  `minecraft:adventure/trade`.
- `settlement.drawers` (A1) and `tech.storage_wall` (A2).
- `adventure.ender_pouch` (A7) is the Ender Storage craft of `tech.ender_chest`.
- Age 8 asks for End blocks six times: `adventure.end_stone`, `tech.end_stone_powder`,
  `tech.end_extruder`, `settlement.purpur_quarter`, and the Age 9 donations of powder and purpur.

### N4. Point sizes

- 57 quests pay 40: tech 14, settlement 18, adventure 14, magic 11. That is 31% of all points.
  Settlement has two per Age, one of them always the citizen count.
- Too high: `tech.airport` (two docking connectors), `tech.levitite` (the first block, next to
  `floating_fortress` for 64), `magic.arcane_vault`.
- Too low: `adventure.piglins` (20 for four Nether structures by one player).
- Unclear: `tech.experienced_recycler` needs 1 000 000 in the stat
  `create_enchantment_industry:mechanical_grindstone_experience`. Nobody checked how long that takes or
  which player the stat belongs to. Make it optional until tested.
- Citizen goals: 100 in Age 9 and 120 in Age 10 in two weeks, on a server that also runs Sable ships.
  The City research costs 512 cooked beef and its chain is five research levels deep. Consider 85 as the
  last required count and 100 and 120 as optional.

### N5. Locks that do nothing or feel arbitrary

- `create:mechanical_crafter` in `age_2`: it needs brass casing and an electron tube, so it already
  waits for the Nether. Harmless. No Age 1 quest item needs mechanical crafting (checked all 178
  outputs).
- Iron storage tier in `age_2`: an iron chest is locked while Create Item Vaults and copper chests are
  free. It reads as arbitrary. It is the only settlement unlock of Age 2 that is a real lock.
- Whole-mod locks (`enderstorage`, `createendertransmission`, `create_hypertube`, `modularbees`,
  `enderitemod`): no recipe outside those mods uses their items. `magic.library` and
  `magic.ender_inventory` use the vanilla ender chest. No collateral damage found.
