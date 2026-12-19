# Adventure path: second pass (2026-12-18)

Method: structures, structure sets, biome tags, loot tables, advancements and templates were read from the jars in `build/test-server/mods`, plus the configs and the structure starts saved in the test worlds. No game was started. `[unverified]` marks inference or memory.

**Check of the proposals:** the tags, howtos, task changes and new quests below were put into a scratch copy of `tools/quests`. `build.py --check` there said "The spec is valid". A second script checked every proposed id against `docs/registry/` and the new item tasks against the locks in `ages.json`: no new item task is locked in its Age. Nothing in the repo was changed except this file.

## 1. Sources

| Pack | Version | File read |
|---|---|---|
| Dungeon Heroes (DH) | 2.7.5 | [zip](https://mediafilez.forgecdn.net/files/9046/574/Dungeon%20Heroes-2.7.5.zip), `overrides/config/ftbquests/quests/chapters/getting_started.snbt` |
| Medieval MC NeoForge (MMC5) | v18 | [mrpack](https://cdn.modrinth.com/data/EdlfMbVD/versions/jzq4QdUg/Medieval%20MC%20%5BNEOFORGE%5D%20MMC5%20v18.mrpack), chapters `2overworld`, `the_nether`, `9the_eyes`, `3starlightr`, `welcome_to_bmc_fabric_1192` |
| All the Mods 10 (ATM10) | commit `ede1173` | [repo](https://github.com/AllTheMods/ATM-10/tree/ede1173/config/ftbquests/quests/chapters), chapters `apotheosis_gear`, `apotheosis_2`, `bounty_board`, `mainquestline_part_1`. All Rights Reserved: patterns only |

Also downloaded: Better MC BMC5 v54. Only its task types were counted; its Overworld chapter is mostly kill and item tasks, so it is not compared.

## 2. Must fix

| Quest | Problem | Evidence | Fix |
|---|---|---|---|
| `adventure.enderite_scrap` | The howto leads to nothing. Mining the ore with a netherite pickaxe drops no item. The ore must be blown up, then the cracked ore is mined and cooked in a Blast Furnace | enderitemod jar: `enderite_ore` has no loot; explosion turns it into `cracked_enderite_ore`; only a `blasting` recipe makes scrap; advancement text "Find, explode, and smelt" | New howto (section 4) |
| `adventure.salvager` | The Salvaging Table needs 2 `apotheosis:gem_dust`. A player without a gem cannot craft it, and nothing says so. The Age 4 donation (8 scrap) hangs on it | Apotheosis jar, recipe `salvaging_table`; dust comes from an anvil falling on a gem | `"deps": ["adventure.gem"]` and new howto |
| `adventure.elytra` (optional) | There is no item frame. The elytra is in a locked End vault on the ship; the key comes from fighting the city's trial spawners | Enderscape jar: `minecraft:end_cities` set now holds `enderscape:end_city`; loot `enderscape:end_city/elytra_vault` (elytra 100%) | New howto |
| `adventure.end_vault` (optional) | "spawners or chests": the key is only in the spawner reward table | Enderscape jar, `end_city/spawner/key` | New howto |
| `adventure.nebulite` | The advancement fires only for the craft recipe `enderscape:nebulite_from_shards` (4 shards). Smelting does not count | Enderscape jar, advancement `craft_nebulite` | New howto |
| `adventure.illager_holds` | Task 1 accepts only `minecraft:pillager_outpost`. The 11 CTOV outposts do not count, though they look the same to a player | CTOV jar, tag `ctov:pillager_outpost`; CTOV adds them to the outpost set in code `[generation inferred]` | Task 1 to `#shared_ages:outposts` |

## 3. Should fix

| Quest | Problem | Fix |
|---|---|---|
| `adventure.illager_holds` | The hideout has one site per 200 chunks and is underground. Single-id tasks make a 40-point quest hang on it | Task 2 to `#shared_ages:illager_camps`, task 3 to `#shared_ages:illager_bases` (title "An illager base"). Same positions, so the ids stay |
| `adventure.piglins` | The donjon is 5 of 95 weights in a set with spacing 85: about 1 in 19 sites | Task 4 to `#shared_ages:piglin_holds`, title "A piglin stronghold" |
| `adventure.monument` | The Trident Trial Monument is a look-alike and does not count | Task to `#shared_ages:monuments` |
| `adventure.knock_knock` | Howto names giant mushrooms. `dungeons_arise:giant_mushroom` is in no structure set and never generates | Howto and tag |
| `adventure.brush` | Only vanilla archaeology tables count (desert well, ocean ruins, trail ruins). IDAS and Dungeons and Taverns (DnT) ruins do not. `minecraft:desert_pyramid` is switched off by IDAS | Howto |
| `adventure.keep_kayra` | Howto says swamps and forests. The biome tag holds swamps only | Howto |
| `adventure.mirestone` | Ruins are only in `enderscape:corrupt_barrens` | Howto |
| `adventure.nether_keep` | "near fortresses" is wrong: they come from their own set, in any Nether biome | Howto |
| `adventure.totem` | Too vague. Sources are known | Howto |
| `adventure.jukebox` | Otherside is 2% in house chests but 8.4% in ancient city chests | Howto |
| `adventure.deep_music` | 1.5% per sea chest. It is craftable | Howto, and the loot change in section 6 |
| `adventure.far_horizons` | `#c:is_mushroom` also holds BOP `fungal_jungle`, `glowing_grotto` and Quark `glimmering_weald`; `#c:is_spooky` holds the normal dark forest. "Far out at sea" misleads | Howto |
| `adventure.structure_compass` | Recipe needs blocks of many biomes. Howto hides that | Howto. The OmniCompass structure version (4 bricks and a compass) is a cheaper tool, but does not finish this quest |
| `adventure.red_postcard` | `incendium:misc/root` leaves out Toxic Heap | Add "Toxic Heap does not count" to the howto |

Good news: `minecraft:end/find_end_city` was patched by Enderscape and still works. DnT keeps the vanilla ids for strongholds, ancient cities, outposts and swamp huts. Nature's Compass `allowTeleport = true` is only for creative mode and ops, so it is safe.

A useful way to find places that the book never uses: taverns can hold a DnT cartographer who sells maps. The jar has map tables for 13 sites: ancient city, badlands miner outpost, creeping crypt, desert ruin, illager hideout, illager manor, jungle ruin, lone citadel, stray fort, toxic lair, trident trial monument, undead crypt, witch villa.

## 4. New howto texts

```json
{
  "adventure.enderite_scrap": "Enderite ore hides deep in the End islands, at height 8 to 32. A pickaxe alone gives nothing: first blow the ore up with TNT, then mine the cracked ore with a netherite pickaxe. Cook it in a Blast Furnace, not a normal furnace.",
  "adventure.salvager": "first drop a gem and let an anvil fall on it: that makes Gem Dust. Craft a Salvaging Table with 2 Gem Dust (recipe in EMI) and put affixed gear you do not need into it. Common pieces give 1 to 4 scrap each.",
  "adventure.elytra": "End ships float beside some End cities. The elytra is in a locked End vault on the ship, and every player can open it once. The key comes from the trial spawners in the city, so go as a group with milk and good armor.",
  "adventure.end_vault": "the End City Key drops from the trial spawners inside an End city. Beat one as a group, then use the key on a vault. The vault pays every player once.",
  "adventure.nebulite": "mine nebulite ore on the outer islands and craft 4 shards into one Nebulite. Do not smelt the ore: only crafting counts for this quest.",
  "adventure.deep_music": "this disc is rare in sea chests, so craft it: 4 Prismarine Shards, 4 Prismarine Crystals and a Nautilus Shell. Guardians near a monument drop the first two.",
  "adventure.illager_holds": "split up: each find counts for the whole team. The cartographer in a tavern sells maps to the hideout, the villa and the miner outpost. Witches live in swamps, miners in badlands. Use the Structure Compass for the rest. Touch the edge and leave.",
  "adventure.piglins": "wear gold armor all the time. Search crimson forests and Nether wastes with the Structure Compass. A bastion counts as a piglin stronghold. Each find counts for the whole team, so split up. Touch the edge and leave.",
  "adventure.monument": "monuments stand only in deep oceans. Find one with the Structure Compass. Wear your diving gear and swim down to its roof. Guardians shoot lasers, so touch the roof and swim back up.",
  "adventure.knock_knock": "houses are wizard towers, farmhouses, cabins and cafes. Roadside sites are lighthouses, pubs, wells and mushroom houses. Pick one in the Structure Compass. Both kinds are calm. Say hello and look around.",
  "adventure.brush": "craft a brush. Find suspicious sand or gravel in ocean ruins, desert wells or trail ruins: other ruins do not count for this quest. Hold right-click until the item pops out. Not every block holds a sherd, so brush them all.",
  "adventure.far_horizons": "pick each biome in the Nature's Compass. A glowing mushroom cave counts as well as a mushroom island. Dark forests count as spooky. Lush caves are under azalea trees.",
  "adventure.nether_keep": "they can stand in any Nether biome, far apart. Pick Nether Keep or Nether Port in the Structure Compass. Bring fire resistance and blocks for bridges. The quest is done at the outer wall.",
  "adventure.mansion": "buy a woodland explorer map from a cartographer villager, or a manor map from the cartographer in a tavern. The Structure Compass works too. Dark forests are a long way off: take the train or an airship. Step through the front door and back out.",
  "adventure.keep_kayra": "it is a huge castle in swamps. Use the Structure Compass. Stand at the edge, take a screenshot and leave.",
  "adventure.mirestone": "they stand only in the Corrupt Barrens: find that biome with the Nature's Compass. Look for dark grey stone, walk into it and open the chest. It may hold a music disc.",
  "adventure.totem": "woodland mansions and the Great Pyramid in the desert hold totems in their chests. Evokers always drop one. Carry it in your off hand on dangerous trips.",
  "adventure.jukebox": "Otherside comes from ancient city chests, Relic from desert ruins and trail ruins, Pigstep from piglin hamlets, outstations and bastions, Decay from mirestone ruins in the Corrupt Barrens.",
  "adventure.structure_compass": "the recipe needs blocks from many biomes: snow, terracotta, sandstone, dark oak and mossy cobblestone. Let each traveller bring one. Right-click to pick a structure, then follow the needle. Most quests in this chapter get easier with it."
}
```

## 5. Structure variants

### 5.1 Tags that must change or are new (complete lists)

```json
{
  "landmarks_small": ["#nova_structures:firewatch_tower", "#nova_structures:remnants", "nova_structures:well_birch", "nova_structures:well_dark_oak", "nova_structures:well_jungle", "nova_structures:well_oak", "nova_structures:well_savana", "nova_structures:well_spruce", "nova_structures:wild_ruin", "idas:ancient_statue/ancient_statue_desert", "idas:ancient_statue/ancient_statue_jungle", "idas:ancient_statue/ancient_statue_plains", "idas:ruined_well", "dungeons_arise:wishing_well", "biomeswevegone:dripstone_arch", "biomeswevegone:lush_arch", "biomeswevegone:red_rock_arch", "biomeswevegone:rugged_fossil", "supplementaries:road_sign", "minecraft:igloo"],
  "old_ruins": ["nova_structures:desert_ruins", "nova_structures:jungle_ruins", "nova_structures:ruin_town", "nova_structures:wild_ruin", "#nova_structures:remnants", "minecraft:trail_ruins", "idas:ruined_well", "create_structures_arise:createoldruine", "idas:desert_ruins", "idas:ruined_church", "idas:dig_site/dig_site", "idas:dig_site/dig_site_desert", "create_structures_arise:create_ruined_castle", "minecraft:jungle_pyramid"],
  "nether_small": ["#nova_structures:nether_skeleton_towers", "#nova_structures:nether_skeleton_camps", "idas:nether_pump_camp", "idas:animal_den/foxhound_den", "idas:ancient_portal/nether_ancient_portal", "minecraft:ruined_portal_nether", "create_structures_arise:deadlordshouse", "create_structures_arise:obsidiantemple"],
  "idas_calm": ["idas:wizard_tower", "idas:enchantingtower", "idas:botanist", "idas:beekeepers_house", "idas:farmhouse", "idas:fishermans_lodge", "idas:hunters_cabin", "idas:the_log", "idas:cottage", "idas:mason_house", "idas:brickhouse", "idas:wacky_wares", "idas:pumpkin_cafe", "idas:redhorn_guild", "idas:winter_wagon", "idas:abandoned_vineyard", "idas:abandoned_lighthouse", "idas:hermits_hollow", "biomeswevegone:prairie_house", "biomeswevegone:abandoned_prairie_house"],
  "wda_small": ["dungeons_arise:lighthouse", "dungeons_arise:fishing_hut", "dungeons_arise:wishing_well", "dungeons_arise:greenwood_pub", "dungeons_arise:merchant_campsite", "dungeons_arise:mushroom_house", "dungeons_arise:mushroom_village", "dungeons_arise:bathhouse", "dungeons_arise:small_blimp"],
  "dungeon_easy": ["nova_structures:desert_ruins", "nova_structures:jungle_ruins", "nova_structures:creeping_crypt", "nova_structures:undead_crypt", "dungeons_arise:jungle_tree_house", "dungeons_arise:abandoned_temple", "dungeons_arise:illager_campsite", "nova_structures:illager_camp", "idas:castle", "idas:ruined_fort", "idas:haunted_manor", "#betterdungeons:better_dungeons", "minecraft:jungle_pyramid", "idas:abandonedhouse", "biomeswevegone:bog_trial"],
  "dungeon_medium": ["nova_structures:stray_fort", "nova_structures:lone_citadel", "nova_structures:toxic_lair", "nova_structures:badlands_miner_outpost", "nova_structures:illager_hideout", "nova_structures:witch_villa", "dungeons_arise:illager_windmill", "dungeons_arise:mushroom_mines", "dungeons_arise:bandit_village", "dungeons_arise:scorched_mines", "dungeons_arise:coliseum", "dungeons_arise:monastery", "dungeons_arise:thornborn_towers", "dungeons_arise:bandit_towers", "idas:apothecary_abode", "idas:ancient_mines", "idas:ruins_of_the_deep", "biomeswevegone:aspen_manor_1", "biomeswevegone:aspen_manor_2", "dungeons_arise:illager_fort", "idas:pillager_fortress", "idas:labyrinth"],
  "witch_huts": ["minecraft:swamp_hut", "nova_structures:mangrove_witch_hut", "create_structures_arise:createwitchhut", "idas:witches_treestump"],
  "incendium_sites": ["incendium:forbidden_castle", "incendium:sanctum", "incendium:nether_reactor", "incendium:pipeline", "incendium:ruined_lab", "incendium:quartz_kitchen", "incendium:abandoned_tower", "incendium:piglin_village", "incendium:infernal_altar"],
  "outposts": ["#ctov:pillager_outpost"],
  "illager_camps": ["nova_structures:illager_camp", "dungeons_arise:illager_campsite", "idas:pillager_camp"],
  "illager_bases": ["nova_structures:illager_hideout", "dungeons_arise:illager_fort", "dungeons_arise:illager_windmill", "idas:pillager_fortress"],
  "piglin_holds": ["nova_structures:piglin_donjon", "minecraft:bastion_remnant", "create_structures_arise:create_bastion"],
  "monuments": ["minecraft:monument", "nova_structures:trident_trial_monument"],
  "tome_towers": ["apotheosis:tower_leaf", "apotheosis:tower_main", "apotheosis:tower_sand", "apotheosis:tower_spruce"],
  "nether_builds": ["create_structures_arise:darkcastle", "create_structures_arise:create_bastion", "create_structures_arise:obsidiantemple", "create_structures_arise:deadlordshouse", "idas:necromancers_spire"],
  "wonders": ["dungeons_arise:foundry", "dungeons_arise:infested_temple", "dungeons_arise:plague_asylum", "dungeons_arise:mining_complex", "dungeons_arise:ceryneian_hind", "dungeons_arise:illager_fort", "dungeons_arise:monastery", "dungeons_arise:coliseum"],
  "idas_great": ["idas:labyrinth", "idas:desert_pyramid", "idas:tinkers_citadel", "idas:nexus", "idas:pillager_fortress"]
}
```

### 5.2 Every structure task

"Set" is spacing/separation in chunks. All ids are in the registry. "Dead" means it never generates.

| Group or task | Quests | Dead members | Missing variants (generate) | Verdict |
|---|---|---|---|---|
| `villages` | village | `ctov:*/village_underground` (off in config) | none | ok; many found in test worlds |
| `taverns` | tavern | none | none | ok |
| `camps` | doorstep | `idas:desert_camp*`, `lumber_camp_bopmahogany`, `lumber_camp_bygmahogany`, `lumber_camp_bygredwood` (no biome) | none | ok; dead ones sit inside `#idas:campsites`, no harm |
| `landmarks_small` | landmarks | none | `supplementaries:road_sign` (19/10), `minecraft:igloo` (32/8) | extend |
| `old_ruins` | doorstep | none | `idas:desert_ruins`, `ruined_church`, two dig sites, `create_ruined_castle`, `minecraft:jungle_pyramid` | extend |
| `create_relics` | create_relics | none | `crimsite_tower`, `towerofochrum` | leave out on purpose: spawners and lit Blaze Burners, see section 6 |
| `#minecraft:shipwreck`, `#minecraft:ruined_portal`, `#minecraft:mineshaft` | shipwreck, doorstep | none | none | ok |
| `nether_small` | nether_small | `betterdungeons:small_nether_dungeon` (off in YUNG config) | `deadlordshouse` (50/15), `obsidiantemple` (60/15) | change |
| `#betterdungeons:better_dungeons` | yung_dungeon | same Nether one | none | ok, four others work |
| `idas_landmarks` | idas_landmarks | none | none | ok |
| `idas_calm` | knock_knock | none | `idas:hermits_hollow`, BWG prairie houses | extend. `idas:abandonedhouse` has spawners, so it goes to `dungeon_easy` |
| `wda_small` | knock_knock | `giant_mushroom` | none | remove it |
| `minecraft:trail_ruins` | trail_ruins | none | none | ok |
| `dungeon_easy` | easy_dungeon | Nether one through the tag | jungle pyramid, abandoned house, BWG bog trial | extend |
| `sunken` | sunken | none | none (`conduit_ruin` is in `#minecraft:ocean_ruin`) | ok |
| `pirate_ships` | pirates | none | none | ok; members with their own sets are far apart |
| `minecraft:monument` | monument | none | `nova_structures:trident_trial_monument` (200/190) | use `monuments` |
| `minecraft:pillager_outpost` | illager_holds | none | 11 CTOV outposts | use `outposts` |
| `nova_structures:illager_camp` | illager_holds | none | WDA illager campsite, IDAS pillager camp | use `illager_camps` |
| `nova_structures:illager_hideout` | illager_holds | none | WDA illager fort and windmill, IDAS pillager fortress | use `illager_bases` |
| `nova_structures:witch_villa` | illager_holds | none | none | rare (set spacing 80), vanilla swamps only; tavern map |
| `nova_structures:badlands_miner_outpost` | illager_holds | none | none | spacing 60, vanilla badlands only; tavern map |
| `witch_huts` | illager_holds | none | `createwitchhut`, `idas:witches_treestump` | extend |
| `mansions` | mansion | none | none | ok. Manor only in 2 biomes |
| `minecraft:ancient_city` | ancient_city | none | none | ok |
| `frozen_forts` | frozen_forts | none | none | ok |
| `dungeon_medium` | medium_dungeon | none | aspen manors, illager fort, pillager fortress, labyrinth | extend |
| `nova_structures:piglin_camp` | piglins | none | none | common (20/10) |
| `piglin_outstation`, `hamlet` | piglins | none | none | 20 and 40 of 95 in an 85/40 set; compass needed |
| `nova_structures:piglin_donjon` | piglins | none | bastion, Create bastion | use `piglin_holds` |
| `nether_strongholds` | nether_keep | none | none | ok |
| `incendium_sites` | incendium_sites | none | `incendium:infernal_altar` | extend |
| `sky_ships`, `high_towers` | sky_ships, high_towers | none | none | ok. Each WDA giant is 1 of 42 weights at 50/45, so the compass is needed |
| `enderscape:mirestone_ruins` | mirestone | none | none | ok, one biome |

Advancement tasks that stand for a single structure: fortress, bastion, trial chamber, stronghold, Typhon, Keep Kayra, Shiraz, Kisegi, archmage tower, End castle and End lighthouse all generate. The seven biomes of `explore_end` and the eight of `soul_searcher` are all in the biome sources.

## 6. Loot and advancements

| Item | Where, chance per chest | Reachable? | Change |
|---|---|---|---|
| Heart of the Sea | buried treasure 100%; map in every shipwreck map chest | yes, if there are beaches | Sky worlds: see section 7 |
| Nautilus shell (8) | conduit ruin 100%, Ruins of the Deep 48%, hideout fishing 50%, fishing 0.8% | yes, pooled | none |
| Echo shard | ancient city 30%, centre 20% | yes | none |
| `create_high_seas:music_disc_hidden_between_fluent_waters` | 1.5% in sea chests; recipe 4 shards, 4 crystals, 1 nautilus | Crafting needs guardian drops `[unverified]`, so the calm route is weak | raise to 10%, below |
| Pigstep | hamlet treasure 30%, outstation tower 31%, bastion 5.6% | yes | none |
| Otherside, Relic, Decay | ancient city 8.4%; desert ruin temple 14%, trail ruins brushing 8%; mirestone 10.7% | yes | howto only |
| Totem | evoker 100%, evoker chest 33%, IDAS pyramid tomb 28%, labyrinth tomb 32 to 41% | yes, without a kill | howto only |
| Affixed gear, gems | gear 35% vanilla and 30% modded chests; gems 25% and 20% | yes | none |
| Scrap metal | 1 to 4 per common piece | after Gem Dust | dependency |
| Enderite | TNT route only | yes in Age 9 | howto |

Loot chests are Lootr containers (`team_loot = false`), so every player gets a copy. The brushing and bastion advancements still fire through Lootr: its fillers call the same trigger (read from class strings, not tested in game).

Proposed LootJS script, `kubejs/server_scripts/adventure_loot.js`. The method `addTableModifier` is in our LootJS 3.7.0 jar; the rest of the syntax is **[unverified]** and needs one test start:

```js
LootJS.modifiers(event => {
  ['minecraft:chests/shipwreck_treasure', 'minecraft:chests/underwater_ruin_big', 'minecraft:chests/buried_treasure'].forEach(t =>
    event.addTableModifier(t).randomChance(0.10).addLoot('create_high_seas:music_disc_hidden_between_fluent_waters'))
})
```

**Leaks found in structure blocks** (blocks in the templates, not chest loot):

| Structure | Blocks | Effect |
|---|---|---|
| `create_structures_arise:obsidiantemple` (Nether, 60/15) | 4 netherite blocks, 18 Blaze Burners | 36 netherite ingots from Age 2; our plan puts netherite in Age 6 |
| `create_structures_arise:darkcastle` (Nether, 100/70) | 1 netherite block, 12 diamond blocks | same, guarded by spawners |
| `create_structures_arise:towerofochrum` (Overworld, 180/10) | 24 Blaze Burners, some lit; a beacon | brass heat in Age 1, before the Nether |
| `create_structures_arise:crimsite_tower` (Overworld, 150/2) | 7 Blaze Burners, some lit | same |
| `create_structures_arise:createminiskyvillage` (Overworld) | a beacon | beacon early |
| `dungeons_arise:shiraz_palace` | 3 netherite blocks, 12 ancient debris in its pieces | Age 7 target, hard guards: fine |

No script is proposed for these: changing the block drop would also hit blocks that players place. The clean way is a lock or an emptier structure set. See question 1.

Advancements: all used ids exist and their triggers were read. No core quest has a kill as its only way. `adventure.ascent`, `minibosses`, `guardian_boss`, `dragon` and the gateways need fights and are optional. Two core quests read scary but are calm: `twelve_eyes` (clerics sell pearls) and `totem` (chests).

## 7. Sky Archipelago risk

This is an estimate. "Seen" means saved in the 13,982 chunks of the Sky test world; "absent" may be chance. Only the Overworld changes, so Nether and End quests are not affected.

| Risk | Quest targets | Reason |
|---|---|---|
| **High** | `treasure`, `conduit` (Heart of the Sea) | `naturalShoreBiomesEnabled=false`: no beach biome, so no buried treasure |
| **High** | `monument`, `guardian_boss` | Absent. The mod has its own monument placer tied to lagoons, and lagoons are off `[inference]` |
| **High** | `mansion`, `ancient_city` with `echo` and `quiet_steps` | Absent. Both need much flat ground or rock. Deep dark biome exists (501 hits) |
| **High** | `follow_eye`, `twelve_eyes`, `the_end` | Stronghold absent. The mod has a special placer for it, so it may work. If it fails, the main path stops at Age 7 |
| Medium | `keep_kayra`, `shiraz`, `kisegi`, `high_towers`, `wonders` | Absent or not seen; the mod places WDA as experimental, without a ground check |
| Medium | `typhon`, `pirates` | Seven Seas ships absent, but 2 corsairs and a galley were found, sitting on islands |
| Medium | `illager_holds`, `frozen_forts`, `medium_dungeon` | Outpost, swamp hut, stray fort and lone citadel absent; frozen crypt 4 and illager camp seen. The new tags help |
| Medium | `trail_ruins` | Only 1 seen |
| Low | `village`, `tavern`, `landmarks`, `doorstep`, `yung_dungeon`, `trial_chambers`, `tome_tower` | All seen: many villages and taverns, 57 small dungeons, 9 mineshafts, 2 trial chambers, 10 ruined portals, all 4 Apotheosis towers |
| Low | `shipwreck`, `sunken`, `brush` | 6 wrecks (on islands at y 137 to 187: "swim down" in the howto is wrong there), 14 ocean ruins |
| Low | biome quests | Biomes are kept; travel needs bridges or flight |

Run in game, on the Sky world, for each line, with a fresh position each time:

```
/locate structure minecraft:stronghold
/locate structure minecraft:monument
/locate structure minecraft:buried_treasure
/locate structure #minecraft:mineshaft
/locate structure minecraft:ancient_city
/locate structure #shared_ages:mansions
/locate structure #shared_ages:frozen_forts
/locate structure #shared_ages:pirate_ships
/locate structure dungeons_arise:keep_kayra
/locate structure dungeons_arise:shiraz_palace
/locate structure dungeons_arise:kisegi_sanctuary
/locate structure dungeons_arise:typhon
/locate structure minecraft:trail_ruins
/locate structure ctov:pillager_outpost_desert
```

Then go there: `/locate` can name a place where the mod later places nothing. The last id is only an example; pick one from `structures.tsv`.

## 8. Comparison

| | DH | MMC5 | ATM10 | Ours |
|---|---|---|---|---|
| Size read | 201 quests, 1 chapter | 67 quests in 5 chapters | 152 quests in 4 chapters | 98 quests |
| Structure tasks | 46 | 13 | 0 | 38 |
| Kill tasks | 3 | 21 | most of the 50 bounties | 0 |
| Order | 4 biome branches, each dungeon then its relic, 3 relics make 1 Ender eye | loose chains by place and boss | one line to the dragon, bounties beside it | 10 Ages |

| Sub-topic | DH | MMC5 | ATM10 | Our verdict |
|---|---|---|---|---|
| First steps, villages | class choice, outpost; no village | tavern first, then 3 DnT dungeons | tools only | enough, better than all three |
| Small Overworld sites | none | lighthouse | none | enough |
| Big Overworld dungeons | about 20 visits, each with a relic item | 8 visits | none | a bit thin late: add `wonders`, `great_builders` |
| The seas | ocean biome, 2 monuments, pirates | trident monument | elder guardian bounty | enough, the deepest of the four |
| Nether | arena, citadel, bastion, port, donjon | 1 visit, 6 boss kills | skulls, netherite | enough; add one for the Create castles |
| End | castle, lighthouse, gateway, dragon, portal | dragon and 3 bosses, 16 eyes | dragon egg | enough; add the End ship |
| Biome tourism | 6 biome tasks that open branches | none | deep dark | enough (34 biome tasks) |
| Archaeology | none | none | brush, trim template, sniffer egg | enough |
| Compasses and maps | a "teleport" checkmark per dungeon | scrolls as rewards | none | enough; use the tavern maps more |
| Apotheosis | none | 3 quests: reforging, gem, Frontier tier | 30 quests | **thin**: we stop at gem and scrap |
| Spawners | none | none | 36 quests | **missing**: add one optional |
| Gateways | none | none | 2 quests | nearly enough; Summit is missing |
| Bosses | 3 kill tasks | most of the book | bounty board | enough, and optional as wanted |

Patterns they use and we do not:
1. **Visit, then bring back one item from that place** (DH). It proves the trip and gives a trophy. We do it only for echo shards, treasure and discs. For us it should stay optional, because it forces players inside.
2. **A biome opens a branch of dungeons in that biome** (DH). It teaches where to look. Our howtos now name the biome instead.
3. **A repeating ladder 5, 10, 50, 100** (ATM10 bounties). Not recommended: it is combat.
4. **World tier steps as their own line** (ATM10: Haven, Frontier, Ascent, Summit, Pinnacle). We have the first three and the last gate.

## 9. New quests

Counts per Age today: 11, 10, 11, 11, 10, 11, 11, 10, 7, 6. With the four **core** quests: 11, 11, 11, 11, 11, 11, 11, 11, 7, 7, so the rule of 9 to 11 (5 to 7) holds. The **side** quests are all `optional: true` and go above the rule; take them one by one.

### Core

```json
[
{
  "key": "adventure.tome_tower",
  "age": 2,
  "title": "Tower of old books",
  "goal": "find one of the old stone towers.",
  "howto": "these lone towers are the most common big landmark: about one every 400 blocks on land. Look over the treetops from a hill. The chest on top holds enchanted books and sometimes a gem. Step inside and the quest is done.",
  "points": 20,
  "icon": "minecraft:chiseled_bookshelf",
  "deps": [],
  "tasks": [
    {"type": "structure", "structure": "#shared_ages:tome_towers", "title": "Find an old tower", "icon": "minecraft:chiseled_bookshelf"}
  ]
},
{
  "key": "adventure.reforge",
  "age": 5,
  "title": "A second roll",
  "goal": "craft a Simple Reforging Table.",
  "howto": "drop a gem and let an anvil fall on it: that gives Gem Dust. Craft the table from 2 dust, an Enchanting Table, an iron ingot and 3 Smooth Stone. Put in plain gear, Gem Dust and scrap metal, and pay 2 levels: the gear gets bonuses without a fight.",
  "points": 10,
  "icon": "apotheosis:simple_reforging_table",
  "deps": ["adventure.gem"],
  "tasks": [
    {"type": "item", "item": "apotheosis:simple_reforging_table"}
  ]
},
{
  "key": "adventure.wonders",
  "age": 8,
  "title": "Wonders of home",
  "goal": "find one of the giant buildings of the Overworld.",
  "howto": "the End is not for everyone. Pick a Foundry, Monastery, Coliseum, Mining Complex, Plague Asylum, Infested Temple, Illager Fort or Ceryneian Hind in the Structure Compass and fly there. The quest is done at the edge. Guards live inside: look and leave.",
  "points": 20,
  "icon": "minecraft:filled_map",
  "deps": ["adventure.structure_compass"],
  "tasks": [
    {"type": "structure", "structure": "#shared_ages:wonders", "title": "See a giant building", "icon": "minecraft:filled_map"}
  ]
},
{
  "key": "adventure.great_builders",
  "age": 10,
  "title": "The great builders",
  "goal": "find one of the rarest buildings.",
  "howto": "use the Structure Compass. The Labyrinth and the Great Pyramid are in deserts, the Tinkers Citadel and the Pillager Fortress stand in the open, the Nexus lies underground. Touch the outer wall, take a screenshot and leave.",
  "points": 20,
  "icon": "minecraft:chiseled_sandstone",
  "deps": ["adventure.structure_compass"],
  "tasks": [
    {"type": "structure", "structure": "#shared_ages:idas_great", "title": "Find a rare building", "icon": "minecraft:chiseled_sandstone"}
  ]
}
]
```

### Optional side quests

```json
[
{
  "key": "adventure.sea_miles",
  "age": 4,
  "title": "Sea miles",
  "goal": "travel 3000 blocks by boat.",
  "howto": "all boat trips of one player count together. Follow a coast, keep land in sight and note wrecks on your map. Bring a bed and food.",
  "points": 10,
  "icon": "minecraft:oak_boat",
  "deps": [],
  "tasks": [
    {"type": "stat", "stat": "minecraft:boat_one_cm", "value": 300000, "title": "Sail 3000 blocks", "icon": "minecraft:oak_boat"}
  ],
  "optional": true
},
{
  "key": "adventure.gem_cutting",
  "age": 4,
  "title": "Cutting corners",
  "goal": "craft a Gem Cutting Table.",
  "howto": "you need 1 Gem Dust, Shears, 2 Smooth Stone and 4 planks. Two equal gems plus Gem Dust and salvaged materials make one better gem.",
  "points": 10,
  "icon": "apotheosis:gem_cutting_table",
  "deps": ["adventure.gem", "adventure.salvager"],
  "tasks": [
    {"type": "item", "item": "apotheosis:gem_cutting_table"}
  ],
  "optional": true
},
{
  "key": "adventure.sockets",
  "age": 5,
  "title": "Room for a gem",
  "goal": "craft 3 Sigils of Socketing.",
  "howto": "first make Gem Fused Slate from 8 Deepslate and 1 Gem Dust. Then add Gem Dust, Gunpowder and an Amethyst Shard. Use a sigil and gear in a Smithing Table to add a socket, then put a gem into it.",
  "points": 10,
  "icon": "apotheosis:sigil_of_socketing",
  "deps": ["adventure.gem"],
  "tasks": [
    {"type": "item", "item": "apotheosis:sigil_of_socketing", "count": 3}
  ],
  "optional": true
},
{
  "key": "adventure.move_spawner",
  "age": 5,
  "title": "Moving house: the spawner",
  "goal": "carry a spawner home.",
  "howto": "enchant a pickaxe with Silk Touch. Light the dungeon until nothing spawns, then mine the spawner. It costs 100 durability, so use a fresh diamond pickaxe. The monster farm at home saves many night walks.",
  "points": 20,
  "icon": "minecraft:spawner",
  "deps": ["adventure.yung_dungeon"],
  "tasks": [
    {"type": "item", "item": "minecraft:spawner"}
  ],
  "optional": true
},
{
  "key": "adventure.nether_builds",
  "age": 6,
  "title": "Strange builders of the Nether",
  "goal": "find a machine castle in the Nether.",
  "howto": "search with the Structure Compass for Dark Castle, Create Bastion, Obsidian Temple, Dead Lords House or Necromancers Spire. Bring fire resistance and touch the wall only: spawners run inside.",
  "points": 20,
  "icon": "create:fluid_tank",
  "deps": ["adventure.structure_compass"],
  "tasks": [
    {"type": "structure", "structure": "#shared_ages:nether_builds", "title": "Find a strange building", "icon": "create:fluid_tank"}
  ],
  "optional": true
},
{
  "key": "adventure.sky_view",
  "age": 7,
  "title": "Is it a plane?",
  "goal": "look at a ghast through a spyglass.",
  "howto": "craft a spyglass from 2 copper and an amethyst shard. Stand behind a wall in the Nether, zoom in on a ghast and step back.",
  "points": 10,
  "icon": "minecraft:spyglass",
  "deps": [],
  "tasks": [
    {"type": "advancement", "advancement": "minecraft:adventure/spyglass_at_ghast", "title": "Spy on a ghast", "icon": "minecraft:spyglass"}
  ],
  "optional": true
},
{
  "key": "adventure.end_ship",
  "age": 9,
  "title": "Ships in the void",
  "goal": "find a ship of the End fleet.",
  "howto": "these ships float over the outer islands. Use the Structure Compass and fly beside one. The quest is done at the hull. The vaults inside hold elytras for strong groups.",
  "points": 20,
  "icon": "minecraft:purpur_pillar",
  "deps": ["adventure.end_castle"],
  "tasks": [
    {"type": "structure", "structure": "nova_structures:end_ship", "title": "Find an End ship", "icon": "minecraft:purpur_pillar"}
  ],
  "optional": true
},
{
  "key": "adventure.summit_gate",
  "age": 9,
  "title": "Reach the summit",
  "goal": "complete a Summit Gateway.",
  "howto": "craft the Summit gate pearl: blaze powder, a ghast tear, arcane sands, an ender eye and gem dust. Waves of strong monsters come out. Make it an event for the whole group.",
  "points": 40,
  "icon": "gateways:gate_pearl",
  "deps": ["adventure.gateway"],
  "tasks": [
    {"type": "advancement", "advancement": "apotheosis:gateways/summit", "title": "Complete a Summit Gateway", "icon": "gateways:gate_pearl"}
  ],
  "optional": true
}
]
```

If you add all twelve, the adventure path offers 1980 instead of 1790 points before Age 10. If only a few side quests are wanted: `move_spawner`, `gem_cutting` and `end_ship`.

## 10. Open questions for the owner

1. Netherite blocks in the Obsidian Temple give 36 ingots from Age 2. Accept it, lock netherite gear until Age 6, or switch that structure off?
2. Lit Blaze Burners stand in two rare Overworld towers. Accept them as a lucky find in Age 1, or switch the two towers off?
3. Sky Archipelago: if the stronghold or buried treasure is missing in game, should the quests change, or should the server get a recipe for the Heart of the Sea and a fixed End portal?
4. Should the Apotheosis side quests be in this path, or in `magic` next to enchanting?
5. Do you want a relic item for a few big sites (the DH pattern), as optional trophies for the trophy wall?
