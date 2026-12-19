# Shared Ages play review

Static review of all 354 quest records, including at least 20 full instructions per path, and the generated Age descriptions. The build check passes. Times below are design estimates for six friends, not playtest data.

## Must fix

### 1. Give the first six players six jobs

**0–15 minutes.** The Ages chapter tells a player “Other teams still complete it in their book.” There is only The Server. The next panel explains Submit before anyone knows what to keep. Replace the opening with “We share one book. A tick means someone on this server did it. You can still follow the recipe. Pin Red Horizon. Earn 150 points total, including 20 each in two paths. Ordinary quest checks leave your items alone. Clicking a shipment stack can give it away.” Show the four shipment counts here. Label ordinary quests “Keep” and shipments “Give away”.

**15–45 minutes.** The four large Start here nodes pay 20 each, just 80 together. There are 17 independent starts among 39 icons. A beginner can accidentally choose level 30 enchanting (“The basics”) or a balloon before learning the wheel. Mark one short route per row. Give the two extra players `settlement.drawers` for a quick win with spare oak, and `settlement.bread` to plant the first wheat. Put the campfire alone at the head of Settlement and move the knife and bag into its note.

**45–120 minutes.** Four starts, drawers, wheel, press, village and trade yield exactly 150. The scout might already have sprinted through a village before its task opens. The wizard following the highlighted book reaches Light, while the actual shipment starts one row below at Purple rain. Move the start marker to imbuement, show the spell book as a parallel option, and point straight to the crop-powered jar. Age 2 should arrive around the first hour. Waiting on the 32nd gem after the points fill teaches everyone to watch one machine.

**Five replacements** for Age 1. Adjust the tasks to match.

| Key and current problem | New title | Goal | How to |
|---|---|---|---|
| `settlement.first_camp` “set up a first camp” requires white wool | Start here · Mark home | Craft one campfire. | Burn a log for charcoal. Combine it with three sticks and three logs. Light the meeting spot and post its coordinates. |
| `adventure.first_steps` “Only walking counts” | Start here · Torch trail | Carry eight torches and walk 100 blocks. | Craft torches with sticks and charcoal. Walk without sprinting for the first 100 blocks. Mark the way back. |
| `adventure.village` “Other people” should lose its walking dependency | Find our neighbours | Enter a village. | Follow open ground or a river. Walk between the houses. Share the coordinates so the next visitor can trade. |
| `magic.imbuement` “Purple rain” hides the shipment | Start here · First four Source Gems | Craft an Imbuement Chamber and make four gems. | Look for trees with bright coloured leaves. Combine six Archwood planks and two gold ingots. Use lapis or amethyst on the chamber one at a time. Make a second batch for the eight-gem shipment. |
| `magic.apparatus` “Magic mod mechanic” teaches two pedestals before a three-pedestal recipe | A workbench for spells | Gather an Arcane Core, an Enchanting Apparatus and three Arcane Pedestals. | Stack the apparatus on the core. Put the pedestals within three blocks. For Essences, move all three beside the Imbuement Chamber. |

### 2. Stop selling mandatory production lines as a choice of three

The point test measures breadth over the server's lifetime. By Age 5, 160 in a third path can come entirely from Age 1. A lone player can qualify three paths. Meanwhile `settlement.sugary_bread`, `chef_kitchen`, `mushroom_pizza`, `golden_bread` and `chorus_bread` make five openings depend on one colony's building queue. Asking for half as many dinners still requires a level-four kitchen. The most influential player becomes whoever feeds the builder.

Keep Create as the common craft. Let anyone provision the expedition without inheriting a specialist's entire chapter. Keep colony food in scored quests and the fair. These are proposed **complete replacement manifests**, in opening order. Update quantities in quest notes too. Validate replacement recipes before shipping.

| Age and shipment | Four consumed stacks | Why change it |
|---|---|---|
| 2 · Portal camp | 32 alloy, 16 bread, 4 leather, 8 Source Gems | Leave material for the press and books. |
| 3 · Foundry order | 64 brass, 8 honeycomb, 32 quartz, 16 iron sheets | 12 Fire Essences cost 24,000 source before gems. Let the mage try spells. |
| 4 · Wire the depot | 8 Precision Mechanisms, 16 bread, 8 scrap metal, 32 copper sheets | 24 ordinary plus 8 calibrated eat 32 mechanisms before the train crew keeps one. |
| 5 · Survey launch | 16 electrum, 8 vegetable soups, 16 kelp, 16 glass panes | Avoid asking divers for 32 crystals while teaching them to flee the monument. |
| 6 · Deep mine stores | 8 raw diamonds, 8 mushroom rice, 64 deepslate bricks, 16 books | Leave eight Echo Shards and four shelves off the critical route. |
| 7 · Airship overhaul | 32 blackstone alloy, 8 beef stews, 4 ancient debris, 32 white wool | Provision the hull and crew without a level-five bakery. |
| 8 · Portal works | 4 Eyes, 64 stone bricks, 8 golden apples, 32 torches | Keep twelve more Eyes for the portal. The current 24 compete with `adventure.twelve_eyes`. Spare the enchanted apples and 288 gems. |
| 9 · Flight deck | 64 End Stone Powder, 64 End Stone Bricks, 32 glass, 16 iron sheets | Remove three chorus-dependent orders and let players install the four jars from `magic.source_reserve`. |
| 10 · Fairground rigging | 16 levitite, 8 cakes, 32 End Rods, 8 rockets | Spend the finale preparing a party instead of surrendering the first Enderite and 16 tickets home. |

**Dragon night needs a way home.** `adventure.the_end` says to bring “a bed you never use there”. `adventure.explore_end` offers a thousand-block bridge. Neither tells a cautious crew how to return alive before the fight. Put a respawn bed on the stronghold side. Publish a tested no-kill exit on the Age panel or provide a one-way return from the arrival platform while the dragon lives. Keep personal travel at Nine. Announce the fight separately so the first entrant can leave it for friends.

### 3. Budget for unfinished quests

| Opening | Current goal / available | Increase / previous band excluding optional | Current paths | Six-player hours now | Proposed goal and paths | Target hours |
|---|---|---|---|---|---|---|
| 1 | — | — | — | 0 | — | 0 |
| 2 | 150/740 | 150/720 | 2×20 | 1–2 | 150, 2×20 | 0.75–1.5 |
| 3 | 380/1500 | 230/740 | 2×50 | 4–7 | 380, 2×50 | 3–5 |
| 4 | 680/2280 | 300/740 | 2×100 | 9–15 | 680, 2×100 | 6–9 |
| 5 | 1070/3060 | 390/760 | 3×160 | 15–23 | 1070, 3×160 | 10–14 |
| 6 | 1550/3870 | 480/730 | 3×230 | 21–31 | 1550, 3×230 | 15–20 |
| 7 | 2110/4690 | 560/700 | 3×310 | 27–39 | 2110, 3×310 | 21–27 |
| 8 | 2750/5490 | 640/690 | 3×410 | 34–47 | 2680, 3×400 | 28–34 |
| 9 | 3400/6180 | 650/630 | 3×510 | 42–57 | 3180, 3×500 | 34–41 |
| 10 | 4040/6740 | 640/510 | 3×600 | 50–68 | 3580, 3×600 | 39–47 |

Count a four-hour evening once. Assume two makers, two roaming players, a builder and a mage, initially 7–9 twenty-point completions per shared hour, later 3–5, with shipment work overlapping. Seed, attendance and builder downtime dominate the ranges. Record when points, paths and each stack finish separately.

These are cumulative hours. The early dead zone is surplus points while waiting for bread. Late, a crew entering Nine exactly on threshold owes 640 from a band containing just 560 **including** optional quests. Flight school becomes old-quest cleanup. Without Tech or optional quests the other paths offer 4,470 before Ten. The original goal takes 90% of those. The revision takes 80%. Recalculate after edits to points and optional flags. Preserve the three-path floor and leave time to enjoy Homecoming.

## Should fix

### 4. Give each opening a scene people can join

In Tech, Settlement, Adventure, Magic order, these are the first invitations I would put on the Age card. Distinguish newly usable equipment from suggested outings.

| Age | Player experience and edit |
|---|---|
| 2 · Red Horizon | Brass, iron bags, Nether and Mage book scatter the party. Pack the bags for `tech.blaze_burner`. Mark the portal and have the home crew ready the mixer. |
| 3 · The Night Mail | Trains, freight depot, Structure Compass and Starbuncle sorting never deliver mail. Move `tech.last_train_home` here after `conductor`. Replace its transmitter prerequisite and instructions with a chest wagon. Send bread to a mapped village by scheduled train. Leave 5,000 blocks as a stretch ride. |
| 4 · Live Wires | Power, market, wrecks and enchanted shelves feel like separate updates. Put `tech.sonar` beside `adventure.sunken` in the briefing. Light a salvage market where divers supply the enchanter. |
| 5 · Deep Drill | The rig leads. Foremen, Gateways and Deepshelves barely meet. Send the first output to town, let scouts mark the mine, and put the library at the pithead. |
| **6 · Deep Fire, weakest** | Another “Deep”, another Nether visit, storage trim and an optional Archmage behind a hunt. Rename **The Furnace Run**. Fly a controller-equipped ship to the portal, serve `settlement.server_feast`, map a Nether road and demonstrate four foci. |
| 7 · The Long Reach | Transmitters bypass trains. Bees feel local, sky sites hostile, both advertised magic toys optional. Lead with an outpost receiving combs by rail, a scout’s colour-coded pouch and `magic.ritual_circle` for clear skies. |
| 8 · Far Shore | Levitite, purpur, the End and remote jars put the entire evening behind one expedition. Give stay-at-home players a landing pad and garden plot to prepare before departure. |
| 9 · Open Skies | Jetpacks, scrolls, elytra and portals can empty stations immediately. Run a first-flight circuit over earlier builds, ending at `tech.fuel_station`. Mount destination signs at the old platforms. |
| **10 · Homecoming, second weakest** | Chunk loaders, bee upgrades, Pinnacle and Nexus send people away. `tech.celebration` waits behind six carriages and a max boiler. Unchain it and `settlement.open_house`. Keep the fair menu optional for visitors. Make the tour the common ending, with optional exhibits from all four paths. |

### 5. Pay for different experiences

Each cell gives **quests / points / optional quests / single crafted item**. The last count means one inventory task for one manufactured, upgraded, infused or scribed object, including equipment and filled vessels. Excludes loot, advancements and batches. Optional counts overlap. Overall optional shares are 1%, 2.5%, 18% and 13%, respectively.

| Age | Tech | Settlement | Adventure | Magic |
|---|---|---|---|---|
| 1 | 11/210/0/0 | 9/190/0/1 | 11/170/2/1 | 8/170/0/0 |
| 2 | 11/220/0/1 | 9/190/0/2 | 10/190/1/0 | 8/160/0/4 |
| 3 | 11/210/0/1 | 9/210/0/1 | 10/200/2/1 | 8/160/0/4 |
| 4 | 11/200/0/1 | 9/210/0/0 | 11/200/1/2 | 8/170/0/2 |
| 5 | 11/220/0/4 | 9/210/0/2 | 11/210/2/0 | 8/170/2/2 |
| 6 | 11/200/0/6 | 9/210/0/1 | 11/240/3/0 | 8/170/2/4 |
| 7 | 11/190/1/7 | 8/200/0/2 | 11/240/2/1 | 8/170/2/3 |
| 8 | 10/200/0/3 | 7/150/0/1 | 10/190/1/0 | 7/150/1/3 |
| 9 | 5/110/0/3 | 6/160/0/2 | 7/150/2/0 | 7/140/1/4 |
| 10 | 7/170/0/4 | 5/130/2/1 | 6/150/2/0 | 7/170/2/4 |
| **Total** | **99/1930/1/30** | **80/1860/2/13** | **98/1940/18/5** | **77/1630/10/30** |

- **Crafting.** Magic has a career in source, familiars and public enchanting, but 67/77 quests check inventory alone. Tech Seven has seven single crafts. Pair devices with a named customer and a test. Replace `magic.blaze_enchanter`, which repeats `tech.blazing_enchantment`’s advancement, with a 10-point optional demonstration of the Press glyph at the mine.
- **Proof.** 18/57 forty-point quests check only items. `tech.power_plant` can stay in a backpack. `magic.post_office` even rewards withholding charms until all four are held. Name the kit honestly, then suggest a test, such as running the depot motor after disconnecting its generator. Drop `tech.advanced_controller` and `adventure.enderite_ingot` to 20 unless two independently useful contributions count.
- **Group credit.** Five “every” hunts (`illager_holds`, `soul_searcher`, `minibosses`, `explore_end`, `wanderer`) each read one advancement. “Split up” risks six incomplete personal lists. Use separate biome or structure tasks like `adventure.doorstep`, or explicitly designate one traveller. Flag the five dangerous Age 7 surveys from `sky_ships` through `kisegi` as risky even when only approaching.
- **Chains.** Tech, Settlement, Adventure and Magic have 46, 11, 57 and 6 quests without quest prerequisites. Every Age 7 settlement and magic entry assumes earlier work. A late joiner inherits whatever the team skipped. Open `magic.ritual_circle` directly and replace the 85-citizen step with a public landing pad kit (64 stone slabs, 16 lanterns and a spare bed). Link 100 citizens directly to 75. Nine population targets including `grand_city` pay 360 for variations on beds and recruitment.
- **Copy.** Seven how-tos reach 65 words, six in Magic. Put ingredients in recipe views. Reserve text for placement, controls and visible success. “Look up the recipe … and try it” (`tech.pearlescent`) supplies none. Give playful titles a searchable noun. “Sploosh” and “Not a fluid!” hide the Spout and Source Jars. Distinguish both “Finders keepers” quests.

## Nice to have

### 6. Remember who built the place

Three cheap additions within the existing book and world. Fold the first two into existing text and reuse the vault slot for the third.

1. **Second shift.** A second engineer finds `tech.mechanical_press` ticked. Add a reusable practice note there. Press eight sheets for a labelled repair chest and sign the workshop wall. No duplicate points.
2. **Arrivals board.** Move the notice board idea from `settlement.town_square` to spawn. Keep a map, food, colony contact and three unclaimed jobs there. Ask night owls to log unlocks, routes and the next shortfall. Agree on a departure time for first rides and dragon night. Let shipments finish anytime.
3. **Time capsule.** Replace `magic.arcane_vault`’s repeat of the 32-block portal levy in the original plan with an optional 10-point showcase. Seal day-one predictions under the campfire. Read them on the tour beside `adventure.trophy_wall`. Leave a copy for absent friends.
