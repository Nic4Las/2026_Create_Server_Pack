# The full quest path

This is the design of the full Age ladder. It builds on [shared-ages.md](shared-ages.md).
The spec in `tools/quests/spec/` implements it; [tools/quests/README.md](../tools/quests/README.md)
is the format contract. Sources: `docs/research/paths/*.md` (one report per path, with verified ids),
`docs/research/ideation-astra.md` (themes, shipments, signature quests), `docs/research/mod-scout.md`.

## Decisions

- **Ten Ages.** Tech and adventure both have ten real tiers in our jars.
- **Four paths:** `tech`, `settlement`, `adventure`, `magic`. Magic is its own chapter and its own
  score. An Age needs points from 2 paths in Ages 2-4 and from 3 paths from Age 5 on.
  Each feature has one owner path: a Starbuncle sorting items pays magic, a brass sorter pays tech.
  A boss or a dimension is rewarded in one path only (adventure).
- **One team for the whole server.** The script puts every player into one FTB team. Quest
  progress is shared, points are paid once, and the thresholds are a share of the book.
- **Hand-ins are ordinary quest tasks.** The donations of an Age are item tasks on its Age quest
  that take the items. Everyone can submit; the bar is shared. An Age opens when its quest is done.
- **No "different donors" rule.** It needed the custom hand-in. Path diversity and the size of the
  goals carry the cooperation.
- **Points:** 10 = small step, 20 = normal, 40 = big group goal (`size: "big"`). No other values.
- **The Nether opens in Age 2.** It is the real brass gate: brass needs a Blaze Burner.
- **The End opens in Age 8. Personal flight and teleport open in Age 9** (stage `age_end`).
- **Combat is never required.** Every Age of every path has enough points without a boss or a
  hard dungeon. Hard fights are `optional: true` quests.
- **Datapack and loot changes** that the quests rely on live in `kubejs/data/` and
  `kubejs/server_scripts/shared_ages_loot.js`: the Apotheosis world tiers no longer cap Eterna
  (our shelf locks gate enchanting), the two flight affixes are removed, and there are recipes for
  the Ancient Tome, Gilded Blackstone, the first Blaze Upgrade Template and the Explorer's Warp Scroll.
- **No new mod is assumed.** Mod ideas are proposals for the owner (see the plan page).

## The ladder

| Age | Name | Theme | Stage opens |
|---|---|---|---|
| 1 | First Smoke | Andesite and copper. A camp, a village, the first spell | - |
| 2 | Red Horizon | The Nether: Blaze Burners and brass | `age_2` |
| 3 | The Night Mail | Precision mechanisms and trains connect the bases | `age_3` |
| 4 | Live Wires | Electricity, the seas, a market town | `age_4` |
| 5 | Deep Drill | Ore drilling, enchanting machines, strongholds of the Overworld | `age_5` |
| 6 | Deep Fire | Netherite, the deep Nether, the Archmage | `age_6` |
| 7 | The Long Reach | Ender logistics, sky dungeons by airship, finding the stronghold | `age_7` |
| 8 | Far Shore | The End opens. The dragon is a server event | `age_8` |
| 9 | Open Skies | Elytra, jetpacks, spell flight, warp scrolls, Enderite | `age_9` + `age_end` |
| 10 | Homecoming | Capstone group projects, the last and strongest toys | `age_10` |

Stage `age_N` holds what is locked **until Age N opens**. A quest with `age: N` may only need
things that are free in Age N.

### What is available in each Age

| Age | Tech | Settlement | Adventure | Magic |
|---|---|---|---|---|
| 1 | T1: kinetics, fluids, contraptions, packages and frogports, balloons, portable engine, basic CC computers, Deep Seas hulls | S1-S2: camp, Farmer's Delight basics, Town Hall, Builder, Tavern, Warehouse, about 10 citizens | T0-T1: villages, taverns, camps, nearby ruins, YUNG dungeons, shipwrecks, archaeology, biome visits | M1 and the Nether-free part of M2: Novice book, Imbuement Chamber, source jars, tier 1 glyphs, Enchanting Apparatus |
| 2 | T2: Blaze Burner, brass, electron tubes, deployer, Mechanical Crafter, crushing wheels, steam engine, propeller bearings and first real airships | S3: village: Builder L2-3, Sawmill, Smeltery, Stonemason, bees with centrifuge, Create windmill and farm huts | Nether rim: fortress, Incendium biomes, piglin village; far Overworld biome sets | M2-M3: essences, charms, Mage's Spell Book (tier 2 glyphs), hellshelves |
| 3 | T3: Precision Mechanism, trains, Steam 'n' Rails, Railways Navigator, Mechanical Arm, navigation table | S4: town: Town Hall L3, about 25 citizens, Bakery, Freight Depot, colony factories | T2: trial chambers, IDAS landmarks, first affix gear and gems, structure compass | M4: Ars Technica, Source Motor, Ars Creo, Starbuncle logistics |
| 4 | T4: Crafts & Additions electricity, Power Grid | S5: market town: Kitchen L4, Nether Mine, brass factory, Trading Floor | T4: the seas: diving gear, monuments, pirate ships, sunken ships, conduit | Movement glyphs (leap, launch, slowfall), Wixie cauldrons, 45 eterna enchanting |
| 5 | T5: Ore Excavation, Enchantment Industry, factory gauges | S6: rail town: Town Hall L4, colony logistics research, about 50 citizens | T5: illager holds, mansion, ancient city by stealth, labyrinth, basic Gateways | M5: Wilden hunt (optional fight), Mark of Mastery, major foci, deepshelves |
| 6 | T6: netherite tools, blackstone alloy, thruster computers and upgrades | S7: city: Builder L5, University L5, golden bread, a server feast | T6: deep Nether: Incendium castle, sanctum, bastions. Wither optional | M6: Archmage book (tier 3 glyphs, Blink), Elemancy, air foci |
| 7 | T7: Ender Storage, Ender Transmission, Hypertubes, ender modem | S8: capital: 75 citizens, top research, Modular Bees | T7: sky dungeons and elite sites by airship; find the stronghold | Lich staves, top familiars and rituals that are not flight or teleport |
| 8 | T8: End stone, chorus, levitite, ender track | End building palette, chorus research | T8: the End, the dragon as a server event, outer End biomes, Enderscape | M7 without flight: armor upgrade 2, endshelves |
| 9 | Jetpacks | Colony teleport scrolls, chorus bread | T9: End cities, elytra, Enderite | Glide, flight, warp scrolls |
| 10 | T9: chunk loader, overpowered automata cores, affix augmentor; capstone projects | Capstone: the station fair, top bee upgrades | Optional high Gateways, trophies | M8: Warp Nexus, 100 eterna, Focus of Elemancy |

The exact locks are in `tools/quests/spec/ages.json`. Rules for locks:
- Use `unlock_actions: ["pickup", "loot"]` unless there is a reason: players may find and keep
  a locked item, but not craft or use it.
- Never lock: basic Create, belts, balloons, the MineColonies Build Tool and starter huts, Domum
  Ornamentum, blueprint building blocks, Farmer's Delight core blocks, research cost items.
- Trains are never item-locked themselves. They wait for the Precision Mechanism (Age 3).
- History Stages does not stop colony workers. Lock what players craft and use.
- A structure lock does not keep players out: it only cancels their clicks while mobs still hit
  them. Do not lock dangerous structures. Lock the loot item instead.

## Rules for quest authors

- Follow the quest candidates of your path's research report. Its ids are verified. Check every
  other id in `docs/registry/`.
- Core quests per Age and path: tech 9-14, settlement 7-9, adventure 9-11, magic 8-10. Ages 9 and 10
  may have fewer (5-7). Optional side quests come on top; mark them `optional: true`.
- Keep the book readable: at most 2 `deps` per quest, from the same Age or the Age before. After a
  change, run `python -I tools/quests/preview.py` and look at the picture.
- After the build, run `python -I tools/quests/deadlock.py`. It follows recipes, machines and
  dimensions through the locks and must report 0 hard deadlocks. The second-pass reviews that
  led to the current book are in `docs/research/pass2/`.
- Each path has exactly one `start: true` quest in Age 1, `size: "big"`.
- Each Age band of a path has one or two `size: "big"` quests worth 40: a goal for the group.
  Take the signature quests of `ideation-astra.md` where they can be detected.
- Prefer tasks the game can prove: item, advancement, structure, dimension, biome, colony.
  Avoid kill tasks (FTB Quests has an open kill-task bug); use the drop item or an advancement.
  `checkmark` is the last resort, for showcase quests only, and then `optional: true` with 10 points.
- Do not use these advancements, they fail to load: `dungeons_arise:find_thornborn_towers`,
  `dungeons_arise:find_fishing_hut`, `minecraft:wander_add_map`, `minecraft:give_quest_trader_trade`.
- Lootr gives each player a personal chest copy: count places visited, not loot totals.
- Item tasks cannot use item tags. Pick one concrete item.
- Chains: use `deps` to teach an order (press before mixer). Do not chain everything: several
  open entry points per band let newcomers start at once.
- Texts: a goal and a concrete how-to that a beginner can follow. Short, plain sentences.
  No lore paragraphs. Titles may be playful.
- The colony task (settlement only):
  - `{ "type": "colony", "metric": "citizens", "value": 25 }`: a colony the player belongs to has
    at least that many citizens.
  - `{ "type": "colony", "metric": "building", "building": "townhall", "value": 3 }`: that colony
    has this building at this level or higher. `building` is the MineColonies building name
    without namespace, as in the settlement report.
  - `{ "type": "colony", "metric": "research", "research": "<research id>" }`: that colony has
    finished the research.
  Give every colony task a `title` and an `icon`.
- Only edit the file of your own path. Check with `python -I tools/quests/build.py --check`.
  Never run the build without `--check`: one person builds at the end.
