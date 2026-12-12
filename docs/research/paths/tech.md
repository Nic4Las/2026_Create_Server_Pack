# Tech / Engineering path: tier ladder, quests, locks, donations

Researched 2026-12-12 for the Shared Ages quest book ([shared-ages.md](../../shared-ages.md),
[building-ages.md](../../building-ages.md)). Nothing was launched.

**Sources.**
- Our recipes: read from the mod jars in `build/test-server/mods` (`data/<modid>/recipe/*.json`, including
  jar-in-jar bundles such as Aeronautics and Gadgets & Gizmos). Recipe ids are quoted as `ns:path`.
- Our ids: checked against the registry dump `docs/registry/items.tsv`, `advancements.tsv`,
  `item_tags.tsv`, `dimensions.txt` (made 2026-12-12 from the test server). Every id in this file was
  checked by script; ids not in the dump are marked **[unverified]**.
- Other packs: `docs/research/create-pack.md` (CABIN, A&B, Endventure, Precision Progression),
  `atm10-aeronautics.md`, `atm10.md`, `ftb.md`, `gated-adventure-and-stages.md`. Cited as
  `create-pack §5` and so on.
- Our current locks: `config/historystages/global/age_2.json` (Nether, `create:mechanical_crafter`,
  `sophisticatedbackpacks:iron_backpack`) and `age_end.json` (End, elytra, all Stuff 'N Additions
  jetpacks, Ars flight/warp).

Points scale used below: **10** small, **20** normal, **40** big group goal.

---

## 0. The short version

1. **Our recipes already make a clean ladder, and the Nether lock at Age 2 is the strongest gate in it.**
   Brass needs a *heated* basin (`create:mixing/brass_ingot`, `heat_requirement: heated`), and the only
   pre-electric heat source is a lit Blaze Burner, which needs a blaze. Electron tubes need polished rose
   quartz, and quartz comes from crushing wheels (a `create:mechanical_crafting` recipe, so it needs a
   mechanical crafter) or from the Nether. So **Age 1 is a true andesite/copper age**: no brass, no electron
   tubes, no deployers, no sequenced assembly with deploying, no tracks, no mechanical crafters.
2. **Trains are not an early feature in Create 6.0.10.** Train Casing = Brass Casing + Sturdy Sheet
   (`create:item_application/railway_casing`, `#c:plates/obsidian` = `create:sturdy_sheet`), Train Controls
   need a Precision Mechanism, and Tracks need a deployer. Trains arrive with the precision tier. This
   conflicts with "trains always free" in building-ages.md only if we lock the precision mechanism: see §5.
3. **Balloons are a genuine Age 1 vehicle**: physics assembler, envelopes, hot-air burner (coal block),
   andesite propellers, steering wheel and the portable engine are all andesite-tier. Powered propeller
   bearings and gyros are brass-tier; levitite needs End stone. This matches `create-pack §5 Aeronautics`.
4. **Suggested tech ladder: 9 content tiers** (Andesite, Nether & Brass, Precision & Rails, Electric,
   Industry & Enchanting, Netherite & Thrusters, Ender Logistics, The End, Endgame) plus a capstone tier
   of group projects. That fills a 10-Age ladder with one new tech headline per Age.
5. **Top hazards:** the Stuff 'N Additions **copper jetpack is craftable in Age 1** (no deployer needed;
   already locked in `age_end`); Hypertubes are brass-tier by recipe and must be locked; Ultimate Factory
   and MineColonies produce Nether/End materials without visiting those dimensions; Create Enchantment
   Industry's infuser bypasses Apotheosis limits (`atm10 §6.2`); locking the precision mechanism also
   delays trains.

---

## 1. Natural tier ladder

### 1.1 Gating facts from our recipes

| Fact | Recipe evidence |
|---|---|
| Andesite alloy is hand-craftable (iron *or* zinc nuggets + andesite) | `create:crafting/materials/andesite_alloy`, `..._from_zinc` |
| Brass needs a heated mixer | `create:mixing/brass_ingot` (`heated`); no other brass ingot recipe exists |
| Blaze Burner has no recipe; it is an Empty Blaze Burner (netherrack + iron plates) used on a blaze | `create:crafting/kinetics/empty_blaze_burner`; no output recipe for `create:blaze_burner` |
| Power Grid's Basin Heater gives basin heat up to the highest level (ponder text "When given enough power the heater can give the highest level of heat"), but it is a `create:mechanical_crafting` recipe | `powergrid:mechanical_crafting/basin_heater` |
| Electron tube = polished rose quartz + iron sheet; rose quartz = quartz + redstone | `create:crafting/materials/electron_tube`, `create:crafting/materials/rose_quartz` |
| Overworld quartz only via **crushing** (diorite, limestone) | `create:crushing/diorite`, `create_ultimate_factory:crushing_limestone`; no milling recipe makes quartz |
| Crushing wheels need a mechanical crafter | `create:mechanical_crafting/crushing_wheel` |
| Mechanical crafter = brass casing + electron tube | `create:crafting/kinetics/mechanical_crafter` |
| Precision mechanism and train track are sequenced assembly **with deploying** | `create:sequenced_assembly/precision_mechanism` (5 loops), `create:sequenced_assembly/track` |
| Deployer = andesite casing + brass hand + electron tube | `create:crafting/kinetics/deployer` |
| Sturdy sheet = powdered obsidian (crushing) + lava (spout) + 2x press | `create:sequenced_assembly/sturdy_sheet` |
| Hot-air burner fuel tag `#aeronautics:burner_fire` = `minecraft:coal_block` | `item_tags.tsv` |
| Portable engine core is cutting + pressing only (no deployer) | `simulated:sequenced_assembly/engine_assembly` |

### 1.2 Where Nether or End materials are truly required

| Needs the **Nether** (or loot) | Why |
|---|---|
| Brass, and everything with brass casing, brass sheets or brass nuggets | blaze for the heated mixer |
| Electron tubes at scale, deployers, sequenced assembly with deploying, crushing wheels, mechanical crafters | quartz (crusher needs crafter needs brass) |
| Precision mechanism, gyroscopic mechanism, tracks, sturdy sheet | deployers / crushing wheels |
| All Thruster mod blackstone tech: `createthrusters:blackstone_alloy` (blackstone + lava), computation mechanism, RCS thruster, control computers, processing/propulsion upgrades; `createthrusters:thruster` (empty blaze burner = netherrack) | blackstone, netherrack |
| `create_dragons_plus:blaze_upgrade_smithing_template` (blaze rod + netherrack) and so all CEI Blaze machines | blaze rod |
| Ender eyes (blaze powder): Ender Storage, Ender Transmission, CC Ender Modem, Ore Vein Finder, Remote Lens, AP Chunk Controller, CRN Penalty Anchor | blaze powder |
| Power Grid acid and batteries (`powergrid:mixing/acid` uses blaze powder) | blaze powder |
| Loconautics fuel: `loconautics:raw_cerisene` = cinder flour + glowstone + lava | netherrack, glowstone |
| Netherite drill, netherite backtank, netherite backpack/jetpack, stack upgrade tier 4 | ancient debris |

| Needs the **End** | Why |
|---|---|
| Levitite: fluid `aeronautics:levitite_blend` (recipe `aeronautics:mixing/levitite_blend`) = end stone powder + zinc nugget + water (heated); bucket item `aeronautics:levitite_blend_bucket` | end stone |
| `railways:track_ender` (end stone brick slab), Encased chorium (popped chorus fruit) | End blocks |
| fluid `create_enchantment_industry:infused_dragon_breath` (bucket `create_enchantment_industry:infused_dragon_breath_bucket`), Dragons Plus dragon's breath | dragon's breath |
| `storagedrawers:portability_upgrade` (shulker shell), `sophisticatedbackpacks:everlasting_upgrade` (end crystal) | End mobs / dragon |

Leaks into earlier tiers are listed in §3.4.

### 1.3 The ladder

| Tier | Gate (from our recipes) | Headline content | Natural Age |
|---|---|---|---|
| **T1 Andesite & Copper** | Andesite alloy, andesite/copper casing. No Nether | Water wheel, windmill, press, cold mixer, fans (wash/smoke/blast), saw, drill, millstone, belts, chutes, andesite funnels, contraptions (bearing, gantry, rope pulley, cart), fluids (pump, spout, drain, tank, hose pulley), backtank + diving, **Create 6 packages** (packager, frogport, chain conveyor, stock link, stock ticker), redstone link + linked controller, schematicannon. **Hot-air balloons** and simple aircraft. Submarine hulls (Deep Seas), Mechanical Extruder, Slice & Dice, C&A rolling mill, CEI grindstone, **CC computers and turtles** (CCBR recipes), basic Advanced Peripherals, drawers/backpacks | Age 1 |
| **T2 Nether & Brass** | Blaze Burner -> brass; Nether quartz -> electron tube -> deployer; brass casing -> mechanical crafter | Brass logistics (brass funnel/tunnel, smart chute, smart observer, threshold switch, display link, nixie, sequenced gearshift), crushing wheels, deployers, full-power steam engines, clockwork bearing, tracks. **Powered aircraft**: propeller bearing, gyroscopic mechanism, smart propeller, gimbal sensor, docking connector, throttle, linked receivers. Thrusters (basic), Create SA heat/steam engines, Trading Floor depot, CC advanced computer | Age 2 |
| **T3 Precision & Rails** | Precision mechanism + sturdy sheet | **Trains** (casing, station, signal, observer, controls, schedule), Steam 'n' Rails couplers/switches, Railways Navigator, Loconautics, mechanical arm, rotation speed controller, potato cannon, extendo grip, kinetic battery, factory gauge. Aircraft: navigation table, linked typewriter, plunger launcher, servo/vector bearings, Avionics controller, Deep Seas sonar, Simulated Gauges | Age 3 |
| **T4 Electric** | Mechanical-crafted motors/generators; capacitor, copper spool, electrical gizmo | Crafts & Additions (alternator, electric motor, tesla coil, accumulator, electrum by charging), Power Grid (generators, motors, transformers, basin heater, solar, batteries, circuits, portable drill/saw), Thruster industrial motor/alternator | Age 4 |
| **T5 Industry & Enchanting** | Precision + sturdy sheet + brass block (drilling rig); blaze template (CEI) | Ore Excavation sample drill, drilling machine, fluid well extractor, diamond drill; CEI blaze enchanter/forger, printer, infuser; factory-gauge logistics networks; Create: Connected sequenced pulse generator; brass extruder | Age 5 |
| **T6 Netherite & Thrusters** | Netherite; blackstone alloy + computation mechanism | Netherite drill/backtank/backpack, thruster computation mechanism, control computers, propulsion upgrades, grappling whisk | Age 6 |
| **T7 Ender logistics & fast travel** | Ender eye / ender pearl (recipes); **mostly an Age lock**, not a recipe gate | Ender Storage, Ender Transmission (item/fluid/energy), Hypertubes, CC Ender Modem, AP chunk controller, Remote Lens | Age 7 |
| **T8 The End** | End stone, chorus, dragon's breath; End dimension lock | Levitite (floating ships), ender track, chorium, dragon's breath enchanting, end-stone extruding; personal flight (`age_end`) | Age 8 |
| **T9 Endgame** | Nether star, beacon, end crystal, Apotheosis mythic materials | Ender Transmission chunk loader, AP overpowered automata cores, CEI affix augmentor/apotheotic templates, Sophisticated inception/everlasting | Age 9 |
| **Capstone** | Group projects, not new recipes | Transcontinental rail line, airship fleet, million-block flight, 1000-emerald trading depot, mega factory | Age 10 |

How this matches the other packs:
- It is the CABIN/A&B shape "one key component per tier" (`create-pack §1`): andesite alloy -> brass ->
  precision mechanism -> (electricity) -> later materials. Like CABIN, trains and logistics are side
  branches you can ignore (`create-pack §1`, bonus chapters 1B/2B).
- It follows the suggested order in `create-pack §8.4`: "andesite + balloons + trains -> brass + propellers
  -> Create logistics packages / Enchantment Industry -> electricity / Ore Excavation diamond drill -> ender
  logistics and netherite drill -> levitite". Two corrections from our jars: trains move from the andesite
  tier to the precision tier, and Create 6 packages are mostly andesite-tier (only the factory gauge needs a
  precision mechanism).
- Precision Progression's "andesite / brass / steel / endgame" (`create-pack §1`) maps onto T1/T2/T3-T6/T9.
  We have no steel mod; netherite and blackstone alloy fill that slot.

---

## 2. Quest candidates per tier

Task syntax is FTB Quests (`building-ages.md`, "Useful task types"; full list in `ftb.md §B0`). "adv"
means an `advancement` task. Prefer advancements that fire on a *real action* (`*_builtin` criteria) over
"have the item". Machine-driven Aeronautics advancements are awarded to everyone within ~10 blocks
(`atm10-aeronautics §5`): friendly for a crew, but a bystander can collect them.

Statistic tasks (`stat`) for Aeronautics, from `atm10-aeronautics §5` (same Aeronautics 1.3.3 jar):
`simulated:interact_with_assembler` (assemble/disassemble), `simulated:interact_with_steering_wheel`,
`simulated:portable_engines_fed`, `simulated:simulated_contraptions_named`. These are custom stats, not in
our registry dump **[unverified against the dump]**.

Loconautics advancements all use the `minecraft:impossible` trigger and are granted from code. Do not use
them as tasks until tested in game, except `loconautics:root` (inventory trigger).
Steam 'n' Rails 0.3.0-beta ships **no** advancements in its jar.

### T1 Andesite & Copper (Age 1)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| **Start here:** Sturdier Rocks | item `create:andesite_alloy` x16 (existing quest) | 20 | Craft 9 andesite + iron or zinc nuggets, or mix them in a basin later |
| The Andesite Age | adv `create:andesite_casing` | 10 | Right-click stripped logs with andesite alloy |
| Harnessed Hydraulics | adv `create:water_wheel` | 10 | Water wheel in flowing water, shaft to a machine |
| A mild Breeze | adv `create:windmill` | 20 | Windmill bearing + sails glued to it, right-click to assemble |
| Bonk! | adv `create:mechanical_press` | 20 | Press over a depot or belt; makes iron/copper/gold sheets |
| Mixing It Up | adv `create:mechanical_mixer` | 10 | Mixer two blocks above a basin; mix andesite alloy |
| Processing by Particle | adv `create:fan_processing` | 10 | Fan through water (washing) or fire (smelting) |
| Kelp Drive | adv `create:belt` | 10 | Belt between two shafts |
| Moving with Purpose | adv `create:contraption_actors` | 20 | Drill or saw on a mechanical bearing or cart: a tree farm or quarry |
| The Copper Age / Sploosh | adv `create:copper_casing`, then adv `create:spout` | 10 | Copper casing; spout over a depot filling bottles |
| Post Production | adv `create:packager` | 20 | Packager on a chest, cardboard from pressed pulp |
| Hungry hoppers | adv `create:frogport` | 20 | Chain conveyor between two large cogs, frogport on it |
| Applied Kinematics | adv `simulated:applied_kinematics` | 10 | Craft a Physics Assembler |
| **First balloon** (Head in the Clouds) | adv `aeronautics:head_in_the_clouds` + stat `simulated:interact_with_assembler` >= 1 | 40 | Closed envelope dome, hot-air burner with coal block below, assemble with the physics assembler |
| Unpowered Steering / I Declare Thee | adv `simulated:unpowered_steering`, adv `simulated:i_declare_thee` | 10 | Steering wheel on the ship; name it with a nameplate |
| Steamless Engine | adv `simulated:steamless_engine` | 20 | Red Portable Engine powering a propeller |
| Hello, Computer | item `computercraft:computer_normal` | 20 | CCBR recipe: basic integrated circuit + andesite alloy + glass panes |
| Dive! | adv `create:diving_suit` | 10 | Copper diving helmet + backtank, jump in water |
| Group: Order Up! | adv `create:stock_ticker` | 40 | Stock link on a vault network, ticker with a mob behind it, first request |

Notes: Age 1 cannot reach brass, so do not ask for `create:display_link`, deployers or tracks here.
`create:windmill_maxed` and `create:pulley_maxed` are good optional 40-point builds.

### T2 Nether & Brass (Age 2)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| Into the Nether | dimension `minecraft:the_nether` | 10 | Share with Adventure; tech players need blazes |
| Sentient Fireplace | adv `create:burner` | 20 | Empty Blaze Burner (netherrack + iron sheets), right-click a blaze |
| Real Alloys | adv `create:brass` | 20 | Mixer over a basin on a lit Blaze Burner: copper + zinc |
| The Brass Age | adv `create:brass_casing` | 10 | Brass ingot on stripped logs |
| Supercharged | adv `create:rose_quartz` | 10 | Nether quartz + redstone, polish with sandpaper |
| Artificial Intelligence | adv `create:deployer` | 20 | Electron tube + brass hand + andesite casing |
| Automated Assembly | adv `create:mechanical_crafter` | 20 | Needs Age 2 (locked before); 2x2 crafters make crushing wheels |
| Wheels of Destruction | adv `create:crushing_wheel` | 20 | Two wheels facing each other, opposite rotation |
| The Powerhouse | adv `create:steam_engine` | 20 | Fluid tank + steam engine + blaze burner + water |
| Full Steam (group) | adv `create:steam_engine_maxed` | 40 | 18 blaze burners, 9x9 boiler, enough water pumps |
| In Thrust We Trust | adv `aeronautics:in_thrust_we_trust` | 20 | Propeller Bearing with sails/blades on an assembled ship |
| Convoluted Circumvolutions | adv `simulated:convoluted_circumvolutions` | 10 | Gyroscopic Mechanism by sequenced assembly (brass nuggets) |
| Airport (group) | adv `simulated:a_calculated_connection` | 40 | Two Docking Connectors (one on a ship, one on the ground) aligned and docked |
| Big Data | adv `create:display_link` | 10 | Display link reading a stockpile onto a display board |
| A New Gauge | adv `create:track_0` | 10 | Tracks by sequenced assembly (deployer + press); prepares T3 |
| Thruster? | adv `createthrusters:thruster` | 20 | Mechanical crafting with empty blaze burner + fluid tank |
| Money Money Money | adv `trading_floor:money_money_money` | 20 | Trading Depot in front of a villager, automated trade |

### T3 Precision & Rails (Age 3)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| Complex Curiosities | adv `create:precision_mechanism` | 20 | Gold sheet, 5 loops of cogwheel/large cogwheel/iron nugget with deployers |
| The Sturdiest Rocks | adv `create:sturdy_sheet` | 10 | Crush obsidian, spout lava, press twice |
| The Locomotive Age | adv `create:train_casing_00` | 10 | Sturdy sheet on brass casing |
| **All Aboard!** | adv `create:train` | 40 | Station, bogey, controls, glue, assemble |
| Conductor Instructor | adv `create:conductor` | 20 | Schedule (sturdy sheet + paper) given to a seated mob |
| Traffic Control | adv `create:track_signal` | 10 | Signals at both ends of a shared track |
| Dynamic Timetables | adv `create:display_board_0` | 20 | Display link on a station, board shows arrivals |
| Ambitious Endeavours (group) | adv `create:long_train` | 40 | Train with 6+ carriages |
| **Field Trip (group line)** | adv `create:long_travel` | 40 | Ride a train seat more than 5000 blocks from where you boarded |
| Busy Hands | adv `create:mechanical_arm` | 20 | Arm moving items between depots |
| Engineers Hate This | adv `create:speed_controller` | 10 | Rotation Speed Controller on a network |
| Thank you for traveling | adv `createrailwaysnavigator:navigator` | 10 | Navigator item; search a connection |
| Thataway! | adv `simulated:thataway` | 10 | Navigation Table placed on a ship |
| Vector? | adv `createthrusters:vector_bearing` | 20 | Swivel bearing + precision mechanism + redstone |
| Physics trains | item `loconautics:bearing_axle` or adv `loconautics:root` | 10 | First Loconautics part; real-physics trains (beta, test first) |

### T4 Electric (Age 4)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| The Electrical Age | adv `powergrid:conductive_casing` | 10 | Zinc ingot on andesite casing (craftable from Age 1, fine as intro) |
| Magic Metal | adv `powergrid:magnet` | 10 | Magnetize andesite alloy |
| Stress through Wires | adv `powergrid:electric_motor` | 20 | Mechanical-crafted motor powered from a generator |
| AC/DC Wannabe | adv `powergrid:transformer` | 20 | Assemble and power a transformer |
| Electronic Wonders | adv `powergrid:electrical_gizmo` | 20 | Sequenced assembly with an integrated circuit |
| Miniaturization | adv `powergrid:circuit_board` | 20 | Etch a circuit with acid (blaze powder) |
| Going Green | adv `powergrid:solar_panel` | 20 | Solar panel by sequenced assembly |
| Alternator | item `createaddition:alternator` | 20 | Mechanical crafting with copper spool; turns rotation into FE |
| Electric Motor (C&A) | item `createaddition:electric_motor` | 20 | Capacitor + copper spool + brass sheets |
| Tesla Charge | item `createaddition:electrum_ingot` x8 | 10 | Charge gold ingots on a depot under a Tesla Coil |
| Kinetic Battery | adv `create_connected:kinetic_battery` | 20 | Charge a Kinetic Battery to full |
| Electro-Zapper | adv `powergrid:zapper` | 10 | Fun reward item |
| Group: Power Plant | item `createaddition:modular_accumulator` x8 + checkmark "base runs on one grid" | 40 | Generators feeding a shared accumulator bank |

### T5 Industry & Enchanting (Age 5)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| Prospector | item `createoreexcavation:vein_finder` | 10 | Amethyst + redstone ore + ender eye; finds infinite veins |
| Sample Drill | item `createoreexcavation:sample_drill` | 10 | Mechanical crafting, needs sturdy sheet |
| **Drilling Rig (group)** | item `createoreexcavation:drilling_machine` | 40 | Brass block, precision mechanism, sturdy sheet; build the multiblock on a vein |
| Diamond Drill | item `createoreexcavation:diamond_drill` | 20 | Diamond block + diamonds on the iron drill |
| Fluid Well | item `createoreexcavation:extractor` | 20 | Pumps infinite fluid veins |
| High Logistics | adv `create:factory_gauge` | 20 | Factory gauge triggers an automatic package request |
| Blaze Enchantry | adv `create_enchantment_industry:blaze_enchantery` | 20 | Blaze burner + upgrade template + enchanting table (smithing) |
| Blazing Enchantment | adv `create_enchantment_industry:blazing_enchantment` | 20 | Feed liquid XP, enchant an item automatically |
| Born Talent of Fire | adv `create_enchantment_industry:born_talent_of_fire` | 10 | Blaze Forger |
| Experienced Engineer | adv `create_enchantment_industry:experienced_engineer` | 10 | Mechanical Grindstone (Age 1 item) turns ore crushing into XP nuggets |
| Copiable Mystery | adv `create_enchantment_industry:copiable_mystery` | 10 | Printer copies an enchanted book |
| Computational Supremacy | adv `create_connected:sequenced_pulse_generator` | 10 | Control chip by sequenced assembly |
| Advanced Computer | item `computercraft:computer_advanced` | 20 | Advanced integrated circuit (mechanical crafting) + brass |
| **Track Factory (group automation)** | adv `create:track_crafting_factory` | 40 | 1000+ tracks from one press: a fully automated sequenced line |

### T6 Netherite & Thrusters (Age 6)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| Swimming with the Striders | adv `create:diving_suit_lava` | 20 | Netherite diving gear (smithing on the copper backtank) |
| Netherite Drill | item `createoreexcavation:netherite_drill` | 40 | Smithing upgrade; drills ancient debris/hardened veins with lava |
| Blackstone Alloy | item `createthrusters:blackstone_alloy` x16 | 10 | Heated mixing of blackstone + copper nugget + lava |
| Computation Mechanism | item `createthrusters:computation_mechanism` | 20 | Sequenced assembly with electron tubes on blackstone sheet |
| I've seen this before | adv `createthrusters:advanced_contraption_controller` | 40 | Advanced Control Computer; autopilot-capable ships |
| Afterburner | item `createthrusters:propulsion_upgrade_t1` | 20 | Thruster + blaze burner + blackstone alloy |
| Physics Unbound | adv `createthrusters:physics_goggles` | 10 | Smart Glasses from aviator's goggles |
| Netherite Backpack | item `sophisticatedbackpacks:netherite_backpack` | 20 | Smithing on a diamond backpack |
| Brass Extruder | item `create_mechanical_extruder:mechanical_brass_extruder` | 20 | "Advanced" extruding: duplicates a catalyst block (obsidian, later end stone) |

### T7 Ender Logistics & fast travel (Age 7)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| Shared Chest | item `enderstorage:ender_chest` | 20 | Colour-coded chest shared by frequency across the world |
| Shared Tank | item `enderstorage:ender_tank` | 10 | Same for fluids |
| Item Transmitter | item `createendertransmission:item_transmitter` | 20 | Mechanical crafting; links two chutes/belts at any distance |
| Fluid and Power Transmitters | item `createendertransmission:fluid_transmitter`, `createendertransmission:energy_transmitter` | 20 | Same for fluids and rotation |
| Hypertube Entrance | item `create_hypertube:hypertube_entrance` | 20 | Smart chute + funnel; players ride the tube |
| **Hypertube Network (group)** | item `create_hypertube:hypertube` x256 + item `create_hypertube:hypertube_accelerator` x4 | 40 | Connect two bases with an accelerated line |
| Ender Modem | item `computercraft:wireless_modem_advanced` | 10 | Unlimited-range rednet |
| Remote Lens | item `railways:remote_lens` | 10 | Watch a train camera remotely |

### T8 The End (Age 8)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| The End | dimension `minecraft:the_end` | 20 | Shared with Adventure |
| End Stone Powder | item `aeronautics:end_stone_powder` x64 | 10 | Crush end stone |
| **Unidentified Floating Object** | adv `aeronautics:unidentified_floating_object` | 40 | Heated mix of levitite blend, let it crystallize in the world |
| Now Available in Pink | adv `aeronautics:now_available_in_pink` (hidden) | 10 | Pearlescent levitite; optional bonus |
| Levitite Tank | item `create_dragons_plus:levitite_fragile_fluid_tank` | 10 | Fragile tank filled with blend |
| Ender Track | item `railways:track_ender` x64 | 10 | Track with end stone brick slabs |
| Chorium | item `createcasing:chorium_ingot` | 20 | Encased: popped chorus + rose quartz + lava |
| Can We Get Much Higher? | adv `simulated:can_we_get_much_higher` (hidden) | 20 | Altitude sensor at 0% air pressure: the build-height airship |
| Dragon's Breath Industry | item `create_enchantment_industry:infused_dragon_breath_bucket` | 20 | Infuse dragon's breath with XP |
| Steam Jetpack | item `create_sa:brass_jetpack_chestplate` | 20 | Only after `age_end` opens personal flight |

### T9 Endgame (Age 9) and Capstone (Age 10)

| Title idea | Task | Pts | How-to |
|---|---|---|---|
| Chunk Loader | item `createendertransmission:chunk_loader` | 40 | Beacon + obsidian (needs a Wither) |
| Overpowered Core | item `advancedperipherals:overpowered_weak_automata_core` | 20 | Nether star on a weak automata core |
| Affix Augmentor | item `create_enchantment_industry:affix_augmentor` | 40 | Nether star + godforged pearl (Apotheosis) |
| Transcendent Overclock | adv `create_enchantment_industry:transcendent_overclock` | 40 | Enchant past the level cap |
| Everlasting Pack | item `sophisticatedbackpacks:everlasting_upgrade` | 20 | Nether star + end crystal |
| Netherite Jetpack | item `create_sa:netherite_jetpack_chestplate` | 20 | Flight ceiling raise (see §3 on height caps) |
| Capstone: Jeff Bezos would be proud | adv `trading_floor:happy_jeff` | 40 | 1000 emeralds from one trading depot |
| Capstone: Experienced Recycler | adv `create_enchantment_industry:experienced_recycler` | 40 | 1,000,000 mB XP from grindstones |
| Capstone: Celebration | item `createthrusters:celebration_thruster` | 20 | Fun trophy; cheap recipe, so pair it with a real goal |
| Capstone: Million-block flight | custom task (KubeJS distance on a ship) | 40 | Pattern from Skies 2: Aero (`ftb.md §A4`, `AERO/.../quest.js`); needs code **[not built]** |
| Capstone: Airship fleet | stat `simulated:simulated_contraptions_named` >= 5 per team | 40 | Five named ships |

---

## 3. Lock candidates

Rule from `create-pack §8.1-8.2`: lock few key components; let recipes carry the rest. Every lock below
pairs with something the player can do right now.

### 3.1 Recommended locks per Age

| Age | Lock | How (History Stages) | Why / hazard |
|---|---|---|---|
| 2 | `minecraft:the_nether` | `dimensions` (exists) | The real brass/quartz gate (§1.1). Keep |
| 2 | `create:mechanical_crafter` | `items` (exists) | Redundant with brass, but stops crafters from loot brass (§3.4). Keep. Note: crushing wheels, Power Grid motors/generators, thrusters and all mechanical-crafting recipes wait for it |
| 2 | `sophisticatedbackpacks:iron_backpack` | `items` (exists) | Fine; gold/diamond/netherite backpacks upgrade from it, so they follow |
| 3 | `create:precision_mechanism` | `items`, `["pickup","loot"]` | The building-ages.md example. **Delays trains** (controls), mechanical arm, factory gauge, Ore Excavation, ender transmitters, navigation table, linked typewriter, extendo grip, potato cannon. Not found in any loot table |
| 4 | Motors and generators: `createaddition:electric_motor`, `createaddition:alternator`, `createaddition:tesla_coil`, `powergrid:electric_motor`, `powergrid:generator_commutator`, `powergrid:generator_induction_rotor`, `powergrid:solar_panel`, `powergrid:basin_heater` | `items` | Prefer items over whole-mod locks: Power Grid and C&A share `#c:wires/*` and `#c:copper_coils` inputs (C&A spools need `#c:wires/copper`; Power Grid coils use the same tag). A `mods` lock on either would break the other's wires |
| 5 | CEI blaze machines: `create_enchantment_industry:blaze_enchanter`, `create_enchantment_industry:blaze_forger`, `create_enchantment_industry:classic_blaze_enchanter`, `create_enchantment_industry:infuser` | `items` | The infuser skipped Apotheosis eterna caps in ATM10 until moved late (`atm10 §6.2`, PR #4255). Same Apotheosis version as ours. Keep `mechanical_grindstone` and `printer` free |
| 5 | `createoreexcavation:drilling_machine`, `createoreexcavation:extractor` | `items` (optional) | Recipe already needs precision + sturdy sheet; lock only if the drilling rig should be the Age 5 headline |
| 6 | `createthrusters:propulsion_upgrade_t1`..`t4`, `createthrusters:advanced_contraption_controller` | `items` (optional) | Thrust multipliers and autopilot; Nether-gated by blackstone anyway |
| 6 | `create_sa:grapplin_whisk` | `items` | Swing-and-boost movement item ("swing from tree to tree and gives a powerful boost", jar lang). Mid-tier travel |
| 7 | **Ender Storage**: whole mod `enderstorage` (`ender_chest`, `ender_tank`, `ender_pouch`) | `mods: ["enderstorage"]` | CABIN/A&B put it after the third tier (`create-pack §5 Flight`); FTB StoneBlock 4 re-adds it late (`ftb.md §A5`). Needs blaze rod anyway |
| 7 | **Ender Transmission**: whole mod `createendertransmission` (`item_transmitter`, `fluid_transmitter`, `energy_transmitter`, `chunk_loader`) | `mods` | Instant logistics at any distance. Chunk loader stays behind a beacon anyway |
| 7 | **Hypertubes**: whole mod `create_hypertube` (`hypertube`, `hypertube_entrance`, `hypertube_funnel`, `hypertube_junction`, `hypertube_accelerator`, attachments) | `mods` | **Recipe is only brass-tier** (`create_hypertube:hypertube` = glass panes + brass sheet; entrance = smart chute). Without a lock it opens at Age 2. CABIN put the entrance behind its brass machine (`create-pack §5`) |
| 7 | `computercraft:wireless_modem_advanced`, `advancedperipherals:chunk_controller`, `railways:remote_lens` | `items` | Unlimited-range comms, chunk loading, remote camera |
| 7 | `createthrusters:entity_launcher`, `createthrusters:powered_zipline` | `items` | Launches entities / zipline travel; brass + precision recipes. Classed as fast travel **[behaviour unverified]** |
| 8 (`age_end`) | `minecraft:the_end`, elytra, `enderitemod:enderite_elytra*`, all `create_sa:*jetpack*` (5 ids), Ars flight/warp | exists | Keep. **Copper jetpack is Age-1 craftable** (`create_sa:copper_propeler_recipe`: copper, andesite alloy, cogwheel, fluid tank, hydraulic engine; the hydraulic engine is filling + 2x pressing, no deployer). The lock is essential |
| 8 | `aeronautics:levitite_blend_bucket`, `aeronautics:levitite` (the blend itself is a fluid) | none needed | End stone is the gate. Lock only if End stone leaks (§3.4) |
| 9 | `createendertransmission:chunk_loader` | via the Age 7 mod lock | Beacon gates it naturally |

### 3.2 What must stay free (do not lock)

- Everything in T1, including balloons, steering, portable engine, packages, CC basic computers.
- `create:andesite_alloy`, `create:brass_ingot`, `create:electron_tube`, `create:sturdy_sheet`,
  `create:track`, `create:railway_casing`: hundreds of recipes use them. Locking one cascades across Aeronautics,
  Steam 'n' Rails, Loconautics, CC (CCBR recipes), Deep Seas and Power Grid.
- `aeronautics:propeller_bearing` and `simulated:gyroscopic_mechanism`: Aeronautics is the intended pre-End flight
  (`shared-ages.md`, Unlock rules).
- Trains (`building-ages.md`: "Always free: basic Create, belts, trains and balloons"). See §5 on the conflict.

### 3.3 Travel: exact ids and when

| Travel / logistics | Ids | Natural tier (recipe) | Recommended |
|---|---|---|---|
| Balloon / simple aircraft | `simulated:physics_assembler`, `aeronautics:adjustable_burner`, `aeronautics:white_envelope`, `aeronautics:andesite_propeller`, `simulated:steering_wheel`, `simulated:red_portable_engine` | T1 | Free from Age 1 |
| Powered aircraft | `aeronautics:propeller_bearing`, `aeronautics:smart_propeller`, `aeronautics:gyroscopic_propeller_bearing`, `simulated:gimbal_sensor` | T2 | Free |
| Thrusters | `createthrusters:thruster`, `createthrusters:small_thruster`, `createthrusters:rcs_thruster` | T2 (Nether) | Free |
| Levitite | `aeronautics:levitite_blend_bucket`, `aeronautics:levitite` | T8 (End) | Free (End-gated) |
| Trains | `create:controls`, `create:track_station`, `create:track` | T3 | Free (but follows any precision lock) |
| Hypertubes | `create_hypertube:*` | **T2** | **Lock to Age 7** |
| Ender logistics | `enderstorage:*`, `createendertransmission:*` | T2-T3 (ender eye, precision) | **Lock to Age 7** |
| Short-range wireless storage | `sophisticatedstorage:storage_link`, `storagedrawers:remote_upgrade`, `storagedrawers:remote_group_upgrade`, `computercraft:wireless_modem_normal` | **T1** (ender pearl from endermen) | Leave free; ranges are local **[range unverified]** |
| Movement items | `create_sa:grapplin_whisk` (T2), `createthrusters:entity_launcher` (T3), `createthrusters:powered_zipline` (T2) | T2-T3 | Lock to Age 6-7 |
| Personal flight | `create_sa:andesite_jetpack_chestplate`, `create_sa:copper_jetpack_chestplate`, `create_sa:brass_jetpack_chestplate`, `create_sa:netherite_jetpack_chestplate`, `create_sa:curios_jetpack`, `minecraft:elytra` | copper jetpack **T1** | `age_end` (exists) |

Extra: also cap jetpack height in `create-stuff-additions.toml` (`create-pack §8.8`; Endventure: andesite 16,
copper 18, brass 24, netherite 30). Ender pearls and Ars blink onto assembled ships can crash Sable servers
(`atm10-aeronautics §6`, REPO#125): one more reason to keep ender logistics and teleports late.

### 3.4 Hazards: leaks and cross-mod dependencies

**Loot leaks** (scan of every `loot_table` in our jars, excluding block drops):

| Item | Found in | Effect |
|---|---|---|
| `create:rose_quartz` | 55 tables, all Integrated Dungeons and Structures (abandoned house, ancient mines, ...) | A few electron tubes in Age 1. Not scalable; acceptable |
| `create:brass_ingot`, `create:brass_nugget`, `create:sturdy_sheet` | IDAS Tinker's Citadel / Workshop vaults; brass nuggets in `suspicious_gravel_train_ruins` | Small brass early. The crafter lock at Age 2 keeps this harmless |
| `minecraft:quartz`, `minecraft:blaze_powder` | Dungeons Arise (illager galley/corsair, plague asylum, small blimp, bandit towers, foundry) | Small. Blaze powder alone does not make a blaze burner |
| `minecraft:netherite_ingot` | Dungeons Arise `aviary`, `heavenly_challenger` (overworld sky structures) | Early netherite drill/backtank possible; small |
| `minecraft:elytra` | Incendium (Nether), Dungeons and Taverns end castle, Enderscape end city, `lootr:chests/elytra` | Locked by `age_end`, `pickup`/`loot` allowed. OK |
| Backpacks, magnet upgrades | Sophisticated Backpacks injects into vanilla chests (mineshaft, pyramid, nether bridge, end city) | Iron backpack lock already allows `pickup`/`loot` |

**Recipe leaks of Nether/End materials:**
- **Create: Ultimate Factory** (`create_ultimate_factory:*`): `haunting_apple` -> chorus fruit (End fruit
  without the End), `crushing_scoria` -> blaze powder and `compacting_blazepowder` -> blaze rod (scoria is
  lava + chocolate, `create_mechanical_extruder:extruding/scoria`), `crushing_netherite` (nether bricks ->
  netherite scrap 0.5%), `compacting_coalblock` (heated) -> diamonds, `crushing_coral` -> heart of the sea,
  `crushing_endstone` -> ender pearls. All need crushing wheels or haunting (soul fire), so they open with
  Age 2, not Age 1. The chorus-fruit route is the real leak: it reaches End-tier chorium early.
- **Create Dragons Plus** `create_dragons_plus:ending/chorus_fruit_from_apple` ("ending" fan processing;
  catalyst not checked) **[unverified catalyst]**.
- **Mechanical Extruder** `extruding/advanced_end_stone`: a brass extruder duplicates End stone from one
  catalyst block. Needs one End stone first, so it is End-gated, but **one looted block (Dungeons and Taverns
  end castle supply chests) is enough** for infinite levitite material.
- **Stuff 'N Additions** `create_sa:netherrack_recipe`: cobblestone + healing potion -> netherrack (needs
  nether wart, so Nether-gated).
- **MineColonies Nether Worker** loot (`minecolonies:recipes/netherworker/trip1..`) returns netherrack, soul
  soil and nether quartz ore without a player entering the Nether. If a colony can run a Nether mine before
  Age 2, quartz and netherrack leak into Age 1 **[unverified: whether the dimension lock stops the hut]**.

**Cross-mod dependencies to respect when locking:**
- Power Grid and Crafts & Additions share wire/coil tags (see §3.1, Age 4). Lock single items, not mods.
- `create_avionics:avionics_controller` and `createaddition:digital_adapter` need CC modems; CCBR rewrites CC
  recipes to need Create parts (`computercraft:computer_normal` needs `#ccbr:basic_integrated_circuits` and
  andesite alloy). Do not lock CC basics.
- Create: Encased variants (`createcasing:*_deployer`, `*_steam_engine`, `*_press`, ...) convert from and back
  to the base machine through tags such as `#create:deployers`. Our Encased version makes variants only *from*
  the base machine, so CABIN's bypass (`create-pack §7.1`, CABIN #394) does not apply. But a lock on a base item
  does **not** lock its variants: lock the tag (`tags`) if you ever lock a machine Encased supports.
- `createoreexcavation:netherite_drill` uses `createoreexcavation:diamond_drill` (smithing).
- Locking by item stops Create machine recipes and mechanical crafters; deployers are "mostly blocked"
  (`gated-adventure-and-stages.md`, History Stages automation). Untested in game.

---

## 4. Donation candidates per tier

Amounts for ~6 active players at 1.0x (the design scales 0.5x-2x). Each Age also needs non-tech donations;
these are the tech share. Donations are for the Age *after* the tier, so they must be makeable with the tier's
own tools (`building-ages.md`: "Never ask for something this Age or a later one locks").

| For Age | Made in | Item | Amount | Why it fits |
|---|---|---|---|---|
| 2 | T1 | `create:andesite_alloy` (existing: 32) | 64-128 | Mixer automation |
| 2 | T1 | `create:belt_connector` | 32 | Kelp farm + crafting |
| 2 | T1 | `aeronautics:white_envelope` | 64 | Wool farm; Endventure used envelopes as a contract (`create-pack §1`) |
| 3 | T2 | `create:brass_ingot` | 128 | Blaze-heated mixing line |
| 3 | T2 | `create:electron_tube` | 32 | Quartz + redstone + sandpaper line |
| 3 | T2 | `create:track` | 256 | Deployer line; prepares the rail Age |
| 4 | T3 | `create:precision_mechanism` | 24 | Showcase sequenced assembly (random loss to scrap) |
| 4 | T3 | `create:railway_casing` | 16 | Sturdy sheet line |
| 4 | T3 | `simulated:gyroscopic_mechanism` | 16 | Aircraft parts line |
| 5 | T4 | `createaddition:copper_spool` | 32 | Rolling mill wire |
| 5 | T4 | `createaddition:electrum_ingot` | 32 | Tesla coil charging |
| 5 | T4 | `powergrid:electrical_gizmo` | 8 | Power Grid sequenced assembly |
| 6 | T5 | `create:experience_block` | 32 | Grindstone XP farm |
| 6 | T5 | `createoreexcavation:raw_diamond` | 16 | Drilling rig output |
| 6 | T5 | `create:sturdy_sheet` | 32 | Obsidian line |
| 7 | T6 | `createthrusters:blackstone_alloy` | 64 | Nether automation |
| 7 | T6 | `createthrusters:computation_mechanism` | 8 | Electron tubes + blackstone sheets |
| 7 | T6 | `minecraft:netherite_ingot` | 4 | Group mining effort |
| 8 | T7 | `minecraft:ender_eye` | 24 | Ender pearl farm + blaze powder; doubles as the End key |
| 8 | T7 | `minecraft:obsidian` | 128 | Extruder at low speed |
| 9 | T8 | `aeronautics:end_stone_powder` | 128 | End stone crushing |
| 9 | T8 | `minecraft:popped_chorus_fruit` | 64 | Chorus farm |
| 10 | T9 | `minecraft:nether_star` | 2 | Wither fights (Adventure overlap) |
| 10 | T9 | `create_enchantment_industry:experience_bucket` | 16 | XP industry |

Mix consumed bulk goods with exploration items, as Endventure does (`create-pack §8.6`), but at these smaller,
scaled amounts instead of a flat 256.

---

## 5. Risks and open questions

1. **Trains vs the precision lock.** Train Controls need `create:precision_mechanism`
   (`create:crafting/kinetics/controls`). If the precision lock sits at Age 3, trains arrive at Age 3. Options:
   (a) accept "Age 3 = The Locomotive Age" and update building-ages.md ("trains always free" means "never
   item-locked"); (b) do not lock the precision mechanism, and lock 4-6 precision *products* instead
   (`create:mechanical_arm`, `create:factory_gauge`, `createoreexcavation:drilling_machine`, ...). I recommend (a):
   it gives Age 3 a strong identity and needs one lock line.
2. **Age 1 is narrower than other packs assume.** CABIN and the create-pack summary list trains as andesite-tier
   (`create-pack §8.3-8.4`); in our 6.0.10 jars they are not. Deployers, brass, display links and crushing wheels
   also wait for the Nether. Age 1 tech content is still large (T1 list), but quests must not ask for these.
3. **Mechanical crafting recipes cannot be done by hand**, as far as the recipe type tells
   (`create:mechanical_crafting`). Not tested in game **[unverified]**. If they could be hand-crafted, crushing
   wheels and therefore quartz would open in Age 1.
4. **Power Grid Basin Heater** is an electric alternative to the blaze burner. It is mechanical-crafted, so it
   cannot break the Age 1 brass gate, but it would if the crafter lock ever moved earlier than the Nether.
5. **Beta mods**: Steam 'n' Rails 0.3.0-beta.2 (no advancements in the jar), Loconautics 0.1.4BETA (all
   advancements `minecraft:impossible`, granted by code), Railways Navigator 0.10.1-beta. None of the other packs
   cover them. Test before writing quests on them; keep them optional side branches.
6. **Not covered by other packs' data**: Power Grid (0.6.2), Loconautics, Create Avionics (needs CC modems),
   Gadgets & Gizmos thrusters 2.2.1, Ultimate Factory, Mechanical Extruder, Deep Seas 3.4.8, Aquatic Ambitions,
   Ender Transmission. CABIN's addon table (`create-pack §5`) covers C&A, CEI, Ore Excavation, Connected,
   Encased, Hypertubes, Extra Gauges, Navigator and CC only.
7. **Statistic ids** (`simulated:*`) come from `atm10-aeronautics §5`, not from our registry dump. Check them in
   the FTB Quests editor's stat picker before use.
8. **Machine-driven advancements reward bystanders** within ~10 blocks (`atm10-aeronautics §5`). Fine for a crew;
   it means "contributors" for an Age should come from donations, not from these quests.
9. **History Stages and automation** are read from code only (`gated-adventure-and-stages.md`). Test: a deployer
   using a locked item, a sequenced assembly producing a locked precision mechanism, a mechanical crafter making a
   locked motor.
10. **Ore Excavation veins and config** were not checked (vein sizes, infinite or finite). Endventure lacks the
    mod; CABIN rebalanced yields (`create-pack §5`). Read `createoreexcavation` server config before sizing the
    raw-diamond donation.
11. **Server load**: drilling rigs, chunk loaders (`advancedperipherals:chunk_controller`,
    `createendertransmission:chunk_loader`) and big ship fleets. Sable keeps sub-levels with players loaded
    (`atm10-aeronautics §6`); `simulated-server.toml` `maxBlocksMoved` is a lever.
12. **How many Ages can tech fill?** Nine content tiers plus one capstone = 10 Ages, one headline per Age.
    If the server ladder has fewer Ages, merge T4 into T5 (electric industry) and T6 into T7, giving 8.

### Counting quests (for setting Age point goals)

Tables above give 13-19 candidates per tier, roughly 250-330 tech points available per tier. With the design's
60-80% rule (`building-ages.md`, "Getting the numbers right") and two paths needed, a tech-heavy group could supply
about 150-250 points per Age from tech alone. Age 2 now needs 100 total, which T1 alone can nearly cover; keep
`minPathPoints` so a second path is still required.
