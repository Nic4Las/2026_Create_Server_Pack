# All the Mods 10 Aeronautics (ATM10A)

Researched 2026-12-12. Source shorthand used below:

- `LOCAL` = `E:\Programms\Portable\Prism\instances\All the Mods 10 Aeronautics\minecraft` (pack 0.6.0, read only)
- `0.8.0` = `overrides/` in the newest pack zip, https://mediafilez.forgecdn.net/files/9366/703/ATM10AERO-0.8.0.zip
- `ATM10 8.4` = plain ATM10 zip released the same day (2026-10-29), used for diffs, https://mediafilez.forgecdn.net/files/9366/926/All-the-Mods-10-8.4.zip
- `REPO` = https://github.com/AllTheMods/ATM10-Aeronautics
- `CL x.y` = pack changelog, `https://www.curseforge.com/api/v1/mods/1644918/files/<id>/change-log` (0.5 = 8750371, 0.6.0 = 8908824, 0.7.0 = 9014540, 0.8.0 = 9366703)
- Jar facts come from unpacking the jar or `javap`. Nothing was run.

Local instance caveat: 9 mods are not in the pack manifest (`LOCAL/../flame/manifest.json` vs `mods/.index`) and were
added by the user: CC:Tweaked, Advanced Peripherals, peripheralworks, ccmcp, Create Tweaked Controllers, Tweakerge, MaFgLib,
Forgified Fabric API, Roxy. They are not evidence about the pack.

Quest, script and config texts are "All Rights Reserved" (header in most `kubejs` scripts, hidden quest in each chapter).
**Borrow ideas and mechanisms, never copy text, images or scripts.**

## Bottom line

1. **The pack does not gate Aeronautics, or anything else, behind quests.** Welcome chapter: "quests are optional. Mods are
   not gated behind completing any quests!" (`0.8.0/config/ftbquests/quests/lang/en_us/chapters/welcome.snbt`, quest
   `3708A4780ACEB34E`).
2. **It does not protect Aeronautics from competing travel.** `/home` and `/rtp`, free waystones, and a wood-tier jetpack are
   all available early. It is a useful negative example for Shared Ages, not a template.
3. **No quest detects building or flying.** All Aeronautics tasks are item or checkmark tasks. The mods themselves already
   provide advancements and statistics that do detect it, and FTB Quests can read both. See section 5.
4. **The only Sable tuning is `disable_udp_pipeline = true`** (default is `false`). We should decide on this before launch.
5. Our versions are nearly the same or newer. Our extra risk is in mods that ATM10A does *not* run: MineColonies, CC,
   Iris-Flywheel compat, Carry On, Xaero's. Several have open Sable issues. See section 6.

## 1. Structure

- 67 chapters, about 4,550 quests, in a "Main Questline" group (Chapters 1-4: The Beginning, Allthemodium, The ATM Star,
  Creative) plus mod-guide groups (parsed from `0.8.0/config/ftbquests/quests/chapters/*.snbt`).
- Chapters are almost fully independent. Cross-chapter quest dependencies exist only in Apothic Enchanting (on Apotheosis
  Gear), the Modern Industrialization chapters, and AE2 (9 references to IDs that no longer resolve).
- `quests/data.snbt`: `progression_mode: "flexible"`, `default_reward_team: false`, `default_consume_items: false`,
  `detection_delay: 60`, `show_lock_icons: true`. Nothing is consumed; completion is recorded even when dependencies are unmet.
- Progression pressure comes only from recipes: the ATM alloys (allthemodium, vibranium, unobtainium) and the ATM Star.
- No Aeronautics item is required for the ATM Star. The only KubeJS server script naming Aeronautics-family items is
  `modpack/atm_star_creative.js` (creative thruster, creative vector thruster with a `simulated:gimbal_sensor`, oxidized
  creative blaze cake). Create appears in the star chain only through alternatives such as
  `Ingredient.of(['modern_industrialization:large_advanced_motor',"create:mechanical_arm"])` (`modpack/att_items.js`).

### How Aeronautics is introduced

Aeronautics got its own "Create" chapter group with two chapters in 0.6.0 (CL 0.6.0); "Aeronautics Addons" followed in 0.7.0 and
"Create Addons" in 0.8.0.

| Chapter (0.8.0) | Quests | Tasks |
|---|---|---|
| Create | 90 | 98 item, 2 checkmark |
| Aeronautics | 42 | 57 item, 3 checkmark |
| Aeronautics Addons | 39 | 43 item, 2 checkmark |
| Create Addons | 57 | 62 item, 2 checkmark |

`chapters/aeronautics.snbt` is a hub and spokes, with no dependency on the Create chapter:

```
Physics Assembler (gives Honey Glue) -> "Remember to have fun" heart quest
  -> Propellers (any of wooden / andesite / encased fan)
       -> wheels -> Car
       -> fan + nozzle -> Hovercraft
       -> envelope -> burner OR steam vent -> Balloon
       -> smart OR gyroscopic propeller -> Helicopter
       -> sails -> symmetric sails -> Plane
       -> levitite (optional)
  -> Portable Engine -> steering wheel, springs, swivel bearing, analog transmission
  -> Linked Controller + Redstone Link -> velocity / altitude sensors, throttle, typewriter
```

Good points: one clear start; five finished vehicles as goals; "either/or" steps (`dependency_requirement: "one_completed"`);
rewards are the next parts (16 envelope, 8 sails, engine fuel); an explicit "it will fail, that is fine" quest.

### Upstream recipes (not changed by the pack)

From Aeronautics 1.3.3 `data/aeronautics/recipe/`: the hot air burner costs only andesite alloy, iron plates, redstone and a
`#aeronautics:burner_fire` item. The propeller bearing needs a brass casing, and the gyroscopic bearing also a gyroscopic
mechanism. So balloons are andesite-age and large aircraft are brass-age out of the box. That already fits an Age ladder.

## 2. Disabling and locking mechanisms

There are no stages, no dimension locks and no locked items. What exists:

| Mechanism | Example |
|---|---|
| Recipe remove + harder replacement | Angel Ring: `allthemods.remove([{id:'excessive_utilities:unstable/angel_ring_feather'}, ...])`, then one shaped recipe with nether star, charged sun crystals, captured bat and ghast (`kubejs/server_scripts/mods/Excessive Utilities/angel_ring.js`) |
| Tag blacklist | `allthemods.add('apotheosis:potion_charm_blacklist', ['apothic_attributes:flying', 'apothic_attributes:long_flying', ...])` (`Tweaks/tags.js`) |
| JEI/recipe hiding | Glyph of Nullify Defense removed from recipe viewer (`kubejs/client_scripts/RecipeViewer.js`; CL 0.6.0) |
| Loot/worldgen disable lists | `Tweaks/disable_loot_table_ids.json`, `Tweaks/disable_biome_modifier_ids.json`, each read by a tiny script |
| Operator ban list with client sync | `server_scripts/banlist_script.js` + `client_scripts/server_sync_banlist.js`, reading `server_banlist_config.json` with keys `banned_block_entities`, `banned_items`, `banned_entities`, `remove_recipes_by` |

The last one is the most relevant pattern: **one JSON list drives both server behaviour and the client view.** For us, one
"Age -> item/tag list" JSON could drive recipe blocking, use blocking and tooltips. Write our own.

## 3. Unlocking and advancing

None, in the Shared Ages sense. Rewards are items, XP, random/loot/choice tables, 7 `command` rewards (all Neo Vitae) and 2 toasts.
There are no stages and no team-wide or server-wide state beyond FTB's normal team progress.

## 4. Flight and teleport: what competes with Aeronautics

| Travel | State in ATM10A | Source |
|---|---|---|
| `/home`, `/spawn`, `/rtp` | Available at once and advertised in the Welcome chapter (with cooldowns and limits) | `lang/en_us/chapters/welcome.snbt`, quest `7658C1C663394E85` |
| Waystones | **Free.** `enableCosts = false`; XP cost rules are present but inactive. Wild waystones every 25 chunks, also in villages. Cooldown only for the inventory button, and that button is off | `0.8.0/config/waystones-common.toml`, identical to ATM10 8.4 |
| Waystones on ships | Explicitly supported via "Waystones: Sable" 1.0.7 (tracks waystones on sub-levels, also unloaded ones), so players can teleport *to their airship* | `waystonessable-1.0.7.jar`, classes `SableWaystoneCompat`, `WaystonePositionSnapshotSavedData` |
| Iron Jetpacks | From tier 0 wood to creative, none disabled, config values identical to ATM10. Quest calls them "a beloved way of getting around", with no dependency | `config/ironjetpacks/jetpacks/*.json`; `tips_and_tricks.snbt` `32ECD93A8F2FAB8F` |
| Angel Ring (creative-style flight) | Kept, recipe hardened (nether star + lassos + charged sun crystals) | `angel_ring.js`; PR #33 |
| Just Dire Things flight upgrade | Kept, now needs 2 unstable ingots | `mods/JustDireThings/Recipes.js`; PR #11 |
| Apothic flying potion | Allowed as potion, blocked as permanent charm and from the Infusion Pylon | `Tweaks/tags.js`; PR #11 |
| Mekanism jetpack / elytra / gravitational units | Moved late: polonium, atomic alloy, unobtainium block, nether star. Inherited from ATM10's rebalance | `mods/Mekanism/Rebalance/Units.js` |
| Ars Nouveau flight ritual, glide glyph | **Not restricted.** Plain item quests (`ars_nouveau.snbt` `7471CDF5166D38F0`, `4A41FCBFE985D81E`) | same |
| Elytra variants, Tempad, teleport pad, Mekanism teleporter | Not restricted in KubeJS. Tempad allows interdimensional travel | `0.8.0/kubejs`; `LOCAL/config/tempad.jsonc` |
| EnderStorage / wireless logistics | Not restricted; no script or quest mentions EnderStorage | grep of `0.8.0` |

Why fly a ship, then? The pack gives no mechanical reason. It relies on fun, guides and example pictures (F-15, Blackhawk,
balloon house). Two included mods do create demand, but the pack does not tune or promote them with rewards: *Create
Aeronautics: Delivery Required* (cargo contracts) and *Create: Coasters Simulated* (`0.8.0/config/crash_assistant/modlist.json`).

PR #11 is titled "Creative Flight Rebalance: Part 1". No "Part 2" was found in the issue/PR list. The author tried to make the
flying potion harder and reports it was "basically impossible to **change** the existing brewing recipe" (REPO/pull/11).
**For us: plan on blocking *use* or *effect*, not editing brewing recipes.**

PR #66 made the creative thruster cheaper in star shards so players could afford several.

## 5. Detecting that a player built or flew something

**ATM10A: it does not.** "Assembling a Hot Air Balloon" (`413C0908A7D5814D`) completes when you *own* parts:

```
tasks: [ {item simulated:physics_assembler}, {item aeronautics:white_envelope},
         {smart_filter "or(item(aeronautics:adjustable_burner)item(aeronautics:steam_vent))"} ]
```

Other chapters show the pack knows the better task types (34 advancement, 37 structure, 31 biome, 26 dimension, 152 kill,
13 observation, 2 location tasks).

**What we can use instead, without custom code** (verified in our exact Aeronautics 1.3.3 jar):

Statistics, for the FTB Quests `stat` task (`StatTask.class` exists in ftb-quests 2101.1.30). Defined in `SimStats.class`:

| Stat | Meaning |
|---|---|
| `simulated:interact_with_assembler` | Raised by `AssemblePacket` right after `assembleOrDisassemble()`. **Best "you assembled something" signal.** Counts disassembly too, and is not a check that assembly succeeded |
| `simulated:interact_with_steering_wheel` | Steering wheel used |
| `simulated:portable_engines_fed`, `simulated:simulated_contraptions_named`, `simulated:interact_with_handle`, `simulated:interact_with_contraption_diagram`, `simulated:typewriter_key_presses` | As named |

Advancements, for the `advancement` task (`data/simulated|aeronautics/advancement/*.json`):

| Advancement | Real action |
|---|---|
| `aeronautics:for_every_action` | Powered propeller generates thrust |
| `aeronautics:in_thrust_we_trust` | Propeller bearing assembled |
| `aeronautics:head_in_the_clouds` | Airtight envelope filled with hot air (**a working balloon**) |
| `aeronautics:unidentified_floating_object` | Levitite crystallized |
| `simulated:you_spin_me_right_round` | Swivel bearing assembled |
| `simulated:a_calculated_connection` | Two docking connectors docked (**a good "airport" goal**) |
| `simulated:unpowered_steering` | Steering wheel spun |
| `simulated:i_declare_thee` | Contraption named with a nameplate (**a good "christen the ship" quest**) |
| `simulated:can_we_get_much_higher` | Altitude sensor read at 0% air pressure (hidden) |
| `simulated:far_from_home` | Navigation table target over 5000 blocks away (hidden; this is a *target*, not a trip) |

Credit differs. Player-driven ones use `awardTo(player)` (steering, nameplate, honey glue, diagram, handle). Machine-driven ones
use `awardToNearby`, default a box inflated 10 blocks, so **everyone standing there gets it** (`SimulatedAdvancement.class`). Friendly
for a crew, but a bystander can collect it.

**Actual flight** has no built-in trigger. Options: (a) an FTB `location` task at a remote or high place (proves arrival, not
method); (b) a KubeJS tick check, every few seconds, for "player's tracking sub-level is not null and has moved N blocks", completing an FTB `custom` task.
Sable has the helper `ActiveSableCompanion.getTrackingSubLevel(entity)` (named in sable#818's stack trace). Exposing it safely to
KubeJS is [unverified] and needs a prototype. Sable's public events are only pre/post physics tick and container ready
(`dev/ryanhcode/sable/api/event/`), so there is no ready-made "assembled" event.

## 6. Versions, configs and bug predictions

### Version comparison

| Mod | ATM10A 0.6.0 (local) | ATM10A 0.8.0 | Ours (`mods/*.pw.toml`) |
|---|---|---|---|
| NeoForge | 21.1.250 | 21.1.250 | 21.1.268 |
| Create | 6.0.10 | 6.0.10 | 6.0.10 |
| Aeronautics (bundled) | 1.3.2 | 1.3.2 | **1.3.3** |
| Sable | 2.0.5 | 2.0.6 | 2.0.6 |
| Veil | 4.3.2 (inside Sable) | 4.3.2 (inside Sable) | **4.5.2 standalone** |
| Sodium | 0.8.13 | 0.8.13 | **0.8.14** |
| Iris | 1.8.14-beta.1 | 1.8.14-beta.1 | 1.8.14-beta.1 |
| Iris-Flywheel bridge | none | none (ATM10 8.4 has Colorwheel) | **Iris & Oculus Flywheel Compat 2.4.0** |
| Gadgets & Gizmos | 1.2.3 | 2.0-pre-release-4 | **2.2.1** |
| ModernFix | 5.27.24 | 5.27.27 | 5.28.0 |
| KubeJS / Rhino | build 368 / build 91 | build 368 / build 91 | build 381 / build 85 |

(Sources: `LOCAL/mods`, `0.8.0/config/crash_assistant/modlist.json`, `0.8.0/manifest.json`, our `mods/` and `pack.toml`.)

Reading it:

- **Aeronautics 1.3.3 is a good place to be.** It fixes swivel bearings losing their constraint on reload, honey glue reacting to explosions and
  causing lag, disables hot air rendering under Iris shaders, and adds server-side distance/item checks to packets
  (https://modrinth.com/mod/oWaK0Q19 version 1.3.3+mc1.21.1). ATM10A still ships 1.3.2.
- Those packet checks broke G&G's physics staff ("Invalid Packet" disconnects) until **G&G 2.2.1**
  (https://modrinth.com/mod/Sza3GgEL). Keep G&G at 2.2.1 or later together with Aeronautics 1.3.3.
- **Our Sodium 0.8.14 + Veil 4.5.2 pair is not proven by ATM10A.** Sable 2.0.6 embeds Veil 4.3.2 and only rejects Sodium older than
  0.8.12-alpha.2 (its `neoforge.mods.toml`). If we see render faults on ships, the known-good fallback is ATM10A's set: Sodium
  0.8.13 and *no* standalone Veil. Reese's Sodium Options must then be matched to that Sodium.
- Sable requires Create `[6.0.10,6.1.0)`. Do not move to Create 6.1 ahead of Sable.

### Config: only one deliberate change

The pack ships only `sable-common.toml`. It ships no server config for Sable, Aeronautics, Simulated or Offroad. The generated
files in `LOCAL/config` are all default (compared by script against their own `# Default:` comments, where present).

```toml
# 0.8.0/config/sable-common.toml  (default is false, per SableConfig.class)
disable_udp_pipeline = true
```

Commit "Disable sable UDP pipeline", 2026-07-31 (REPO/commit/716c4eb5). It gives no reason. Upstream issues suggest it:
severe ship desync for one player, cured by turning UDP off (sable#850); join timeouts when the host only forwards TCP
(sable#1703, #1450); decode-error log spam (#394, #1154). Sable's own comment warns of "worse performance and latency".
One user says 2.0.6 still tried UDP with it disabled (#1703, unresolved).

**Suggestion:** if our host forwards UDP on the game port, test with UDP on. Otherwise ship `disable_udp_pipeline = true` from day one.

Other useful defaults and levers (`LOCAL/config`):

- `sable-server.toml`: `sub_level_substeps_per_tick = 2` (1 = cheaper), `sub_level_storage_pruning = false` (experimental; Sable
  2.0.4 notes a "chance of data loss", so leave off).
- `sable-common.toml`: `sub_level_tracking_range = 320`, `sub_levels_with_players_cannot_unload = true`.
- `simulated-server.toml`: `maxBlocksMoved = 128000` (**an obvious cap for a small server**; ATM10A leaves it), `disallowMidAirDisassembly = true`.
- `aeronautics-server.toml`: `propellerBearingThrust`, `smartPropellerThrust`, `hotAirStrength`, `hot_air_burner_max = 500`,
  `steam_vent_hot_air_amount = 5000`. These global multipliers could make ships better per Age. Changing them at runtime is [unverified].
- `createthrusters-common.toml`: thruster thrust and `propulsionUpgradeMaxMultiplier`.

Performance and stability: ModernFix `mixin.perf.dynamic_resources=true`, FerriteCore, ImmediatelyFast, AllTheLeaks,
Connectivity, Invasive Optimizations. Sable-specific compat mods: Waystones: Sable, Functional Storage: Create & Aero, Oritech-Sable Compat.

### What ATM10A drops from ATM10 that we keep

Present in ATM10 8.4, absent in ATM10A 0.8.0 (modlist diff): **MineColonies, CC:Tweaked, Advanced Peripherals, Copycats+,
Hypertube, Colorwheel, When Dungeons Arise, Amendments, Sophisticated Backpacks Create Integration, Sophisticated Storage in Motion**. The pack states only that it wants a leaner pack focused on
Aeronautics (REPO/issues/1), so reading these as incompatibilities would be a guess. The practical point stands: **ATM10A gives
no test evidence for these next to Sable.**

### Predicted trouble spots for our pack

Open upstream issues unless noted, https://github.com/ryanhcode/sable/issues/N. Most are single reports on older versions.

| Risk | Evidence | Action |
|---|---|---|
| MineColonies rack dupes on assembly | #683 (open) | Test. If it reproduces, add racks to `#simulated:non_movable` (tag exists in the Simulated jar) |
| MineColonies + Sable startup crash ("config before loaded") | #1552, Sable 2.0.4/2.0.5 | Test cold start |
| MineColonies pathfinding crash every few hours | #1085 | Watch server logs |
| Carry On on ships hangs the server | #745 | Disable player pickup, blacklist Aeronautics blocks |
| **Teleporting onto a ship** strands the player or crashes the server | REPO#125: Relics Chorus Staff on an assembled ship; server crash, *all assembled contraptions gone*. #745 shows the same hidden far-away ship coordinates | Test every Ars warp/blink, ender pearl, Ars Zero, portals. **A technical reason to keep teleports late** |
| Watchdog hang in player collision near a moving ship | #1629 | Keep backups; test big ships early |
| Create elevators inside ships desync players | #673, #1304 | Warn in the quest text |
| Mobs and boats left behind by moving ships | #1669, Sable 2.0.6 + Aeronautics 1.3.2 | Do not promise livestock transport |
| Link/nixie/filter displays invisible on ships | #1174, reported *with* Iris-Flywheel-Compat 2.4.0, our version (older Sable/Sodium) | Check in first client test |
| Flywheel indirect backend crashes | #842, #1512 | Fallback: Flywheel `instancing` or off |
| Xaero's Minimap stuck on loading | #1109, one report | Test |
| Assembly item dupes | REPO#135 (Hostile Neural Networks machine drops a copy), REPO#138 (wool + slime), both open | Blacklist offending blocks by tag |

## 7. What went badly for them

- Shipped in August without Aeronautics quests; they arrived a month later in 0.6.0 (CL).
- Create: Stuff 'N Additions was dropped in 0.5 for being an MCreator mod (PR #25), listed as re-added in 0.6.0 (CL; it is in `LOCAL/mods`),
  and is absent again from the 0.8.0 mod list. We use it too.
- Functional Storage: Create & Aero vanished from 0.6.0 by accident and needed hotfix 0.6.1 (CL). Lesson: diff the mod list before release.
- Leftovers from the parent pack: impossible quests and configs for absent mods (CL 0.8.0; REPO/pull/154, REPO/issues/116).
- KubeJS/Rhino, AE2, Moonlight and Supplementaries were repeatedly up- and downgraded (CL 0.5-0.7.1).
- Wrench + Ultimine voided whole casing walls (REPO/issues/29). Matters only if we add FTB Ultimine.

## 8. Ideas for Shared Ages

1. **Vehicle goals as milestones.** Keep the five-vehicle shape, but complete each with a *real* signal from section 5. Balloon =
   `head_in_the_clouds`; first ship = `interact_with_assembler` stat plus `unpowered_steering`; airport = `a_calculated_connection`.
2. **Let recipes carry the ladder.** Andesite: balloons and cars. Brass: propeller bearings, gyros. Later: levitite, thrusters.
   Balloons stay open from Age 1, matching "core identity features are never locked".
3. **Do the opposite on travel.** No `/home` or `/rtp`, no early jetpack, no free waystones. Lock Ars glide/flight/warp and
   Ender Storage by Age. We have no Waystones mod, which helps.
4. **Close the side doors.** ATM10A missed none of the obvious ones: potion charms, upgrade modules, pylons. List every flight *effect*, not only items.
   For us include the Apothic flying potion and charm, Stuff 'N Additions jetpacks and Ars rituals.
5. **Give ships a job.** ATM10A does not. Use hand-in quests that need bulk goods or far-away materials, ideally at a docking point.
6. **A server-wide travel upgrade.** If runtime config changes prove workable, raise propeller or hot-air strength per Age so every existing ship improves at once.
7. **An "it's okay to crash" quest** and either/or steps with starter parts as rewards.
8. FTB Filter System powers their "any of these" item tasks. We do not have it; add it or use tags.

## Open questions

- Is UDP reachable on our host's game port?
- Can KubeJS read "player is on a moving sub-level" cheaply? Needs a small prototype.
- Why MineColonies and CC were left out of ATM10A is not documented.
