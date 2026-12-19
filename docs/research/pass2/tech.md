# Tech quest path: second review

Reviewed on 2026-12-18. Only this file was written in the repo.

- All item, block and advancement ids in the new quests and fixes were checked by script against `docs/registry/`. The lowest Age of each task item was worked out by script from the recipes in the jars and the locks in `ages.json`.
- As a test, all fixes and all new quests were put into a copy of `tools/quests` outside the repo. `build.py --check` there says "The spec is valid".
- Nothing was tested in the game. `[unverified]` marks what comes from memory or inference.

## Sources

| Pack | Version | Game | URL | Quests read |
|---|---|---|---|---|
| Create Chronicles: The Endventure | 2.0.0 | NeoForge 1.21.1 | https://mediafilez.forgecdn.net/files/8114/127/Create%20Chronicles-%20The%20Endventure-2.0.0.zip | create_basic 117, new_age 20, enchanting 16, vents 15, electricity 6, teleporters 6 |
| ATM10 Aeronautics | 0.8.0 | NeoForge 1.21.1 | https://mediafilez.forgecdn.net/files/9366/703/ATM10AERO-0.8.0.zip | create 90, create_addons 57, aeronautics 42, aeronautics_addons 39 |
| CABIN | commit 3a49c6e (2.1.9) | Forge 1.20.1, Create 6.0.8 | https://codeload.github.com/ThePansmith/CABIN/zip/3a49c6e | stage chapters 221, shipments 130, side chapters 127 |

Our side: the jars in `build/test-server/mods`, the configs there, `docs/registry/`, `ages.json` and `tech.json`. The quest files of the other packs are All Rights Reserved or unclear: only patterns were taken, no text.

## Must fix

Seven findings. Number 1 stops the server: Age 10 can never open.

| # | Quest | Problem | Evidence | Fix |
|---|---|---|---|---|
| 1 | `tech.floating_fortress` and the Age 10 donation `levitite` | `aeronautics:levitite` cannot be had as an item in survival. The donation of 16 can never be made. | Aeronautics jar: no levitite file in `data/aeronautics/loot_table`, and no recipe in any jar gives it. Its Ponder text says that set levitite cannot be recollected. The ATM10 Aeronautics quest says the same. | Donation: `"levitite": {"item": "create_dragons_plus:levitite_fragile_fluid_tank", "goal": 16}`. Quest: JSON below. Other way: a loot table for the block, see "Structure and loot findings". |
| 2 | `tech.levitite` | Blend does not set by itself. It needs heat beside it. | Aeronautics jar: levitite catalyzer tags | New `howto` below. |
| 3 | `tech.pearlescent` | It is not luck. Only soul fire, soul torches and soul campfires give it. | Aeronautics jar: tag `levitite_soul_catalyzer` | New `howto` below. |
| 4 | `tech.blaze_enchanter`, `tech.blaze_forger`, and so `tech.blazing_enchantment` | Both need `create_dragons_plus:blaze_upgrade_smithing_template`. Its only recipe copies a template you already have. The first one is loot only: every `bastion_treasure` chest, and 1 in 10 in `nether_bridge`, `bastion_other`, `bastion_bridge` and `bastion_hoglin_stable`. This makes fights a hard need. | create_dragons_plus jar: `CDPLoots$TableInjections`. The config in the test server says `false`, but `create-enchantment-industry-2.5.4b.jar` turns the item on in `META-INF/neoforge.mods.toml`, `[modproperties.create_enchantment_industry]`. | Add the KubeJS recipe from "Structure and loot findings", and the new `howto` below. |
| 5 | `tech.affix_template` (Age 6) | The template works in the Blaze Composer, not in the Blaze Forger. The Composer needs an Affix Augmentor, which is locked to Age 10. The template has no use for four Ages. | CEI jar: recipe `smithing/blaze_composer`; `ages.json` line 350 (Composer, Age 6) and line 525 (Augmentor, Age 10) | Move the quest to Age 10 as optional. Move the four ids in `ages.json` lines 347 to 350 to the Age 10 locks, and fix the Age 6 unlock text. `tech.sigils` fills the gap in Age 6. |
| 6 | `tech.transcendent_overclock` | The Blaze Enchanter never gives this advancement. The Blaze Forger in super mode does. | CEI jar: the trigger is called in `BlazeForgerInventory`; the other caller, the Classic Enchanter, is off in the config | New `howto` and dep below. Needs the new quest `tech.super_experience`. |
| 7 | `tech.electrical_age` | The Magnet is made under a powered Electromagnet. The generator quest comes after this quest, so the order is circular. A solar panel can help, but nothing says so. | powergrid jar: the Magnet has only a magnetizing recipe | Move the Magnet task to `tech.grid_motor`. |

Change these fields only. All other fields stay.

```json
{
  "tech.floating_fortress": {"goal": "pour 64 Levitite Blend into fragile tanks for a floating ship.", "howto": "set up a blend line: crushed end stone, zinc nuggets and water into a heated mixer. Fill 64 Levitite Fragile Fluid Tanks, 8 from each bucket. Empty them where the hull must be: set levitite cannot be picked up again.", "icon": "create_dragons_plus:levitite_fragile_fluid_tank", "tasks": [{"type": "item", "item": "create_dragons_plus:levitite_fragile_fluid_tank", "count": 64}], "deps": ["tech.levitite_tank"]},
  "tech.levitite": {"howto": "mix 4 end stone powder, 2 zinc nuggets and half a bucket of water in a Basin on a lit Blaze Burner. Pour the blend exactly where you want it and put a torch, a campfire or a magma block beside it: heat makes it set. Set levitite cannot be picked up, so plan first."},
  "tech.pearlescent": {"howto": "pour Levitite Blend next to a soul torch, a soul campfire or soul fire. Soul heat sets it as pink Pearlescent Levitite. Normal heat always gives the normal kind."},
  "tech.blaze_enchanter": {"howto": "put a Blaze Burner, an enchanting table and a Blaze Upgrade Smithing Template in a smithing table. Look for one in Nether fortress and bastion chests, or craft the first one as EMI shows. Then copy the template with 7 blaze rods and netherrack."},
  "tech.blaze_forger": {"howto": "put a Blaze Burner, an anvil and a Blaze Upgrade Smithing Template in a smithing table. It moves enchantments from books and templates to items."},
  "tech.affix_template": {"age": 10, "howto": "salvage Apotheosis gear for Mysterious Scrap Metal. Run it with copper sheets and paper through a sequenced line. The template works in the Blaze Composer, which needs an Affix Augmentor.", "note": "&7Optional: the Blaze Composer needs an Affix Augmentor and so a Nether Star.", "deps": ["tech.affix_augmentor"], "optional": true},
  "tech.transcendent_overclock": {"howto": "feed a Cake o' Enchanting to the Blaze Forger: it switches to super mode. Give it a Super Enchanting Template and your item and go above the normal level cap. Keep a Lightning Rod nearby under open sky.", "deps": ["tech.super_experience"], "icon": "create_enchantment_industry:super_enchanting_template"},
  "tech.electrical_age": {"goal": "make Conductive Casing.", "howto": "use a zinc ingot on andesite casing for Conductive Casing. It is the base of nearly every Power Grid machine.", "tasks": [{"type": "advancement", "advancement": "powergrid:conductive_casing", "title": "The Electrical Age", "icon": "powergrid:conductive_casing"}]},
  "tech.grid_motor": {"goal": "make a Magnet and run an Electric Motor from a generator.", "howto": "wire an Electromagnet to your generator and put andesite alloy under it on a depot: it becomes a Magnet. Craft the motor with magnets on Mechanical Crafters. Run wires from the generator to the motor: it turns shafts far away from the power source.", "tasks": [{"type": "advancement", "advancement": "powergrid:electric_motor", "title": "Stress through Wires", "icon": "powergrid:electric_motor"}, {"type": "advancement", "advancement": "powergrid:magnet", "title": "Magic Metal", "icon": "powergrid:magnet"}]}
}
```

Donations: the script found no other tech donation that cannot be made before its Age. `raw_redstone` (Age 6) is possible but depends on luck, see "Structure and loot findings".

Advancements: every advancement in `tech.json` exists in the jars.

## Should fix

| Quest | Problem | New fields |
|---|---|---|
| `tech.packages` | chain conveyor text is wrong; cardboard is not explained | `{"howto": "put a Packager on a chest and give it a redstone pulse to pack the items. Place two Chain Conveyors, power one and click both with chains to connect them. Click a conveyor with a Frogport and place it near a second chest. Set an address on the packager and the same one on the frog.", "deps": ["tech.belts_and_fans", "tech.mixer_and_cardboard"]}` |
| `tech.crushing_wheel` | the gap is between the wheels, not above | `{"howto": "build two Crushing Wheels on Mechanical Crafters. Place them side by side with exactly one empty block between them. Power them so they turn toward each other. Drop ores into the gap from above for extra output."}` |
| `tech.blaze_burner` | says lit, but the burner must be fed | `{"howto": "craft an Empty Blaze Burner from netherrack and iron sheets. Take it to a Nether fortress. Use it on a blaze or a blaze spawner, then carry it home and place it. Feed it coal or logs: only a fed burner heats."}` |
| `tech.brass` | same | `{"howto": "put a Basin on a Blaze Burner and feed the burner coal or logs. Put a Mechanical Mixer above the basin with one empty block between them. Drop in copper and zinc ingots. Use a brass ingot on stripped logs for Brass Casing."}` |
| `tech.steam_engine` | one tank block gives heat level 0: `BoilerData.getMaxHeatLevelForBoilerSize` is size / 4 | `{"howto": "stack at least 4 Fluid Tank blocks, such as 2 by 2, on Blaze Burners. Pump water into the tank. Put a Steam Engine on the side of the tank and a shaft in front of it. Keep the burners fed with coal or logs."}` |
| `tech.first_train` | does not say how to make the bogey | `{"howto": "place a Train Station next to a straight track. Open it, start assembly mode and use Train Casing on the track to place a bogey. Build a cab on it with Train Controls and glue it all with Super Glue. Finish the assembly at the station, then sit at the controls and drive."}` |
| `tech.navigator` | does not say it needs Mechanical Crafters and a precision mechanism | `{"howto": "build it on Mechanical Crafters with a Precision Mechanism, sheets and glass. Open it and search a trip between two stations. It shows the trains and changes, like a real timetable app."}` |
| `tech.rail_line` | more than 5000 blocks of track in Age 3, but the track line comes in Age 5. The advancement fires when you leave the seat | `{"age": 5, "howto": "lay a long line between two bases or out to a far village. Put a station at each end. Sit in a seat, ride the whole way and get up at the end: the distance counts then.", "deps": ["tech.first_train", "tech.track_factory"]}` |
| `tech.generator` | too vague: coils, clutch and excitation current are missing | `{"howto": "build a Generator Housing, a Commutator and an Induction Rotor, the last two on Mechanical Crafters. Line them up on one shaft and wind copper coils in the housing. Follow the Ponder scene of the housing step by step. The rotor needs a small start current, for example from a battery."}` |
| `tech.wire_spool` | ingot gives rods, sheet gives wire | `{"howto": "craft a Rolling Mill and power it. Copper ingots become rods and copper sheets become wire. Wind the wire onto an empty spool. Spools carry wire between connectors."}` |
| `tech.kinetic_battery` | it discharges on a redstone signal | `{"howto": "craft a Kinetic Battery and put it on a turning shaft until it is full. Give it a redstone signal later: it then turns the shaft by itself."}` |
| `tech.vein_finder` | range is 25 chunks, veins are 128 chunks apart per ore; redstone ore needs Silk Touch | `{"howto": "craft it from amethyst, a redstone ore block, a stick and an eye of ender. Mine the ore block with Silk Touch. Use the finder on the ground: it reports ore veins around you. If the ore you want is missing, travel about 800 blocks and try again."}` |
| `tech.sample_drill` | needs a backtank on top | `{"howto": "build it on Mechanical Crafters from a mechanical drill, brass casing, a precision mechanism and a sturdy sheet. Place it on a vein and put a filled Copper Backtank on top. When it is done, click it with an Ore Vein Atlas to store the sample."}` |
| `tech.fluid_well` | needs a drill; only a water vein exists | `{"howto": "build it from a hose pulley, a pump, a drill and brass parts. Place it on a water vein found with the vein finder and put a drill in it. It pumps water without end."}` |
| `tech.grindstone` | the advancement also fires for nuggets from Crushing Wheels | `{"tasks": [{"type": "advancement", "advancement": "create_enchantment_industry:experienced_engineer", "title": "Experienced Engineer", "icon": "create_enchantment_industry:mechanical_grindstone"}, {"type": "item", "item": "create_enchantment_industry:mechanical_grindstone"}]}` |
| `tech.blazing_enchantment` | a template is not needed | `{"howto": "pipe liquid experience into the Blaze Enchanter and set the level on its panel. Put in an item without enchantments. It enchants without lapis."}` |
| `tech.lava_suit` | helmet and backtank alone give the advancement but kill the player | `{"howto": "upgrade the copper diving helmet, the backtank and the diving boots with netherite in a smithing table, and wear netherite leggings. Each upgrade uses one Netherite Upgrade Template. Place the backtank on a powered shaft to fill it with air. Wear all four pieces before you jump into lava."}` |
| `tech.netherite_drill` | template not mentioned | `{"howto": "put a Diamond Drill, a netherite ingot and a Netherite Upgrade Template in a smithing table. It drills the hardest veins."}` |
| `tech.ender_track` | cost not given | `{"howto": "make it like normal track: end stone brick slabs go through five rounds of nuggets and pressing. One track takes 10 iron or zinc nuggets, so let a deployer line do it."}` |
| `tech.end_extruder` | lava and blue ice are missing | `{"howto": "craft the extruder from brass casing and parts. Put lava on one side, blue ice on the other and one end stone below it as the pattern. The lava is used up, so pump in more."}` |
| `tech.much_higher` | the sensor must be looked at | `{"howto": "put an Altitude Sensor on a ship with levitite or big balloons. Climb until there is no air pressure left, then look at the sensor through your goggles."}` |
| `tech.dragon_breath` | Infuser power not given | `{"howto": "bottle dragon's breath at the dragon fight, or find bottles in ancient city chests. Infuse it at an enchanting table with Eterna 80, Arcana 60 and Quanta 15 or more, for example with 16 Endshelves."}` |
| `tech.thruster` | fuel not named | `{"howto": "craft it on Mechanical Crafters with an empty blaze burner and a fluid tank. Pipe in lava, bioethanol or another fuel and give it a redstone signal. It pushes a ship without propellers."}` |
| `tech.fuel_station` | the jetpack fills from a tank carried in the inventory | `{"howto": "fill it with lava. A Fueling Tank in your inventory refills the jetpack with fuel, and a Filling Tank does the same with water. Keep spare tanks in a chest where the crew lands."}` |
| `tech.jetpack_squadron` | recipes not described | `{"howto": "put a brass jetpack, a netherite ingot and a Create Fluid Tank in a smithing table. Build a Back Jetpack on a sequenced line too: it works about every second time. It goes in a back slot, so a pilot can wear armor."}` |
| `tech.affix_augmentor` | source of the pearl missing | `{"howto": "craft it from a nether star, a godforged pearl, a nixie tube, brass sheets and amethyst. The pearl comes from salvaging mythic affix gear. It improves the affixes on your gear."}` |

Notes:

- `tech.rail_line`: if it moves to Age 5, Age 3 has no track goal of its own. The new Age 3 quests fill that. `tech.full_steam_ahead` is not affected.
- `tech.generator`: the exact build order was not tried in the game `[unverified]`. A check in the game is needed before the text is final. Evidence for the parts: the recipes and the generator assembly Ponder tag in the powergrid jar.
- `tech.first_balloon`: the advancement only needs an envelope filled with hot air, not a lift-off. Change `goal` to "fill a balloon envelope with hot air." or keep it as a wish.
- `tech.brass`: it shares the mixer advancement with the new `tech.mixer_and_cardboard`. The task will already be ticked. That does no harm.
- `tech.jetpack_squadron`: the Back Jetpack line has two rounds and works in about 55% of tries.

## Comparison tables

Numbers are quest counts. A script sorted each quest by the item ids in its tasks, one topic for each quest, so treat them as rough. Endventure: create, electricity, enchanting, vents and teleporter chapters. ATM10 Aero: `create` and `create_addons`; for airships also both aeronautics chapters. "New" is ours with all proposals.

| Topic | Endventure | ATM10 Aero | Ours | New | What theirs teach and ours does not | Verdict |
|---|---|---|---|---|---|---|
| Kinetics basics | 16 | 15 | 3 | 7 | goggles, wrench, gears, stress, speed, windmill | missing |
| Processing | 33 | 36 | 5 | 9 | mixer before brass, millstone, funnels, chutes, saw | thin |
| Fluids | 11 | 13 | 3 | 5 | pipes, pump, hose pulley, smart pipe | thin |
| Contraptions | 15 | 19 | 1 | 3 | pulleys, elevator, portable interface, schematics | thin |
| Logistics and packages | 10 | 6 | 2 | 5 | cardboard, postbox, shop, requester | thin |
| Brass | 6 | 5 | 5 | 6 | tunnels, filters | enough |
| Precision | 3 | 3 | 3 | 4 | speed controller | enough |
| Trains | 11 | 10 | 11 | 13 | whistle, portal | enough |
| Airships | 2 | 81 | 26 | 31 | steering, ropes, sensors, nameplate, diagram | thin at the start, enough later |
| Electricity | 21 | 10 | 10 | 12 | energy stores, heaters. Endventure uses another mod | enough |
| Ore excavation | 0 | 0 | 6 | 7 | no quest found in these chapters | enough |
| Enchanting machines | 26 | 24 | 9 | 13 | printer, experience storage, templates, super mode | thin |
| Ender logistics | 8 | 0 | 7 | 7 | another mod in Endventure | enough |
| Computers | 0 | 0 | 6 | 7 | no quest found in these chapters | enough |
| Storage | 5 | 1 | 1 | 3 | Endventure has own storage chapters, not counted here | thin |

CABIN is not in the table because it changes most recipes, so its counts do not compare.

Patterns the others use and we do not:

- **Small rewards for each quest** (Endventure): coins, nuggets or the next part you need.
- **Build guides** (ATM10 Aeronautics): a row of quests that builds one vehicle step by step, such as plane, car or hovercraft.
- **Automation chains** (CABIN): first make the item, then a second quest to automate it.
- **Deliveries** (CABIN, 130 quests): a side chapter that takes finished goods again and again. This would suit a shared server.
- **Rule pages** (Endventure): short quests that explain speed, stress and lag before the first machine.

## Structure and loot findings

- No tech quest uses a structure task, so there is no variant problem in this path.
- `#shared_ages:create_relics` (used by `adventure.create_relics`) leaves out `chocolate_pit`, `honey_pit` and `createminiskyvillage` of Create Structures Arise. They look harmless `[unverified]` and could be added. The other ones left out are mostly hostile.

**Blaze Upgrade Template.** Chance by chest: `bastion_treasure` 100%; `nether_bridge`, `bastion_other`, `bastion_bridge`, `bastion_hoglin_stable` 10%. The changed fortresses still use `nether_bridge`. Two templates are needed. Add a recipe without fights (not tested; blaze cakes open in Age 2):

```js
// kubejs/server_scripts
ServerEvents.recipes(event => {
  event.shaped('create_dragons_plus:blaze_upgrade_smithing_template', ['BNB', 'NCN', 'BNB'], {
    B: 'create:brass_sheet', N: 'minecraft:netherrack', C: 'create:blaze_cake'
  }).id('shared_ages:first_blaze_upgrade_template')
})
```

**Levitite, if the owner wants the block itself.** Add `kubejs/data/aeronautics/loot_table/blocks/levitite.json` with a simple self drop. Then the quest and donation can stay. Not tested: the block may be removed without using its loot table `[unverified]`. It also goes against the design of the mod.

**Netherite Upgrade Template** (`tech.lava_suit`, `tech.netherite_drill`): `bastion_treasure` 100%, `bastion_other` 1 in 10, Dungeons and Taverns fort chests 1 in 2 (`fort_inside`) or 1 in 21 (`fort_inside_generic`). Five are needed for both quests: four pieces of armor and one drill. The copy recipe takes diamonds, so one find is enough.

**Dragon's breath** (`tech.dragon_breath`, optional): `ancient_city` about 4% a chest, `ancient_city_center` a little more, `dread_citadel` 2 in 45 a roll. Fine for an optional quest.

**Redstone veins** (Age 6 donation, 32 `raw_redstone`): veins of one ore are 128 chunks (2048 blocks) apart and the finder sees 25 chunks. One scan finds redstone in about 16% of places. Change one of these:
- lower the spacing of the redstone vein in a datapack from 128 to 64, or
- lower the goal from 32 to 16. This helps less, because the search is the hard part.

## New quest proposals (JSON)

35 quests: 18 `core`, 17 `optional side quest`. Add them to the end of `tech.json`.

| Age | Now | Core after | Optional new | Note |
|---|---|---|---|---|
| 1 | 11 | 18 | 8 | Above the 9 to 11 goal on purpose: both big packs spend most quests here |
| 2 | 11 | 13 | 2 |  |
| 3 | 12 | 14 | 3 | rail_line moves to Age 5 |
| 4 | 11 | 13 | 0 |  |
| 5 | 11 | 14 | 1 | rail_line moves in |
| 6 | 10 | 10 | 2 | affix_template moves to Age 10 |
| 7 | 11 | 11 | 0 |  |
| 8 | 10 | 10 | 0 |  |
| 9 | 5 | 6 | 1 |  |
| 10 | 7 | 7 | 0 | affix_template moves in as optional |

"Now" counts optional quests that exist already.

With all of them, tech points before Age 10 rise from 1740 to 2220. The point goals then ask for a smaller share: 16% instead of 20% for Age 2, and 49% instead of 53% for Age 10. Raise the goals if the old pace should stay.

To check in the game before use: pickup of the sprint key as train whistle key (from the `TrainHUD` class in the Create jar), and the lightning rod on top of the experience block (from `ExperienceLightningCharger` in the CEI jar).

### `core`

```json
[
  {"key": "tech.goggles_and_wrench", "age": 1, "title": "Kitted Out", "goal": "craft Engineer's Goggles and a Wrench.", "howto": "both need gold sheets: press gold ingots. Wear the goggles and look at a machine to see its speed and stress. Use the wrench to turn blocks, or sneak and use it to pick them up.", "points": 10, "icon": "create:goggles", "deps": ["tech.mechanical_press"], "tasks": [{"type": "advancement", "advancement": "create:wrench_goggles", "title": "Goggles and a wrench", "icon": "create:goggles"}]},
  {"key": "tech.gears_and_stress", "age": 1, "title": "Stress for Nerds", "goal": "change a speed with cogwheels and read the stress of your network.", "howto": "let a large cogwheel turn a small one: the small one turns twice as fast. Put a Stressometer in the shaft line and look at it with your goggles. When the stress is over the limit, everything stops: add another water wheel.", "points": 20, "icon": "create:stressometer", "deps": ["tech.goggles_and_wrench"], "tasks": [{"type": "advancement", "advancement": "create:shifting_gears", "title": "Connect a large and a small cogwheel", "icon": "create:large_cogwheel"}, {"type": "advancement", "advancement": "create:stressometer", "title": "Read a Stressometer", "icon": "create:stressometer"}]},
  {"key": "tech.mixer_and_cardboard", "age": 1, "title": "Pulp Fiction", "goal": "run a Mechanical Mixer and make 16 Cardboard.", "howto": "craft a Mechanical Mixer from andesite casing, a cogwheel and a whisk. Put it above a Basin with one empty block between them. Mix four sugar cane, bamboo or saplings with a little water into pulp. Press the pulp into cardboard.", "points": 20, "icon": "create:mechanical_mixer", "deps": ["tech.mechanical_press"], "tasks": [{"type": "advancement", "advancement": "create:mechanical_mixer", "title": "Mix in a basin", "icon": "create:mechanical_mixer"}, {"type": "item", "item": "create:cardboard", "count": 16}]},
  {"key": "tech.funnels_and_chutes", "age": 1, "title": "Mind the Gap", "goal": "move items with a Funnel and a Chute.", "howto": "put a funnel on a chest to pull items onto a belt, or at the end of a belt to fill the chest. Use the wrench to switch its direction. A chute drops items down, and a fan under it pushes them up.", "points": 10, "icon": "create:andesite_funnel", "deps": ["tech.belts_and_fans"], "tasks": [{"type": "advancement", "advancement": "create:funnel", "title": "Move items with a funnel", "icon": "create:andesite_funnel"}, {"type": "advancement", "advancement": "create:chute", "title": "Move items through a chute", "icon": "create:chute"}]},
  {"key": "tech.plumbing", "age": 1, "title": "Under Pressure", "goal": "pump a fluid through pipes.", "howto": "put a Mechanical Pump between two pipes and turn it with a cogwheel. The arrow shows the flow. Use a wrench on a straight pipe that holds fluid: it becomes a window.", "points": 20, "icon": "create:mechanical_pump", "deps": ["tech.copper_works", "tech.goggles_and_wrench"], "tasks": [{"type": "advancement", "advancement": "create:mechanical_pump_0", "title": "Power a pump", "icon": "create:mechanical_pump"}, {"type": "advancement", "advancement": "create:glass_pipe", "title": "Look into a pipe", "icon": "create:fluid_pipe"}]},
  {"key": "tech.windmill", "age": 1, "title": "A Mild Breeze", "goal": "generate power with a windmill.", "howto": "put a Windmill Bearing where it has room. Glue sails or wool to a frame on its front, at least 8 sail blocks. Click the bearing to start it. More sails give more power.", "points": 20, "icon": "create:windmill_bearing", "deps": ["tech.water_wheel"], "tasks": [{"type": "advancement", "advancement": "create:windmill", "title": "Start a windmill", "icon": "create:windmill_bearing"}]},
  {"key": "tech.ship_controls", "age": 1, "title": "I Declare Thee...", "goal": "steer an airship, name it and read its diagram.", "howto": "put a Steering Wheel on the ship, hold right click and move the mouse to turn it. Place a Nameplate and write the ship's name. Use a Contraption Diagram on the ship to see its mass and lift.", "points": 20, "icon": "simulated:steering_wheel", "deps": ["tech.first_balloon"], "tasks": [{"type": "advancement", "advancement": "simulated:unpowered_steering", "title": "Spin a Steering Wheel", "icon": "simulated:steering_wheel"}, {"type": "advancement", "advancement": "simulated:i_declare_thee", "title": "Name a ship", "icon": "simulated:white_nameplate"}, {"type": "advancement", "advancement": "simulated:measure_once_build_twice", "title": "Read a Contraption Diagram", "icon": "simulated:contraption_diagram"}]},
  {"key": "tech.brass_sorting", "age": 2, "title": "Sorting Office", "goal": "craft a Brass Tunnel, a Brass Funnel and an Attribute Filter.", "howto": "put filters on the funnel and the tunnel to send each item down its own belt. The Attribute Filter sorts by type, for example all things that can be smelted.", "points": 10, "icon": "create:brass_tunnel", "deps": ["tech.brass", "tech.electron_tube"], "tasks": [{"type": "item", "item": "create:brass_tunnel"}, {"type": "item", "item": "create:brass_funnel"}, {"type": "item", "item": "create:attribute_filter"}]},
  {"key": "tech.gyroscope", "age": 2, "title": "The Definition of Up", "goal": "make a Gyroscopic Mechanism and place a Gimbal Sensor.", "howto": "run an iron sheet under Deployers that add a cogwheel, a shaft and a brass nugget, five times in a row. Build a Gimbal Sensor from it. On a ship the sensor gives a redstone signal when the ship tilts, so engines can level it.", "points": 20, "icon": "simulated:gimbal_sensor", "deps": ["tech.deployer"], "tasks": [{"type": "advancement", "advancement": "simulated:convoluted_circumvolutions", "title": "Make a Gyroscopic Mechanism", "icon": "simulated:gyroscopic_mechanism"}, {"type": "advancement", "advancement": "simulated:the_definition_of_up", "title": "Place a Gimbal Sensor", "icon": "simulated:gimbal_sensor"}]},
  {"key": "tech.speed_controller", "age": 3, "title": "Engineers Hate This Simple Trick", "goal": "set an exact speed with a Rotation Speed Controller.", "howto": "craft it from a Precision Mechanism and Brass Casing. Put a large cogwheel on top, power the controller from the side and set the speed on its front.", "points": 10, "icon": "create:rotation_speed_controller", "deps": ["tech.precision_mechanism"], "tasks": [{"type": "advancement", "advancement": "create:speed_controller", "title": "Set a speed", "icon": "create:rotation_speed_controller"}]},
  {"key": "tech.train_whistle", "age": 3, "title": "Choo Choo!", "goal": "sound a whistle on a moving train.", "howto": "put a Steam Whistle on the train before you assemble it. Hold the sprint key while you drive.", "points": 10, "icon": "create:steam_whistle", "deps": ["tech.first_train"], "tasks": [{"type": "advancement", "advancement": "create:train_whistle", "title": "Sound the whistle", "icon": "create:steam_whistle"}]},
  {"key": "tech.postbox", "age": 3, "title": "The Mail Car", "goal": "craft a Postbox for your station.", "howto": "right-click a Train Station with the Postbox, then place it nearby and give it an address. Trains that stop there drop off packages for that address and pick up packages for other ones.", "points": 10, "icon": "create:white_postbox", "deps": ["tech.first_train", "tech.packages"], "tasks": [{"type": "item", "item": "create:white_postbox"}]},
  {"key": "tech.basin_heater", "age": 4, "title": "Heat without Fire", "goal": "craft a Basin Heater.", "howto": "wind four iron wires on a stick for a Resistive Coil. Build the heater on Mechanical Crafters from resistive coils, copper sheets and Conductive Casing. Wire it to your generator and put a Basin on top.", "points": 20, "icon": "powergrid:basin_heater", "deps": ["tech.generator", "tech.wire_spool"], "tasks": [{"type": "item", "item": "powergrid:basin_heater"}]},
  {"key": "tech.fe_inverter", "age": 4, "title": "Two Grids, One Server", "goal": "craft an FE Inverter.", "howto": "make an Electrical Gizmo on a sequenced line. Craft the inverter from it with a copper coil, cardboard and pins. It links Power Grid wires to the FE machines of your Tesla Coil and accumulators.", "points": 20, "icon": "powergrid:fe_inverter", "deps": ["tech.transformer"], "tasks": [{"type": "advancement", "advancement": "powergrid:fe_inverter", "title": "Craft an FE Inverter", "icon": "powergrid:fe_inverter"}]},
  {"key": "tech.experience_hatch", "age": 5, "title": "Spirit-Taking", "goal": "store your own experience in a tank.", "howto": "make an Experience Hatch: use a Block of Experience on a Fluid Hatch. Put it on a Fluid Tank and use it to pour your levels in. The tank now feeds your enchanting machines.", "points": 10, "icon": "create_enchantment_industry:experience_hatch", "deps": ["tech.grindstone"], "tasks": [{"type": "advancement", "advancement": "create_enchantment_industry:spirit_taking", "title": "Store your experience", "icon": "create_enchantment_industry:experience_hatch"}]},
  {"key": "tech.printer", "age": 5, "title": "Copiable Mystery", "goal": "copy an enchanted book with a Printer.", "howto": "craft the Printer from a Spout, a brass sheet and an iron block. Set an enchanted book in its filter slot, pipe in liquid experience and send plain books under it.", "points": 20, "icon": "create_enchantment_industry:printer", "deps": ["tech.experience_hatch"], "tasks": [{"type": "advancement", "advancement": "create_enchantment_industry:copiable_mystery", "title": "Copy an enchanted book", "icon": "create_enchantment_industry:printer"}]},
  {"key": "tech.sigils", "age": 6, "title": "Sigil Casting", "goal": "write an enchantment on a template and stamp it on an item.", "howto": "press a Block of Experience into an Enchanting Template. Put it in the Blaze Enchanter to add an enchantment. Then put the template and the item in the Blaze Forger: it moves the enchantment to the item.", "points": 20, "icon": "create_enchantment_industry:enchanting_template", "deps": ["tech.blazing_enchantment", "tech.blaze_forger"], "tasks": [{"type": "advancement", "advancement": "create_enchantment_industry:sigil_forging", "title": "Enchant a template", "icon": "create_enchantment_industry:enchanting_template"}, {"type": "advancement", "advancement": "create_enchantment_industry:sigil_casting", "title": "Apply a template", "icon": "create_enchantment_industry:blaze_forger"}]},
  {"key": "tech.super_experience", "age": 9, "title": "Lightning Catalysis", "goal": "charge Blocks of Experience with lightning.", "howto": "put a Lightning Rod on top of a Block of Experience under open sky and place more blocks around it. Wait for a thunderstorm. A strike turns the block under the rod into Super Experience, and often some of its neighbours. You need it for the Super Enchanting Template in Age 10.", "points": 20, "icon": "create_enchantment_industry:super_experience_block", "deps": [], "tasks": [{"type": "advancement", "advancement": "create_enchantment_industry:lightning_catalysis", "title": "Make Super Experience", "icon": "create_enchantment_industry:super_experience_block"}]}
]
```

### `optional side quest`

```json
[
  {"key": "tech.millstone", "age": 1, "title": "Grist for the Mill", "goal": "grind something in a Millstone.", "howto": "power a Millstone from below or with a cogwheel beside it and drop wheat in from above. It also makes dyes from flowers.", "points": 10, "icon": "create:millstone", "deps": ["tech.water_wheel"], "tasks": [{"type": "advancement", "advancement": "create:millstone", "title": "Use a Millstone", "icon": "create:millstone"}], "optional": true},
  {"key": "tech.hose_pulley", "age": 1, "title": "Industrial Spillage", "goal": "drain or fill a pool with a Hose Pulley.", "howto": "place a Hose Pulley above a pool, pipe it to a pump and a tank, and turn its shaft to lower the hose.", "points": 10, "icon": "create:hose_pulley", "deps": ["tech.plumbing"], "tasks": [{"type": "advancement", "advancement": "create:hose_pulley", "title": "Lower a Hose Pulley", "icon": "create:hose_pulley"}], "optional": true},
  {"key": "tech.moving_storage", "age": 1, "title": "Drive-by Exchange", "goal": "unload a moving contraption with a Portable Storage Interface.", "howto": "put one interface on the contraption next to its chest and one on the ground facing it. They link when they pass close by each other.", "points": 10, "icon": "create:portable_storage_interface", "deps": ["tech.contraption_actors", "tech.funnels_and_chutes"], "tasks": [{"type": "advancement", "advancement": "create:portable_storage_interface", "title": "Unload a contraption", "icon": "create:portable_storage_interface"}], "optional": true},
  {"key": "tech.ropes", "age": 1, "title": "Learning the Ropes", "goal": "tie two things together with rope.", "howto": "place two Rope Connectors, or a Rope Winch and a connector, and link them with a Rope Coupling. Use it to moor a ship or to lift cargo.", "points": 10, "icon": "simulated:rope_connector", "deps": ["tech.first_balloon"], "tasks": [{"type": "advancement", "advancement": "simulated:learning_the_ropes", "title": "Connect a rope", "icon": "simulated:rope_connector"}], "optional": true},
  {"key": "tech.schematics", "age": 1, "title": "Copy, Paste, Build", "goal": "craft a Schematic Table and a Schematicannon.", "howto": "save a building with an Empty Schematic turned into a Schematic and Quill. Load the file at the table. Give the cannon the schematic, gunpowder and the blocks, and it builds for you.", "points": 20, "icon": "create:schematicannon", "deps": ["tech.funnels_and_chutes"], "tasks": [{"type": "item", "item": "create:schematic_table"}, {"type": "item", "item": "create:schematicannon"}], "optional": true},
  {"key": "tech.toolbox", "age": 1, "title": "Pocket Workshop", "goal": "craft a Toolbox.", "howto": "put it near your building site and fill it. Open the toolbox wheel with its key to link items to your hotbar.", "points": 10, "icon": "create:brown_toolbox", "deps": ["tech.goggles_and_wrench"], "tasks": [{"type": "item", "item": "create:brown_toolbox"}], "optional": true},
  {"key": "tech.package_shop", "age": 1, "title": "Open for Business", "goal": "put goods up for sale on a Table Cloth.", "howto": "link a Stock Ticker and a Table Cloth to your storage network and set a price. Put a seated villager or a Blaze Burner in front of the ticker as the stock keeper. Friends take the goods from the cloth and pay there.", "points": 20, "icon": "create:white_table_cloth", "deps": ["tech.packages"], "tasks": [{"type": "advancement", "advancement": "create:table_cloth_shop", "title": "Set up a shop", "icon": "create:white_table_cloth"}], "optional": true},
  {"key": "tech.remote_control", "age": 1, "title": "Remote Activation", "goal": "switch a Redstone Link with a Linked Controller.", "howto": "place a Redstone Link as receiver and set its two frequency items. Bind the same frequency to a button of the controller, then use the controller and press that key.", "points": 10, "icon": "create:linked_controller", "deps": ["tech.contraption_actors"], "tasks": [{"type": "advancement", "advancement": "create:linked_controller", "title": "Use a Linked Controller", "icon": "create:linked_controller"}], "optional": true},
  {"key": "tech.blaze_cake", "age": 2, "title": "Let Them Eat Cake", "goal": "bake a Blaze Cake.", "howto": "crush netherrack into cinder flour. Press the flour with sugar and an egg in a basin to get the cake base, then fill the base with lava under a Spout. Feed the cake to a Blaze Burner for superheating.", "points": 20, "icon": "create:blaze_cake", "deps": ["tech.blaze_burner", "tech.crushing_wheel"], "tasks": [{"type": "item", "item": "create:blaze_cake"}], "optional": true},
  {"key": "tech.elevator", "age": 2, "title": "Going Up", "goal": "craft an Elevator Pulley.", "howto": "glue a cabin under the pulley and put a Redstone Contact on its side. Place a contact at each floor, facing the one on the cabin, and give each floor a name. Put Contraption Controls in the cabin to pick a floor.", "points": 10, "icon": "create:elevator_pulley", "deps": ["tech.brass"], "tasks": [{"type": "item", "item": "create:elevator_pulley"}], "optional": true},
  {"key": "tech.arm_stoker", "age": 3, "title": "Combust-o-Tron", "goal": "let a Mechanical Arm feed a Blaze Burner.", "howto": "hold the arm before you place it. Click a depot with coal as input and a lit Blaze Burner as output. Then place and power the arm.", "points": 10, "icon": "create:mechanical_arm", "deps": ["tech.mechanical_arm"], "tasks": [{"type": "advancement", "advancement": "create:arm_blaze_burner", "title": "An arm feeds a burner", "icon": "create:mechanical_arm"}], "optional": true},
  {"key": "tech.train_portal", "age": 3, "title": "Dimensional Commuter", "goal": "ride a train through a Nether portal.", "howto": "lay track straight into the portal. Track appears on the other side. Keep the train slow the first time.", "points": 20, "icon": "minecraft:obsidian", "deps": ["tech.first_train"], "tasks": [{"type": "advancement", "advancement": "create:train_portal", "title": "Ride through a portal", "icon": "create:track"}], "optional": true},
  {"key": "tech.typewriter", "age": 3, "title": "Flight Keyboard", "goal": "craft a Linked Typewriter.", "howto": "build it on Mechanical Crafters from buttons, a precision mechanism, transmitters and gold sheets. Put it at the pilot's seat and bind keys to Redstone Link frequencies: one key for each engine or rudder.", "points": 10, "icon": "simulated:linked_typewriter", "deps": ["tech.precision_mechanism"], "tasks": [{"type": "item", "item": "simulated:linked_typewriter"}], "optional": true},
  {"key": "tech.vein_atlas", "age": 5, "title": "Atlas of the Deep", "goal": "craft an Ore Vein Atlas.", "howto": "craft it from a map, a book and quill, a chest and an amethyst shard. It remembers the veins you find and shows them to you.", "points": 10, "icon": "createoreexcavation:vein_atlas", "deps": ["tech.vein_finder"], "tasks": [{"type": "item", "item": "createoreexcavation:vein_atlas"}], "optional": true},
  {"key": "tech.exhaust_smelter", "age": 6, "title": "Waste Not, Want Not", "goal": "craft a Tier 1 Smelting upgrade for a thruster.", "howto": "craft it from blackstone alloy, a furnace, brass sheets and andesite alloy. Fit it to a thruster: the exhaust then smelts items in front of it.", "points": 10, "icon": "createthrusters:processing_upgrade_smelting_t1", "deps": ["tech.blackstone_alloy"], "tasks": [{"type": "item", "item": "createthrusters:processing_upgrade_smelting_t1"}], "optional": true},
  {"key": "tech.control_room", "age": 6, "title": "Control Room", "goal": "craft 6 Advanced Monitors.", "howto": "put them in a wall next to a computer: they join into one big colour screen. Show the state of your factory on it.", "points": 10, "icon": "computercraft:monitor_advanced", "deps": ["tech.advanced_computer"], "tasks": [{"type": "item", "item": "computercraft:monitor_advanced", "count": 6}], "optional": true},
  {"key": "tech.strong_breeze", "age": 9, "title": "A Strong Breeze", "goal": "run a windmill at maximum strength.", "howto": "add sails to a Windmill Bearing until the goggles show no more gain. Build it high up, where nobody flies.", "points": 10, "icon": "create:windmill_bearing", "deps": [], "tasks": [{"type": "advancement", "advancement": "create:windmill_maxed", "title": "Max out a windmill", "icon": "create:windmill_bearing"}], "optional": true}
]
```

## Open questions for the owner

1. Levitite: donate filled fragile tanks (my advice), or make the block drop itself?
2. Blaze Upgrade Template: add the recipe (my advice), or keep it as loot and accept that the group must search a fortress or bastion?
3. May `tech.rail_line` move to Age 5? In Age 3 it needs more than 5000 blocks of hand-made track.
4. Is 18 tech quests in Age 1 fine, or should the new basics go into a chapter of their own?
5. Should the Age point goals rise with the new quests?
6. Redstone veins: closer together, or a smaller donation?
7. Do you want a delivery board or small item rewards, as the other packs have?
