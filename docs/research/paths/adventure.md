# Adventure / Exploration path: tier ladder, quests, locks

Researched 2026-12-12 for the Shared Ages quest book ([../../shared-ages.md](../../shared-ages.md),
[../../building-ages.md](../../building-ages.md)). Nothing was launched.

**In one line:** the adventure path can carry a full 10-Age ladder (T0 to T9 below) without making
combat a requirement. Each tier has a "find it / loot it / collect it" route. Fights are optional
bonus quests. The main dangers are three flight and teleport leaks that the current `age_end` file
does not cover, Apotheosis world tiers that players can raise on their own, and History Stages
structure locks that also stop players from fighting back.

## 0. Sources and marks

| Key | What |
|---|---|
| `JAR:<mod>` | Mod jar in `build/test-server/mods`, opened read-only as a zip |
| `REG` | Registry dump in `docs/registry/` (items, entities, biomes, advancements, structures, dimensions) |
| `STR` | [docs/structures.md](../../structures.md) |
| `CFG` | Live config in `build/test-server/config/` |
| `ADV` | [docs/research/adventure-1211.md](../adventure-1211.md) (Dungeon Heroes) |
| `GATE` | [docs/research/gated-adventure-and-stages.md](../gated-adventure-and-stages.md) |
| `ATM` | [docs/research/atm10.md](../atm10.md) |
| `CP` | [docs/research/create-pack.md](../create-pack.md) (Endventure) |
| `FTB` | [docs/research/ftb.md](../ftb.md) |

- Every structure id below appears in `STR` and in `REG/structures.tsv`.
- Every item, entity, biome and advancement id was checked against `REG` with a script. The
  exceptions are marked.
- Loot table ids were read from the jars.
- **[unverified]** = not read directly in a file.
- **[inference]** = my judgement. Danger ratings are inference. They are based on spawner counts
  in the structure NBT files, loot tiers and size (section 1.2), not on play testing.

### Facts that shape the whole path

1. **Only three dimensions exist:** `minecraft:overworld`, `minecraft:the_nether` and
   `minecraft:the_end` (`REG/dimensions.txt`). Create Deep Seas contains an Abyss dimension
   (`create_abyss:abyss`), but it is switched off by the config condition `enableAbyssDimension`
   (`JAR:create_submarine data/create_abyss/dimension/abyss.json`). None of its items are
   registered. Diving is therefore an Overworld ocean activity.
2. **IDAS disables two kinds of structures** (`CFG/idas-neoforge-1_21.toml`):
   - `"Disable Vanilla Desert Pyramid" = true`. **Do not quest `minecraft:desert_pyramid`.** Use
     `idas:desert_pyramid`.
   - `"Disable Ice and Fire Structures" = true`. `idas:iceandfire/dread_citadel` and
     `idas:iceandfire/sirens_cove` are registered but should not generate. Do not quest them.
3. **WDA `mining_system` has an empty biome list** (`JAR:DungeonsArise dungeons_arise:has_structure/mining_system_biomes`),
   so it never generates. Do not quest it.
4. **Four advancements failed to load on the server** (`REG/README.md`). Two of them would have
   been natural quest tasks: `dungeons_arise:find_thornborn_towers` and
   `dungeons_arise:find_fishing_hut`. Use structure tasks for these two.
5. **Lootr is per player** (`CFG/lootr-common.toml`: `team_loot = false`), and
   `convert_elytras_to_item_frames = true`. Every player gets their own copy of each chest and of
   each End ship elytra. ADV §3 warns that one Lootr chest can serve many players. Count distinct
   structures, not item totals, wherever a relic or treasure counts as proof.
6. **Apotheosis injects affix gear and gems into every `chests/*` loot table**
   (`JAR:Apotheosis data/apotheosis/loot_modifiers/affix_loot_injection.json`: chance 0.30-0.35;
   `gem_loot_injection.json`: 0.20-0.25). Gems and affix gear therefore come from looting, not only
   from fighting. This is the core of the low-combat Apotheosis route.

## 1. Natural tier ladder

### 1.1 The ladder

The "Age" column is a suggestion for a 10-Age server. Our Age 2 already opens the Nether
(`config/historystages/global/age_2.json`), and `age_end` holds the End and flight.

| Tier | Name | Suggested Age | Gate (what players need) | Headline content | Apotheosis tier | Travel tech needed |
|---|---|---|---|---|---|---|
| T0 | Leave spawn | 1 | nothing | Villages, camps, wells, taverns, small IDAS houses, Create Structures Arise props, archaeology | Haven | walking |
| T1 | Ruins nearby | 1-2 | stone/iron gear | YUNG dungeons, D&T desert/jungle ruins and crypts, small WDA sites, outposts, shipwrecks, mineshafts | Haven | horse, boat |
| T2 | Far biomes, first dungeons | 2-3 | food, beds, maps | Biome sets (BOP, BWG, vanilla), calm IDAS landmarks, medium WDA dungeons, trial chambers | Haven -> Frontier | boats, first Create train line |
| T3 | Nether rim | 3 (Nether opens at 2 today) | fire protection, portal | Fortress, bastion edge, D&T skeleton towers and camps, Incendium biomes and calm Incendium sites, Create Structures Arise Nether props | Frontier | Nether portal, Nether tunnels |
| T4 | Seas and the deep | 4 | water breathing, diving gear | Ocean monument, Seven Seas ships, WDA ships, sunken ships, conduit ruins, buried treasure | Frontier | boat, Create diving gear, Deep Seas submarine |
| T5 | Overworld strongholds | 5 | enchanted gear, a group | Illager holds (D&T, IDAS, WDA), frozen forts, ancient city (stealth), mansion, labyrinth | Ascent | trains, first airship |
| T6 | Deep Nether | 6 | potions, netherite-adjacent gear | Incendium castle, sanctum, reactor, pipeline; D&T Piglin Donjon and Nether Keep; Wither (optional) | Ascent | Nether rail or airship |
| T7 | Sky and elite dungeons | 7 | strong gear, airship | Keep Kayra, Shiraz Palace, Kisegi Sanctuary, Heavenly sky ships at y=200, Mechanical Nest, combat shrines 4-5 | Summit | **airship** (sky ships), long trains |
| T8 | Stronghold and the End | 8 | eyes of ender, a group | Stronghold (D&T overhaul), dragon fight, outer End islands | Summit | End portal, End gateway |
| T9 | Beyond the dragon | 9-10 (`age_end`) | dragon dead | Enderscape biomes and vaults, End cities, D&T End castle, WDA Aviary, Enderite, elytra | Pinnacle | elytra, End ships |

Rules applied to the ladder:
- T0-T2 need no fighting skill.
- T3-T4 need care, not skill: fire resistance, water breathing, sneaking.
- T5 is the first tier where a structure's *treasure room* usually means a fight.
- T7 holds the "brutal" WDA set. Keep it optional: no Age should require clearing it.

### 1.2 Danger classification of the big structure mods

Spawner counts are occurrences of `SpawnData` in the structure NBT files of the jar. Mob names come
from the same files. Trial-spawner and vault structures (Kisegi, Infested Temple) show 0 classic
spawners but are still dangerous. Loot notes come from the jar loot tables. Spawners, loot and size
are read from the jars; the ratings themselves are **[inference]**.

**When Dungeons Arise and Seven Seas** (`JAR:DungeonsArise-1.21.1-2.1.68`, `JAR:DungeonsAriseSevenSeas-1.0.4`)

| Rating | Structures | Why |
|---|---|---|
| Safe / landmark | `wishing_well`, `lighthouse`, `fishing_hut`, `giant_mushroom`, `merchant_campsite` (iron golems), `greenwood_pub`, `ceryneian_hind`, `typhon`, `small_yacht` | 0-3 spawners, little loot |
| Easy | `jungle_tree_house` (relic tier 1 in ADV §3), `mushroom_house`, `mushroom_village`, `small_blimp` (y=20 offset, floating), `bathhouse`, `illager_campsite`, `abandoned_temple` (relic tier 1, ADV §3) | ≤3 spawners. Abandoned temple holds 17 illusioners in its NBT, so it is easy only for a careful group |
| Medium | `illager_windmill`, `mushroom_mines`, `bandit_village`, `scorched_mines`, `undead_pirate_ship`, `illager_galley`, `illager_corsair`, `coliseum`, `monastery`, `thornborn_towers` (y=130), `bandit_towers` (y=135, 10 spawners), `corsair_corvette`, `unicorn_galleon`, `pirate_junk` | 3-10 spawners |
| Hard | `illager_fort`, `infested_temple` (trial vaults), `plague_asylum`, `foundry` (wither skeletons, blazes), `mining_complex` (vexes), `victory_frigate` (11 spawners) | strong mob mix, netherite scrap in loot |
| **Brutal** | `keep_kayra`, `shiraz_palace` (15 spawners, 122 containers, netherite armour), `kisegi_sanctuary` (ominous vaults), `mechanical_nest` (y=190, 12 spawners), `heavenly_challenger`, `heavenly_conqueror`, `heavenly_rider` (y=200 sky ships, wither skeletons), `aviary` (**End only**: `minecraft:end_midlands`, `end_highlands`) | netherite gear, totems, enchanted golden apples |

- The Heavenly ships' biome tags also list `minecraft:end_midlands` and `minecraft:end_highlands`
  (`dungeons_arise:has_structure/heavenly_*_biomes`), so they also generate in the End.
- Bandit Towers, Thornborn Towers, Mechanical Nest and the Heavenly ships float high above the
  ground. This makes a natural tie-in with **Create Aeronautics**: reach them by airship
  (T5-T7 tech).

**Dungeons and Taverns** (`JAR:dungeons-and-taverns-v4.4.4`). ADV §3-4 already ordered these by
relic difficulty 1-5. The same table applies to us:

| Rating | Structures |
|---|---|
| Safe | `#nova_structures:taverns`, `#nova_structures:remnants`, `#nova_structures:firewatch_tower`, `well_*`, `wild_ruin`, `underground_house`, `deepslate_camp` |
| Easy (ADV level 1) | `desert_ruins`, `jungle_ruins`, `creeping_crypt`, `undead_crypt`, `illager_camp`, `ruin_town` [inference], `mangrove_witch_hut` |
| Medium (level 2) | `stray_fort`, `lone_citadel`, `toxic_lair`, `badlands_miner_outpost`, `illager_hideout`, `witch_villa`, `illager_manor` (Woodland Mansion style) |
| Hard (level 3) | `trident_trial_monument` (elder guardian boss), `nether_port`, `nether_keep` |
| Brutal (level 4-5) | `piglin_donjon`, `end_castle`, `#nova_structures:shrine` tiers 4-5 |
| Explicit combat ladder | `shrine_combat_tier_1` … `shrine_combat_tier_5` (tag `#nova_structures:shrine`). These are optional fight tiers that are already numbered |

**IDAS** (`JAR:idas-1.14.0`). Most IDAS sites are inhabited houses, shops and inns. ADV §7.4 proposed
the calm ones for non-fighters.
- **Calm:** wizard_tower, enchantingtower, collectors_museum, bazaar, tree_of_wisdom, botanist,
  beekeepers_house, bearclaw_inn, treetop_tavern, tudor_pub, farmhouse, fishermans_lodge,
  hunters_cabin, the_log, cottage, snifferhenge, dig_site, desert_market, `#idas:campsites`.
- **Medium:** castle, ruined_fort, haunted_manor, apothecary_abode, witches_treestump,
  necromancers_spire (Nether), archmages_tower, tinkers_workshop, ruins_of_the_deep, ancient_mines.
- **Hard:** pillager_fortress, labyrinth (`#idas:applies_mining_fatigue`), desert_pyramid (size 28;
  tomb loot has totems), tinkers_citadel, nexus.
- Danger levels of the "calm" set are **[unverified in game]**; ADV §7.4 says the same.

**Incendium** (`JAR:Incendium_1.21.x_v5.4.4`). Biomes: `incendium:ash_barrens`, `infernal_dunes`,
`inverted_forest`, `quartz_flats`, `toxic_heap`, `volcanic_deltas`, `weeping_valley`,
`withered_forest`.

| Rating | Structures |
|---|---|
| Medium | `incendium:piglin_village`, `incendium:quartz_kitchen` (Torte the skeleton chef), `incendium:abandoned_tower`, `incendium:ruined_lab` |
| Hard | `incendium:nether_reactor`, `incendium:pipeline` (sentry blazes), `incendium:sanctum` (mining fatigue until the guards are dead, `incendium:quartz_flats/sanctum/vault_hunter`) |
| Brutal | `incendium:forbidden_castle` (Ash Barrens), `incendium:infernal_altar` (summons the Hovering Inferno for a nether star: `incendium:infernal_dunes/inferno/summon`) |

**Others**
- **YUNG's Better Dungeons:** `small_dungeon`, `zombie_dungeon`, `skeleton_dungeon`,
  `spider_dungeon` = T1, `small_nether_dungeon` = T3. They are spawner rooms: easy for armed
  players, avoidable for others.
- **Create Structures Arise** (`JAR:Create-Structures-Arise`): mostly props (windmill, train station,
  fluid tank, crane, statues). Four of them are in the Nether: `create_bastion` (8 spawners),
  `darkcastle` (11), `deadlordshouse` and `obsidiantemple`. `towerofochrum` has 22 spawners.
  `pillagersteampunkairship` floats, and `pillager_boat` sits at sea (10 spawners).
- **Vanilla** (D&T overhauls the stronghold, ancient city, pillager outpost and swamp hut):
  - T1: `minecraft:shipwreck`, `minecraft:ocean_ruin_*`, `minecraft:buried_treasure`,
    `minecraft:mineshaft`.
  - T2: `minecraft:trail_ruins`, `minecraft:trial_chambers`.
  - T4: `minecraft:monument`.
  - T5: `minecraft:ancient_city` and `minecraft:mansion`.
  - T8: `minecraft:stronghold`.
  - T9: `minecraft:end_city`.
- **Enderscape:** `enderscape:mirestone_ruins`, `enderscape:end_city` (vaults opened with
  `enderscape:end_city_key`), and `enderscape:center_gateway` / `large_center_gateway`. Biomes:
  `celestial_grove`, `corrupt_barrens`, `magnia_crags`, `veiled_woodlands`, `void_depths`,
  `void_skies`, `void_sky_islands`.
- **Enderite:** the ore is added to every biome in `#minecraft:is_end`
  (`JAR:enderitemod neoforge/biome_modifier/end_biomes_enderite_ore_patch.json`). The vein size is
  3 and the vein count 3 (`CFG/enderitemod.json`). It is a T9 mining goal.

### 1.3 Apotheosis, Gateways, Fallen Gems

- **World tiers:** Haven, Frontier, Ascent, Summit, Pinnacle (ATM §4.3). The tier advancements
  read from `JAR:Apotheosis data/apotheosis/advancement/progression/` are:
  - Haven: hold any affixed item.
  - Frontier: wear Common+ gear in every slot.
  - Ascent: kill an invader and wear Uncommon+ gear.
  - Summit: kill the Wither and wear Rare+ gear.
  - Pinnacle: kill the Ender Dragon and wear Epic+ gear.
  
  Ascent and higher therefore require fights.
- **Invaders (bosses) never spawn in Haven** (ATM §4.3).
- **Manual tier changes are on** in our config (`CFG/apotheosis/apotheosis.cfg`:
  `"Enable Manual World Tier Changes"=true`), so each player raises their own tier as soon as they
  earn the advancement.
- **Gateways to Eternity:** Gateways ships 7 gate pearls, all craftable
  (`JAR:GatewaysToEternity data/gateways/recipe/`): `basic/blaze`, `basic/enderman`, `basic/slime`,
  `emerald_grove`, `hellish_fortress`, `overworldian_nights`, `endless/blaze`. Apotheosis adds the
  tiered gates `apotheosis:tiered/frontier|ascent|summit|pinnacle` (recipes under
  `data/apotheosis/recipe/gateways/tiered/`) and `apotheosis:endless_invader`.
  - The tiered gates drop the Apotheosis boss music discs `apotheosis:music_disc_shimmer`
    (frontier), `apotheosis:music_disc_flash` (ascent) and `apotheosis:music_disc_glimmer`
    (endless invader), and the item `apotheosis:sigil_of_supremacy`.
  - Every gate is a wave fight. All gate pearls are the single item `gateways:gate_pearl` with a
    data component, so an item lock catches all of them at once.
- **Fallen Gems** (`JAR:fallen_gems_affixes-1.0.0`): its 8 boss gems drop only from **Cataclysm**
  bosses (`loot_table_id: cataclysm:entities/...` in every `*_modifier.json`). We do not have
  Cataclysm, so in our pack Fallen Gems only adds affixes (armour, shield, sword, staff) and the
  random unique gem `fallen_gems_affixes:ragnarok`. There are no Fallen Gems quest targets.
- **Gems by dimension:** Apotheosis gem files are split into `gems/core` (13), `gems/overworld`
  (earth, royalty, verdant_ruin), `gems/the_nether` (blood_lord, inferno, molten_breach) and
  `gems/the_end` (endersurge, mageslayer). The twilight gems cannot drop: Twilight Forest is not
  installed.
- **Salvage materials by rarity** (`data/apotheosis/rarities/*.json`):
  - common: `apotheosis:mysterious_scrap_metal`
  - uncommon: `apotheosis:timeworn_fabric`
  - rare: `apotheosis:luminous_crystal_shard`
  - epic: `apotheosis:arcane_sands`
  - mythic: `apotheosis:godforged_pearl`

  Salvaging looted affix gear makes them, so they are good non-combat donation items.

## 2. Quest candidates per tier

Points follow the brief: 10 small, 20 normal, 40 big group goal. **L** = low combat, **C** = combat.

Task notation:
- `structure` = FTB structure task (id or `#tag`)
- `biome` = biome task (id or `#tag`; biome tags work in FTB tasks, ADV §1)
- `adv` = advancement task
- `item` = item task (not consumed)
- `dim` = dimension task
- `kill` = kill task

Kill tasks are kept rare and replaced by item or advancement proof where possible. ADV §3 and §8
explain why: FTB kill tasks have an open detection bug (FTB-Mods-Issues #1517).

Proposed `#shared_ages:*` tags are defined in section 4.

### T0 Leave spawn (Age 1)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Start here: Pack your bag | `item` `minecraft:map` + `item` `naturescompass:naturescompass` | 10 | Craft an empty map and a Nature's Compass; sneak-use to pick a biome | L |
| First village | `structure` `#shared_ages:villages` | 10 | Follow a road or river; villages are common | L |
| Someone left a camp | `structure` `#minecraft:abandoned_camp` | 10 | Abandoned camps (Vanilla Backport) sit in forests and taiga | L |
| A pint at the tavern | `structure` `#nova_structures:taverns` | 10 | D&T taverns hold a quest trader | L |
| The tavern's job | `adv` `nova_structures:adventure/tavern_quest` | 20 | Trade with the tavern quest trader | L |
| Little landmarks | `structure` `#shared_ages:landmarks_small` | 10 | Wells, firewatch towers, remnants, statues | L |
| Create relics | `structure` `#shared_ages:create_relics` | 20 | Look for old Create machinery: windmills, cranes, train stations | L |
| Open some loot | `adv` `lootr:10loot` | 10 | Open 10 Lootr chests/barrels; each player gets their own loot | L |
| Brush the past | `adv` `minecraft:adventure/salvage_sherd` | 20 | Craft a brush; brush suspicious sand in IDAS dig sites or desert wells | L |
| Into the dark (shallow) | `adv` `minecraft:story/mine_diamond` [vanilla, ids in REG] | 10 | Find diamonds; Tectonic caves are large | L |
| A map of home | `item` `minecraft:filled_map` ×4 | 10 | Make four maps around spawn | L |

### T1 Ruins nearby (Age 1-2)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Pillager watch | `structure` `#minecraft:pillager_outpost` (also `#ctov:pillager_outpost`) | 10 | Spot it from afar; reaching the edge is enough | L (approach) |
| YUNG's dungeon | `adv` `betterdungeons:small_dungeon` or `structure` `#betterdungeons:better_dungeons` | 20 | Listen for spawners underground; light the room | C (light) |
| Desert ruins | `structure` `nova_structures:desert_ruins` | 20 | Desert biome; the main temple has a relic table (ADV §3) | L |
| Jungle ruins | `structure` `nova_structures:jungle_ruins` | 20 | Jungle biome | L |
| Crypt crawler | `structure` `#shared_ages:crypts` | 20 | Graveyards in taiga/forests have crypts below | C (light) |
| Shipwrecked | `structure` `#minecraft:shipwreck` | 10 | Coasts and shallow sea | L |
| X marks the spot | `item` `minecraft:heart_of_the_sea` | 20 | Shipwreck map chest → buried treasure | L |
| Mines of old | `structure` `#minecraft:mineshaft` | 10 | Caves; bring torches | L |
| Small WDA sites | `structure` `#shared_ages:wda_small` | 20 | Lighthouse, fishing hut, wishing well, pub, giant mushroom | L |
| Calm IDAS houses | `structure` `#shared_ages:idas_calm` ×3 different (3 tasks) | 20 | Wizard tower, museum, inns, farmhouses | L |
| Trail ruins | `structure` `minecraft:trail_ruins` | 20 | Taiga/jungle; brush for sherds | L |
| Sherd collector | `item` tag `#minecraft:decorated_pot_sherds` ×4 [FTB tag filter syntax unverified] | 20 | Brush suspicious blocks in trail ruins, desert wells, D&T ruins | L |
| Ten tables of loot | `adv` `lootr:25loot` | 20 | Open 25 loot containers anywhere | L |

### T2 Far biomes, first dungeons (Age 2-3)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Biome tourist | `biome` `#c:is_desert`, `#c:is_jungle`, `#c:is_swamp`, `#c:is_snowy`, `#c:is_badlands`... (one task each) | 20 | Nature's Compass; boats on rivers | L |
| Mushroom island | `biome` `#c:is_mushroom` | 20 | Far ocean; take a boat | L |
| Spooky and magical | `biome` `#c:is_spooky` + `#c:is_magical` | 20 | Dark forests, BOP mystic grove, BWG enchanted tangle | L |
| Pale garden | `biome` `minecraft:pale_garden` (Vanilla Backport) or `adv` `biomeswevegone:biomeswevegone/adventure/pale_in_comparison` (pale bog) | 10 | Avoid the Creaking at night | L |
| Dappled forest | `biome` `minecraft:dappled_forest` (Vanilla Backport "Wilderness Bound") | 10 | New forest type | L |
| Oh the biomes (group) | `adv` `biomeswevegone:biomeswevegone/adventure/oh_the_biomes_weve_gone` (all 55 BWG biomes) | 40 | Long-term group map project | L |
| True traveler | `adv` `biomeswevegone:biomeswevegone/adventure/true_traveler` (5 BWG villages) | 20 | BWG villages: salem, skyris, red rock, pumpkin patch, forgotten | L |
| Landmarks of IDAS | `structure` `#shared_ages:idas_landmarks` | 20 | Collector's Museum, Bazaar, Tree of Wisdom, Tinker's Workshop | L |
| Trial chambers | `adv` `minecraft:adventure/minecraft_trials_edition` | 20 | Enter a trial chamber (deep underground) | L (entry) |
| Trial key | `adv` `minecraft:adventure/under_lock_and_key` | 20 | Open a vault with a trial key | C |
| First real dungeon | `structure` `#shared_ages:dungeon_easy` | 20 | Pick one from the list in the book | C (light) |
| Apotheosis: affixed find | `adv` `apotheosis:progression/haven` | 10 | Loot any chest; 30-35% contain affix gear | L |
| Gem in the rough | `item` `apotheosis:gem` | 20 | 20-25% of chests hold a gem; open many chests | L |
| Music lover I | `item` one of `minecraft:music_disc_relic` (D&T desert ruin), `minecraft:music_disc_strad` (Lone Citadel), `minecraft:music_disc_wait` (Witch Villa), `minecraft:music_disc_otherside` (IDAS chests) | 20 | Many IDAS/D&T chests carry discs (section 2.10) | L |
| Sniffing around | `adv` `minecraft:husbandry/obtain_sniffer_egg` | 20 | Brush warm ocean ruins; `idas:snifferhenge` too | L |

Note: `REG/biomes.txt` lists 216 biomes. Vanilla Backport registers its biomes in the `minecraft`
namespace (`minecraft:pale_garden`, `minecraft:dappled_forest`; switched on in
`CFG/vanillabackport-common.toml`).

### T3 Nether rim (Age 3; the Nether opens at Age 2 today)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Through the portal | `dim` `minecraft:the_nether` | 10 | Build or repair a portal; ruined portals help | L |
| Crying for help | `adv` `minecraft:nether/obtain_crying_obsidian` | 10 | Ruined portals and bastion chests; piglin bartering | L |
| Fortress spotted | `adv` `minecraft:nether/find_fortress` | 20 | Follow the Nether brick bridges | L (approach) |
| Skeleton towers | `structure` `#nova_structures:nether_skeleton_towers` | 20 | One per Nether biome type | L (approach) |
| Strange biomes | `adv` `incendium:misc/root` (any Incendium biome) | 10 | Explore away from the portal | L |
| Soul searcher (group) | `adv` `incendium:misc/soul_searcher` (all Incendium biomes) | 40 | Shared Nether map; Nether rail helps | L |
| Piglin village | `adv` `incendium:misc/loot_piglin_village` | 20 | Wear gold; loot quietly | L (gold) |
| Kitchen treasure | `adv` `incendium:quartz_flats/torte/kitchen_treasure` | 20 | Quartz Flats; the hidden treasure is findable without killing Torte [unverified] | C/L |
| Ride a strider | `adv` `minecraft:nether/ride_strider` | 10 | Saddle + warped fungus on a stick | L |
| Subspace bubble | `adv` `minecraft:nether/fast_travel` | 20 | Travel 7 km in the Overworld using the Nether | L |
| Rose quartz | `item` `biomesoplenty:rose_quartz_chunk` ×8 | 10 | BOP crystalline chasm (Nether) | L |
| Bastion seen | `adv` `minecraft:nether/find_bastion` | 20 | From a safe distance | L (approach) |
| Create in the Nether | `structure` `#shared_ages:create_nether` | 20 | Create Structures Arise: bastion, dark castle, temple | C |

### T4 Seas and the deep (Age 4)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Suit up | `item` `create:copper_diving_helmet` + `create:copper_backtank` | 10 | Create diving gear; refill air at the backtank | L |
| Pressure test | `item` `create_submarine:pressure_goggles` or `create_submarine:diving_chestplate` | 20 | Create Deep Seas diving suit | L |
| Seaglide | `item` `create_high_seas:seaglide` | 10 | Fast swimming without flight | L |
| Sunken ships | `structure` `#shared_ages:sunken` | 20 | Deep ocean; IDAS sunken ships, conduit ruins | L |
| Pirates ahoy | `structure` `#shared_ages:pirate_ships` | 20 | Seven Seas ships, WDA galley/corsair, Supplementaries galleon | L (deck) / C (hold) |
| The Typhon | `structure` `dungeons_arise:typhon` | 20 | WDA ocean structure, few mobs | L |
| Ocean monument | `structure` `minecraft:monument` | 20 | Approach with water breathing | L (approach) |
| Elder guardian | `kill` `minecraft:elder_guardian` | 40 | Optional boss | C |
| Trident trial | `structure` `nova_structures:trident_trial_monument` | 20 | Near monuments | C |
| Conduit power | `item` `minecraft:conduit` | 20 | Nautilus shells + heart of the sea | L |
| Deep music | `item` `create_high_seas:music_disc_hidden_between_fluent_waters` | 20 | Old chests (loot modifier) or crafted from prismarine (tooltip text) | L |
| Axolotl friend | `adv` `minecraft:husbandry/axolotl_in_a_bucket` | 10 | Lush caves | L |

### T5 Overworld strongholds (Age 5)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Illager holds (group) | `adv` `nova_structures:adventure/find_all_illager_structures` | 40 | Witch villa, hideout, camp, manor... | L (finding) |
| Hideout heart | `adv` `nova_structures:adventure/loot_illager_hideout` | 20 | Reach the heart chest | C |
| Frozen fortress | `structure` `#shared_ages:frozen_forts` | 20 | Snowy biomes: Lone Citadel, Stray Fort, frozen crypt | C |
| Woodland mansion | `structure` `minecraft:mansion` | 20 | Woodland explorer map from a cartographer | L (approach) |
| Ancient city | `structure` `minecraft:ancient_city` | 20 | Deep dark; sneak; never wake the Warden | L (stealth) |
| Quiet steps | `adv` `minecraft:adventure/avoid_vibration` | 10 | Sneak past a sculk sensor | L |
| Echoes | `item` `minecraft:echo_shard` ×4 | 20 | Ancient city chests (D&T overhaul) | L (stealth) |
| Labyrinth of the Serpent | `adv` `idas:labyrinth` | 20 | Desert; mining fatigue inside | C |
| Archmage's tower | `adv` `idas:archmages_tower` | 20 | Forests; library holds Ars rituals | L |
| Medium dungeon | `structure` `#shared_ages:dungeon_medium` | 20 | One from the list in the book | C |
| Frontier gear | `adv` `apotheosis:progression/frontier` | 20 | Wear Common+ affixed gear in every slot (from chests) | L |
| Salvager | `item` `apotheosis:timeworn_fabric` ×8 | 20 | Salvage uncommon affix gear at the Salvaging Table | L |
| Combat shrine I-III | `structure` `nova_structures:shrine_combat_tier_1` (…`_3`) | 20 each | Optional fighting arenas | C |
| Dungeon of the airship age | `structure` `create_structures_arise:pillagersteampunkairship` | 20 | Floating; reach it by airship | C |

### T6 Deep Nether (Age 6)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Piglin holdings | `adv` `nova_structures:nether/find_piglins` (hamlet, outstation, donjon) | 20 | Bastion biomes | L (finding) |
| Nether port and keep | `structure` `#shared_ages:nether_fortresses` | 20 | Fortress biomes | C |
| Ancient debris | `adv` `minecraft:nether/obtain_ancient_debris` | 20 | Strip-mine at y=15; Volcanic Deltas expose it (`incendium:volcanic_deltas/hidden_debris`) | L |
| Loot a bastion | `adv` `minecraft:nether/loot_bastion` | 20 | Go in with gold armour | C |
| Reactor | `adv` `incendium:toxic_heap/nuclear_fusion` | 20 | Toxic Heap; loot a Nether Reactor | C |
| Pipeline | `adv` `incendium:infernal_dunes/pipeline/pipeline_treasure` | 20 | Infernal Dunes; avoid the sentries | C |
| Sanctum vault | `adv` `incendium:quartz_flats/sanctum/vault_hunter` | 40 | Group fight | C |
| Forbidden castle | `adv` `incendium:ash_barrens/enter_castle` | 20 | Ash Barrens | C |
| Ascent | `adv` `apotheosis:progression/ascent` | 20 | Kill one invader + Uncommon+ gear | C |
| Wither (optional) | `adv` `minecraft:nether/summon_wither` | 40 | Group boss; prove by `item` `minecraft:nether_star` (ADV §3) | C |
| Ghast tears | `item` `minecraft:ghast_tear` ×4 | 10 | Bow, or Quartz Flats ghasts | C (light) |
| Nether gems | `item` `apotheosis:gem` from a Nether chest | 20 | Nether gem set drops only there | L |

### T7 Sky and elite dungeons (Age 7, optional heavy)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Sky pirates | `structure` `#shared_ages:sky_ships` | 40 | Fly an airship to y≈200; land on deck | L (reach) / C (clear) |
| Towers above the trees | `structure` `dungeons_arise:thornborn_towers` / `bandit_towers` | 20 | Airship or a long climb | C |
| Keep Kayra | `adv` `dungeons_arise:find_keep_kayra` | 20 | Swamps; "visual" level 5 in Dungeon Heroes (ADV §4) | L (find) |
| Elite dungeon cleared | `structure` `#shared_ages:dungeon_elite` + `item` its treasure relic (section 7 idea) | 40 | Group goal | C |
| Kisegi Sanctuary | `structure` `dungeons_arise:kisegi_sanctuary` | 20 | Plains/cherry; ominous vaults | C |
| Shiraz Palace | `structure` `dungeons_arise:shiraz_palace` | 20 | Deserts | C |
| Mechanical Nest | `structure` `dungeons_arise:mechanical_nest` | 20 | Swamp/forest at y=190 | C |
| Shrines IV-V | `structure` `nova_structures:shrine_combat_tier_5` | 40 | Optional | C |
| Summit | `adv` `apotheosis:progression/summit` | 40 | Wither + Rare+ gear | C |
| Mini-boss hunter | `adv` `nova_structures:adventure/kill_all_minibosses` | 40 | D&T bosses | C |
| Gateway: Frontier | `adv` `apotheosis:gateways/frontier` | 20 | Craft the tiered gate pearl | C |
| Inferno survivor | `adv` `incendium:infernal_dunes/inferno/kill` | 40 | Needs a nether star; "you can't kill the Inferno, just survive" | C |

### T8 Stronghold and the End (Age 8)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| Follow the eye | `adv` `minecraft:story/follow_ender_eye` | 20 | Eyes of ender; D&T stronghold overhaul | L |
| Stronghold | `structure` `minecraft:stronghold` | 20 | Group expedition | C (light) |
| The End | `dim` `minecraft:the_end` | 20 | Opens only with the Age | L |
| Dragon slain (group) | `adv` `minecraft:end/kill_dragon` (prove with `item` `minecraft:dragon_breath` as alternative) | 40 | Whole server event | C |
| Gateway hop | `adv` `minecraft:end/enter_end_gateway` | 20 | Ender pearl into the gateway | L |
| Outer islands | `adv` `enderscape:explore_end` (all End biomes) | 40 | Group map | L |
| Drifter jelly | `adv` `enderscape:bottle_drift_jelly` | 10 | Glass bottle on a Drifter | L |
| Rustle in a bucket | `adv` `enderscape:rustle_bucket` | 10 | Bucket a Rustle | L |
| Nebulite | `adv` `enderscape:craft_nebulite` | 20 | Mine nebulite ore | L |
| End music | `item` `enderscape:music_disc_decay` | 20 | Mirestone ruins chest | L |
| End gems | `item` `apotheosis:gem` from an End chest | 20 | End gem set | L |

### T9 Beyond the dragon (Age 9-10, `age_end`)

| Title | Task | Pts | How-to | L/C |
|---|---|---|---|---|
| End city | `adv` `minecraft:end/find_end_city` | 20 | Outer islands | L |
| Wings | `adv` `minecraft:end/elytra` | 40 | End ship (Lootr gives one per player) | C (shulkers) |
| End vault | `adv` `enderscape:unlock_end_vault` | 20 | Key from End city spawner loot | C |
| Mirror | `item` `enderscape:mirror` | 20 | End vault loot; teleports to a lodestone | L |
| Hidden in the void | `adv` `enderitemod:enderite_scrap` | 20 | Mine Enderite ore deep in End islands | L |
| Exotic matter | `adv` `enderitemod:obtain_enderite_ingot` | 40 | Smelt scrap and combine | L |
| Barren tourist | `adv` `enderitemod:explore_all_end_biomes` | 20 | Vanilla End biomes | L |
| D&T End castle | `adv` `nova_structures:end/find_end_castle` | 20 | Outer End | L (find) |
| End lighthouse and ship | `adv` `nova_structures:end/find_end_lighthouse`, `nova_structures:end/find_end_ship` | 10 each | Near End cities | L |
| Aviary | `structure` `dungeons_arise:aviary` | 20 | End midlands/highlands | C |
| Pinnacle | `adv` `apotheosis:progression/pinnacle` | 40 | Dragon + Epic gear | C |
| Wanderer (group) | `adv` `biomesoplenty:biomesoplenty/all_biomes` (69 BOP biomes; rewards `biomesoplenty:music_disc_wanderer`) | 40 | Includes BOP Nether and End biomes | L |

### 2.10 Collection goals (spread across tiers)

- **Music discs** (all ids in `REG`). Low combat, and they travel across many structures:

  | Disc | Source (jar loot table) | Tier |
  |---|---|---|
  | `minecraft:music_disc_otherside` | many IDAS chests (abandonedhouse, castle, museum, wizardtower...) | T1 |
  | `minecraft:music_disc_relic` | `nova_structures:chests/desert_ruins/desert_ruin_main_temple`, archaeology | T1 |
  | `quark:music_disc_clock` | IDAS `tinkers_workshop`, `ruins_of_the_deep/ruins_create` | T2 |
  | `idas:music_disc_calidum` | IDAS `bazaar`, `labyrinth`, `treetop_tavern` | T2 |
  | `biomeswevegone:music_disc_pixie_club` | BWG Forgotten village chests | T2 |
  | `minecraft:music_disc_wait` | every `nova_structures:chests/witch_villa/*` | T5 |
  | `minecraft:music_disc_strad` | Lone Citadel, Stray Fort | T5 |
  | `minecraft:music_disc_pigstep` | D&T hamlet, piglin outstation | T6 |
  | `minecraft:music_disc_tears` | ghast drop (Vanilla Backport, `tears_music_disc = true`) | T6 |
  | `apotheosis:music_disc_shimmer` | Frontier gateway | T7 (optional) |
  | `enderscape:music_disc_decay` / `glare` | mirestone ruins / End city vault | T8-T9 |
  | `biomesoplenty:music_disc_wanderer` | all-biomes advancement reward | T9 |

  Suggested quest chain: 3 discs (20), 6 discs (40, group).
- **Apotheosis gems:** item `apotheosis:gem`, 1 → 5 → 10. The task cannot easily tell gem types
  apart without component matching **[unverified FTB support]**.
- **Pottery sherds and armour trims** (`#minecraft:decorated_pot_sherds`, `#minecraft:trim_templates`
  exist in `REG/item_tags.tsv`). Use `adv` `minecraft:adventure/craft_decorated_pot_using_only_sherds`
  and `minecraft:adventure/trim_with_any_armor_pattern`.
- **Biome sets:** Incendium (`incendium:misc/soul_searcher`), BWG (55), BOP (69), Enderscape
  (`enderscape:explore_end`), vanilla `minecraft:adventure/adventuring_time`. Warning: BOP and BWG
  replace many vanilla biomes, so Adventuring Time may be very rare **[inference]**. Do not
  require it.
- **Loot counters (Lootr):** `lootr:1chest`, `lootr:10loot`, `lootr:25loot`, `lootr:50loot`,
  `lootr:100loot`, `lootr:archaeologist`, `lootr:pot_opened`, `lootr:social`. These are ideal
  non-combat progress.
- **Mapping:** `item` `minecraft:filled_map`, or Xaero waypoints (not checkable). FTB §A6.5
  proposes distance flown by airship, which belongs here or in tech.

### 2.11 Useful advancement ids found (all present in `REG/advancements.tsv`)

| Mod | Ids |
|---|---|
| WDA | `dungeons_arise:find_<structure>` for 37 structures (e.g. `find_keep_kayra`, `find_shiraz_palace`, `find_illager_corsair_or_illager_galley`); **`find_thornborn_towers` and `find_fishing_hut` fail to load** |
| D&T | `nova_structures:adventure/{find_tavern, tavern_quest, find_shrine, find_lone_citadel, find_toxic_lair, find_witch_villa, find_illager_manor, find_illager_mansion, find_pillager_outpost, find_swamp_village, find_trident_trial_monument, find_all_illager_structures, loot_illager_hideout, conquer_miner_outpost, kill_breeze_boss, kill_cave_spider_boss, kill_guardian_boss, kill_all_minibosses}`, `nova_structures:nether/{find_hamlet, find_keep, find_port, find_donjon, find_piglin_outpost, find_piglins, find_skeleton_tower, find_nether_skeleton, powder_snow_keep}`, `nova_structures:end/{find_end_castle, find_end_lighthouse, find_end_ship, kill_phantom_boss}` |
| IDAS | `idas:{ancient_mines, apothecary_abode, archmages_tower, bearclaw_inn, castle, desert_pyramid, enchantingtower, fishermans_lodge, hunters_cabin, labyrinth, necromancers_spire, nexus, pillager_fortress, pumpkin_cafe, redhorn_guild, ruins_of_the_deep, sunken_ship, tinkers_citadel, tinkers_workshop, winter_wagon, witches_treestump, wizardtower}` (`dread_citadel` exists, but the structure is disabled) |
| Incendium | `incendium:misc/{root, soul_searcher, loot_piglin_village, ruined_lab}`, `incendium:ash_barrens/{root, enter_castle, conquer_castle}`, `incendium:quartz_flats/{root, floor_is_tears, rescue_mission, torte/kitchen_treasure, sanctum/vault_hunter}`, `incendium:toxic_heap/{root, nuclear_fusion, mystic_wisdom}`, `incendium:infernal_dunes/{root, pipeline/pipeline_treasure, inferno/summon, inferno/kill}`, `incendium:volcanic_deltas/{root, hidden_debris}`, `incendium:withered_forest/{root, kill_spirit}` |
| YUNG | `betterdungeons:{small_dungeon, zombie_dungeon, skeleton_dungeon, spider_dungeon, small_nether_dungeon, all_dungeons}` |
| Create Structures Arise | `create_structures_arise:structures/<structure>` for all 28 (e.g. `structures/windmill`, `structures/createlosttrainstation`) |
| Enderscape | `enderscape:{explore_end, bottle_drift_jelly, rustle_bucket, craft_nebulite, unlock_end_vault, mirror_teleport, long_distance, transdimensional, drift_leggings, glide_onto_drifter, pull_item_with_attractor}` |
| Enderite | `enderitemod:{enderite_scrap, obtain_enderite_ingot, explore_all_end_biomes, enderite_tools, enderite_armor, chestplate_elytra}` |
| Apotheosis | `apotheosis:progression/{haven, frontier, ascent, summit, pinnacle}`, `apotheosis:gateways/{frontier, ascent, summit, pinnacle, sigil_of_supremacy}` |
| BOP / BWG | `biomesoplenty:biomesoplenty/all_biomes`; `biomeswevegone:biomeswevegone/adventure/{oh_the_biomes_weve_gone, true_traveler, forgotten_fae, little_house_on_the_prairie, witches_road, pale_in_comparison, inside_quicksand}` |
| Lootr | `lootr:{1chest, 1barrel, 1cart, 1shulker, 1frame, 10loot, 25loot, 50loot, 100loot, archaeologist, all_gravel, pot_opened, social, trapped_chest}` |
| Nature's Compass | `naturescompass:natures_compass` |
| Vanilla (1.21.1 jar + Vanilla Backport) | `minecraft:adventure/{minecraft_trials_edition, under_lock_and_key, revaulting, salvage_sherd, craft_decorated_pot_using_only_sherds, avoid_vibration, trim_with_any_armor_pattern, adventuring_time, fall_from_world_height, spyglass_at_ghast, spyglass_at_dragon}`, `minecraft:nether/{explore_nether, find_fortress, find_bastion, loot_bastion, obtain_ancient_debris, obtain_crying_obsidian, ride_strider, fast_travel, summon_wither}`, `minecraft:end/{root, kill_dragon, enter_end_gateway, find_end_city, elytra, levitate, dragon_egg}`, `minecraft:story/{follow_ender_eye, enter_the_nether, enter_the_end}`, `minecraft:husbandry/{axolotl_in_a_bucket, obtain_sniffer_egg, place_dried_ghast_in_water}` |

## 3. Lock candidates

### 3.1 What a History Stages lock actually does (read from `JAR:historystages-6.2.0` and `CFG/historystages/settings/gameplay.toml`)

| Lock | Effect |
|---|---|
| `dimensions` | Cancels travel for real players: "You haven't reached the required era to enter this dimension!" Items and mobs still pass (GATE, Nether and End) |
| `structures` (ids or `#tags`) | Builds a **lock zone** around each structure piece (padding plus a fixed 2 blocks). Inside it, every right click is cancelled by default (blocks, items, entities). So are left clicks: **attacking mobs** and breaking blocks. Projectiles (including ender pearls) are stopped and explosions do no block damage. The player sees "You cannot enter {structure} yet!", a red overlay and a force-field border. **Walking in is not prevented.** Optional damage is off by default (`damageAmount = 1.0`, but damage is disabled) |
| Structure generation rule (keys `generation` / `block_generation`, phases `while_locked` / `after_unlock`) | Editor texts: "Does not generate at all while the stage is locked", "Never generates again", or "Counts from now on; already generated chunks stay as they are". A mixin also hooks `findNearestMapStructure`, so locate and explorer maps may skip it [behaviour of the mixin unverified]. **This is a separate, optional rule.** A plain structure entry does not stop generation. The exact JSON shape was not read; use the in-game editor |
| `items` with `unlock_actions` | `["pickup","loot"]` keeps finds; everything else is blocked. `lockLoot = true` also checks Lootr rolls and mob drops |
| `entities` | `attacklock`, `interactionlock`, `spawnlock` (`_exampleStage.json`). The spawn lock covers natural, spawner and structure sources, with toggles |

**Hazard:** because a locked structure zone cancels left clicks, a player who walks into one cannot
fight back against its mobs. The mobs can still attack. Use structure locks only where mobs are
rare, or pair them with an `entities.spawnlock` for that structure's special mobs. Prefer **loot
locks** (lock the treasure items) or **generation rules** for dangerous dungeons. **[inference
from the config texts; test in game]**

### 3.2 Dimensions

- **The Nether opens at Age 2 today** (`age_2.json`). The tech path probably needs it early: brass
  needs heated mixing, which needs a blaze burner filled with a blaze [Create recipe facts,
  unverified here].
- So **keep the Nether early (Age 2-3)** and lock its dangerous **content** until T6 instead:
  - **Structure locks** (calm ones only, see the hazard above): none recommended.
  - **Generation rule `while_locked`, or a loot lock** for `incendium:forbidden_castle`,
    `incendium:sanctum`, `incendium:infernal_altar`, `nova_structures:piglin_donjon`,
    `create_structures_arise:darkcastle`. A generation rule leaves holes in chunks already
    explored. A loot lock is simpler.
  - **Entity spawn lock** is not needed. Incendium's special mobs are vanilla types with tags
    (its advancements use tag predicates), so they cannot be locked by id.
- **The End:** keep it in `age_end` or move it to the Age for T8. Use the Endventure-style
  hand-in only as a donation, not as a recipe gate (CP §1 Endventure, §2 D).
  - Ender eyes leak early from WDA Overworld chests: `jungle_tree_house_treasure`,
    `mushroom_house_treasure`, `thornborn_towers_barrels`, `plague_asylum_cells`,
    `undead_pirate_ship_enchants`, and Kisegi archaeology.
  - These eyes let players find the stronghold early. The dimension lock still holds, so this is
    fine.
- **Abyss:** off. Nothing to lock.
- **Safety net:** FTB's Continuum scans players every 20 ticks in addition to cancelling the event
  (FTB §A6.6). History Stages cancels the event. A KubeJS scan as a backup is cheap.

### 3.3 Flight, teleport and late-tier leaks (building on ADV §5)

| Leak | Source (verified) | Covered by `age_end` today? | Recommendation |
|---|---|---|---|
| **Happy Ghast flight** | Vanilla Backport "Chase the Skies" is on (`dried_ghasts = true`). `minecraft:dried_ghast` comes from Nether fossils, piglin bartering and a recipe (8 `minecraft:ghast_tear` + `minecraft:soul_sand`, `JAR:VanillaBackport data/minecraft/recipe/dried_ghast.json`). Riding needs a harness: 16 items `minecraft:<colour>_harness`, craftable from leather, glass and wool | **No** | Add `minecraft:dried_ghast` and all 16 harnesses to `age_end` with `["pickup","loot"]`, **and** `entities.interactionlock: ["minecraft:happy_ghast"]`. This is the biggest hole: it opens personal flight at Age 2 |
| IDAS Archmage's Tower `ars_nouveau:ritual_flight` | `idas:chests/archmages_tower/archmages_tower_library` and `..._treasure` (ADV §5) | Yes (item lock) | Keep |
| Vanilla elytra | `nova_structures:chests/end_castle/vault_brigattine`, `vault_galleon`, `vault_slope`; `enderscape:end_city/elytra_vault`; End ships via Lootr item frames | Yes | Keep. All sources are in the End |
| Incendium infernal wings | `minecraft:elytra` with custom data, upgraded with the Infernal Feather dropped by the Hovering Inferno (`incendium:infernal_dunes/inferno/armored_wings`) | Yes (it is an elytra) | Keep |
| Incendium scroll of returning | `minecraft:map` with custom data, dropped by the Sanctum illusionist (`function/entity/misc_init/illusionist.mcfunction` → `artifact/scroll_drop`). Teleports to the Overworld | No, and it cannot be locked by id | Low risk (Nether → Overworld only). Accept, or strip it from loot with LootJS by checking the custom data [unverified] |
| Enderscape mirror | `enderscape:mirror`: lodestone teleport fuelled by nebulite; enchanted it crosses dimensions (`enderscape:transdimensional`). Loot only (`end_city/vault`, `elytra_vault`), no recipe | No | Add to `age_end` (`pickup`, `loot`), or accept it as a T9 reward. It is End-only anyway |
| Enderite sword and shield teleport | Sneak + right click, charged with ender pearls (lang `enderite_sword.tooltip3`; `maxTeleportCharge = 64` in `CFG/enderitemod.json`) | No | End-tier; accept, or set `maxTeleportCharge` to 0 |
| `minecraft:heavy_core` (mace) | `idas:chests/pumpkin_cafe/pumpkin_cafe_treasure` | No | A strong weapon at T1-T2. Lock to T5 or accept |
| Netherite gear early | WDA Overworld: `shiraz_palace_*`, `keep_kayra_*`, `kisegi_sanctuary_*`, `heavenly_*`; D&T Nether: `piglin_donjon`, `nether_keep`, `nether_port`, `hamlet`; `idas:chests/labyrinth/labyrinth_tomb`; Create Structures Arise netherite pieces placed in NBT (not loot tables, so LootJS cannot touch them) | n/a | Mostly in brutal dungeons. Acceptable as the reward for doing them |
| Totems and enchanted golden apples | Common in WDA, D&T, IDAS, YUNG chests | n/a | Fine. They soften the fights for players who dislike combat |
| `ars_nouveau` other rituals in loot | 22 rituals in the Archmage's Tower (no warping ritual) | n/a | Check each against the magic path's locks |
| Nature's Compass teleport | `CFG/naturescompass-common.toml`: `allowTeleport = true` (teleport for creative/op players [unverified]) | n/a | Set to `false` to be safe |
| Create blaze burners in structures | Create Structures Arise NBT holds 72 `create:blaze_burner` references | n/a | Tech-path leak, not flight. Tell the tech designer |

### 3.4 Apotheosis power

Combine ATM §4.3, CP §2 E and GATE Part B "Apotheosis world tiers":

1. **Tie world tiers to Ages.** Override `data/apotheosis/advancement/progression/{frontier,ascent,summit,pinnacle}.json`
   with `minecraft:impossible` (Endventure did this, CP §2 E). On Age-up and at login, grant
   `advancement grant <player> only apotheosis:progression/<tier>` to every player.
2. **Keep manual tier changes on.** Each player then chooses any tier up to the server maximum.
   Combat-averse players stay in **Haven**: no invaders, gentler loot.
   - The alternative is `Enable Manual World Tier Changes=false` with
     `/apoth set_world_tier <player> <tier>` (ATM §4.3). That forces harder mobs on everyone, which
     is wrong for this owner.
3. **Tier map:** Haven T0-T2, Frontier T3-T4, Ascent T5-T6, Summit T7-T8, Pinnacle T9.
   - Haven caps enchanting at 30 eterna (ATM §4.3), so raising the tier also unlocks enchanting
     power. The tech and magic designers should know this.
4. **Quests use the tier advancements only as optional bonuses** above Frontier. Frontier can be
   earned without fighting (wear looted Common+ gear).
5. **Gateways:** lock by recipe id in the Age that matches their danger. All pearls are one item,
   so prefer `recipes` over `items`:
   - basic gates (`gateways:basic/blaze`, `basic/enderman`, `basic/slime`) and
     `gateways:emerald_grove`, `gateways:overworldian_nights`: T5
   - `gateways:hellish_fortress`, `gateways:endless/blaze`: T6
   - `apotheosis:gateways/tiered/<tier>`: the Age of that world tier

   Never make a gateway required.
6. **Boss summoner and spawners:** `apotheosis:boss_summoner` has no recipe in the jar (it only
   appears in an advancement icon). Apothic Spawners modifiers are tech/automation; leave them to
   the tech path.
7. **Gems** stay unlocked. They are exploration loot, and the gem types already follow the
   dimension (Overworld, Nether, End).

### 3.5 Suggested lock table (adventure items only)

| Stage | Lock |
|---|---|
| `age_2` (today) | `the_nether` dimension (keep) |
| Age for T5 | Gateway recipes `gateways:basic/*`, `gateways:emerald_grove`, `gateways:overworldian_nights`; `minecraft:heavy_core` (`pickup`, `loot`) |
| Age for T6 | Gateway recipes `gateways:hellish_fortress`, `gateways:endless/blaze`; loot lock or generation rule for Incendium castle/sanctum/altar and Piglin Donjon |
| Age for T8 | `minecraft:the_end` (move it here from `age_end` if the End opens before flight) |
| `age_end` (T9) | Add `minecraft:dried_ghast`, all 16 `minecraft:*_harness`, `entities.interactionlock: minecraft:happy_ghast`, `enderscape:mirror` |
| Per Age | Apotheosis tier advancement grant (script, not History Stages) |

## 4. Structure tags to create

Each tag is `kubejs/data/shared_ages/tags/worldgen/structure/<name>.json`, used as
`#shared_ages:<name>` (building-ages.md "Find a structure"). Tags may include other tags (`#...`).
All members are verified in `STR`.

| Tag | Members |
|---|---|
| `landmarks_small` | `#nova_structures:firewatch_tower`, `#nova_structures:remnants`, `nova_structures:well_birch`, `nova_structures:well_dark_oak`, `nova_structures:well_jungle`, `nova_structures:well_oak`, `nova_structures:well_savana`, `nova_structures:well_spruce`, `nova_structures:wild_ruin`, `idas:ancient_statue/ancient_statue_desert`, `idas:ancient_statue/ancient_statue_jungle`, `idas:ancient_statue/ancient_statue_plains`, `idas:ruined_well`, `dungeons_arise:wishing_well`, `biomeswevegone:dripstone_arch`, `biomeswevegone:lush_arch`, `biomeswevegone:red_rock_arch`, `biomeswevegone:rugged_fossil` |
| `create_relics` | `create_structures_arise:windmill`, `createlosttrainstation`, `createcushercrane`, `createfluidtank`, `createcontainer`, `createhouse`, `createlittleman`, `createpickaxestatue`, `create_copper_statue`, `createdesertwell`, `minetrain`, `createairdrop`, `createoldruine`, `idas:train_ruins` (all `create_structures_arise:` unless noted) |
| `create_nether` | `create_structures_arise:create_bastion`, `create_structures_arise:darkcastle`, `create_structures_arise:deadlordshouse`, `create_structures_arise:obsidiantemple` |
| `taverns` | `#nova_structures:taverns`, `idas:bearclaw_inn`, `idas:treetop_tavern`, `idas:tudor_pub`, `dungeons_arise:greenwood_pub` |
| `idas_calm` | `idas:wizard_tower`, `idas:enchantingtower`, `idas:botanist`, `idas:beekeepers_house`, `idas:farmhouse`, `idas:fishermans_lodge`, `idas:hunters_cabin`, `idas:the_log`, `idas:cottage`, `idas:mason_house`, `idas:brickhouse`, `idas:wacky_wares`, `idas:pumpkin_cafe`, `idas:redhorn_guild`, `idas:winter_wagon`, `idas:abandoned_vineyard`, `idas:abandoned_lighthouse` |
| `idas_landmarks` | `idas:collectors_museum`, `idas:bazaar`, `idas:tree_of_wisdom`, `idas:tinkers_workshop`, `idas:windswept_shrine`, `idas:snifferhenge`, `idas:desert_market/desert_market`, `idas:desert_market/desert_market_orange`, `idas:desert_market/desert_market_red` |
| `wda_small` | `dungeons_arise:lighthouse`, `fishing_hut`, `wishing_well`, `greenwood_pub`, `giant_mushroom`, `merchant_campsite`, `mushroom_house`, `mushroom_village`, `bathhouse`, `small_blimp` (all `dungeons_arise:`) |
| `crypts` | `nova_structures:creeping_crypt`, `nova_structures:undead_crypt`, `idas:frozen_crypt`, `create_structures_arise:createmonsterroom` |
| `dungeon_easy` | `nova_structures:desert_ruins`, `nova_structures:jungle_ruins`, `dungeons_arise:jungle_tree_house`, `dungeons_arise:abandoned_temple`, `dungeons_arise:illager_campsite`, `nova_structures:illager_camp`, `idas:castle`, `idas:ruined_fort`, `idas:haunted_manor`, `#betterdungeons:better_dungeons` |
| `dungeon_medium` | `nova_structures:stray_fort`, `nova_structures:lone_citadel`, `nova_structures:toxic_lair`, `nova_structures:badlands_miner_outpost`, `nova_structures:illager_hideout`, `nova_structures:witch_villa`, `dungeons_arise:illager_windmill`, `dungeons_arise:mushroom_mines`, `dungeons_arise:bandit_village`, `dungeons_arise:scorched_mines`, `dungeons_arise:coliseum`, `dungeons_arise:monastery`, `dungeons_arise:thornborn_towers`, `dungeons_arise:bandit_towers`, `idas:apothecary_abode`, `idas:ancient_mines`, `idas:ruins_of_the_deep`, `idas:ars_nouveau/archmages_tower` |
| `dungeon_hard` | `dungeons_arise:illager_fort`, `dungeons_arise:infested_temple`, `dungeons_arise:plague_asylum`, `dungeons_arise:foundry`, `dungeons_arise:mining_complex`, `nova_structures:illager_manor`, `minecraft:mansion`, `idas:pillager_fortress`, `idas:labyrinth`, `idas:desert_pyramid`, `idas:tinkers_citadel`, `idas:nexus`, `create_structures_arise:towerofochrum` |
| `dungeon_elite` | `dungeons_arise:keep_kayra`, `dungeons_arise:shiraz_palace`, `dungeons_arise:kisegi_sanctuary`, `dungeons_arise:mechanical_nest`, `#shared_ages:sky_ships`, `nova_structures:shrine_combat_tier_4`, `nova_structures:shrine_combat_tier_5` |
| `sky_ships` | `dungeons_arise:heavenly_challenger`, `dungeons_arise:heavenly_conqueror`, `dungeons_arise:heavenly_rider`, `create_structures_arise:pillagersteampunkairship` |
| `pirate_ships` | `dungeons_arise_seven_seas:corsair_corvette`, `pirate_junk`, `small_yacht`, `unicorn_galleon`, `victory_frigate` (all `dungeons_arise_seven_seas:`), `dungeons_arise:undead_pirate_ship`, `dungeons_arise:illager_galley`, `dungeons_arise:illager_corsair`, `supplementaries:galleon`, `create_structures_arise:pillager_boat` |
| `sunken` | `#minecraft:shipwreck`, `#minecraft:ocean_ruin` (includes `nova_structures:conduit_ruin`), `idas:sunken_ship/sunken_ship`, `idas:sunken_ship/sunken_ship_coral`, `idas:sunken_ship/sunken_ship_ruins` |
| `frozen_forts` | `nova_structures:lone_citadel`, `nova_structures:stray_fort`, `idas:frozen_crypt`, `idas:winter_wagon`, `dungeons_arise:illager_fort` |
| `illager_holds` | `#nova_structures:illager_structures` (outposts, manor, hideout, camp, witch villa, toxic lair...), `dungeons_arise:illager_fort`, `dungeons_arise:illager_windmill`, `dungeons_arise:illager_campsite`, `idas:pillager_fortress`, `idas:pillager_camp` |
| `nether_fortresses` | `minecraft:fortress`, `nova_structures:nether_keep`, `nova_structures:nether_port` |
| `piglin_holds` | `#nova_structures:piglin_structures` (bastion, hamlet, camp, outstation, donjon), `incendium:piglin_village` |
| `incendium_dungeons` | `incendium:forbidden_castle`, `incendium:sanctum`, `incendium:nether_reactor`, `incendium:pipeline`, `incendium:ruined_lab`, `incendium:quartz_kitchen`, `incendium:abandoned_tower`, `incendium:infernal_altar` |
| `nether_small` | `#nova_structures:nether_skeleton_towers`, `#nova_structures:nether_skeleton_camps`, `idas:nether_pump_camp`, `idas:animal_den/foxhound_den`, `idas:ancient_portal/nether_ancient_portal`, `betterdungeons:small_nether_dungeon`, `minecraft:ruined_portal_nether` |
| `end_sites` | `minecraft:end_city`, `enderscape:end_city`, `enderscape:mirestone_ruins`, `nova_structures:end_castle`, `nova_structures:end_lighthouse`, `nova_structures:end_ship`, `dungeons_arise:aviary` |

Check `#nova_structures:illager_structures` before use. It also contains
`nova_structures:firewatch_tower_dark_oak`, `_swamp`, both taverns and wells, and
`minecraft:swamp_hut` (STR). It is fine for "find", too broad for "clear".

## 5. Donation candidates per tier (about 6 players)

None of these needs hard combat. Amounts assume the server-wide pool and the 0.5x-2x activity scaling
from shared-ages.md. All ids are in `REG/items.tsv`.

| Tier | Item | Amount | Where |
|---|---|---|---|
| T0 | `minecraft:leather` | 16 | cows, village chests |
| T0 | `minecraft:filled_map` | 4 | crafted while exploring |
| T1 | `minecraft:amethyst_shard` | 32 | geodes, no fighting |
| T1 | `minecraft:heart_of_the_sea` | 1 | buried treasure |
| T1 | any of `#minecraft:decorated_pot_sherds` | 4 | brushing [check that the hand-in accepts a tag; `AGES.donations` takes one item id] |
| T2 | `apotheosis:mysterious_scrap_metal` | 16 | salvage looted Common affix gear |
| T2 | `minecraft:cocoa_beans` | 32 | jungles |
| T2 | `minecraft:emerald` | 24 | trading with villagers met on the road |
| T3 | `minecraft:quartz` | 64 | Nether mining |
| T3 | `minecraft:crying_obsidian` | 16 | ruined portals, bartering |
| T3 | `biomesoplenty:rose_quartz_chunk` | 16 | BOP Nether biome |
| T4 | `minecraft:nautilus_shell` | 6 | fishing, drowned, chests |
| T4 | `minecraft:sponge` | 4 | monument rooms (sneak in with Create diving gear) |
| T4 | `minecraft:prismarine_crystals` | 32 | monument blocks, chests |
| T5 | `minecraft:echo_shard` | 8 | ancient city chests (stealth) |
| T5 | `apotheosis:timeworn_fabric` | 12 | salvage Uncommon gear |
| T5 | `minecraft:goat_horn` | 2 | goats ramming, pillager outposts |
| T6 | `minecraft:ghast_tear` | 6 | ghasts (bow from a safe spot); mild combat. Note: the tears also craft the flight-leak dried ghast (section 3.3) |
| T6 | `minecraft:ancient_debris` | 6 | mining |
| T6 | `apotheosis:luminous_crystal_shard` | 8 | salvage Rare gear |
| T7 | `minecraft:enchanted_golden_apple` | 2 | WDA/D&T/IDAS/YUNG chests (many tables, section 3.3) |
| T7 | `apotheosis:gem_dust` | 64 | crush unwanted gems |
| T7 | `minecraft:totem_of_undying` | 2 | WDA Heavenly ships, IDAS tombs, D&T evoker chest |
| T8 | `minecraft:chorus_fruit` | 64 | End islands |
| T8 | `minecraft:ender_pearl` | 32 | Endermen (light), trades |
| T8 | `enderscape:nebulite` | 8 | Enderscape ore |
| T9 | `enderitemod:enderite_scrap` | 4 | End mining |
| T9 | `minecraft:shulker_shell` | 8 | End city (C), or Endventure-like contracts instead |
| T9 | `enderscape:drift_jelly_bottle` | 8 | bottle a Drifter (peaceful) |
| T9 | `apotheosis:arcane_sands` | 4 | salvage Epic gear |

Relic idea (ADV §7.1): one KubeJS relic per dungeon, injected with LootJS into the treasure table
(ADV §3 lists the tables). Use relics for donations in T5-T7 only as **"any 3 of N"**. Lootr gives
every player their own relic, so count distinct dungeons, not item totals (ADV §3).

## 6. Risks and open questions

1. **Happy Ghast = flight from Age 2** (section 3.3). Fix it before launch.
2. **Structure lock zones disable fighting back** (section 3.1). Test whether a locked structure
   with spawners becomes a death trap. Prefer loot locks.
3. **Apotheosis tiers are per player and rise on their own** (`Enable Manual World Tier Changes=true`,
   vanilla unlock advancements). Without the datapack override, one fighter can reach Summit long
   before the server does. Tiers only affect that player and nearby mobs (ATM §4.3), but loot and
   enchanting caps follow them.
4. **Structure search lag:** `structurecompass-common.toml` has `locateAsync = false` and
   `compassRange = 10000`. ADV §8 reports that searches "used to freeze the server". Set
   `locateAsync = true` and pre-generate with Chunky (installed).
5. **Kill tasks are unreliable** (ADV §8, FTB-Mods-Issues #1517). Use advancement or item proof,
   and `progression_mode: "linear"`.
6. **Advancements that failed to load:** `dungeons_arise:find_thornborn_towers` and
   `find_fishing_hut` (REG README). The cause is unknown; check `logs/latest.log` before relying on
   other WDA advancements.
7. **Biome completion goals may be unreachable:** Adventuring Time, BOP all biomes (69, including
   Nether and End) and BWG (55). Some biomes are rare under Tectonic terrain
   (`CFG/tectonic.json`). Offer them only as optional 40-point group goals.
8. **IDAS "calm" structures are unverified in play.** ADV §7.4 says the same.
9. **FTB item tasks with tags or data components** (sherd tag, specific gems) need the FTB filter
   system. The syntax is unverified.
10. **Donation hand-in takes single item ids** (`AGES.donations.item` in `shared_ages.js`), so
    "any sherd" or "any gem type" cannot be a donation as is.
11. **Ender eyes in early WDA loot** let players locate a stronghold early. This is harmless while
    the End is dimension-locked, but quests should not assume eyes are scarce.
12. **Create Structures Arise places netherite gear, totems and blaze burners as NBT, not as loot
    tables.** LootJS cannot strip them. Only item locks can.
13. **Deep Seas Abyss** is a future option if `enableAbyssDimension` is turned on (dimension id
    `create_abyss:abyss`). I did not find how players enter it.
14. **Dungeon Difficulty** (ADV §4) is not in our pack. If it is added, set `per_player_difficulty`
    off (ADV §4 trap).
15. **Id notes:**
    - Gateway ids (`gateways:basic/blaze`...), gem ids (`fallen_gems_affixes:ragnarok`) and loot
      table ids are datapack ids read from the jars. They are not registry entries.
    - Biome tags `#c:is_*` come from `neoforge-21.1.268-universal.jar` (`data/c/tags/worldgen/biome/`).
    - `#minecraft:is_end` comes from the vanilla 1.21.1 jar.
    - The registry dump does not list tags of these kinds, so the check script could not confirm
      them there.

## 7. How many Ages this path can fill

- Ten tiers with 11-15 quests each give about 125 quests and roughly 2,700 adventure points:
  T0-T2 about 200 each, T3-T6 about 250 each, T7-T9 about 300 each.
- About 60% of them are low-combat.
- If each Age asks for 60-80% of the open quests (building-ages.md), the adventure path alone
  supplies the 20% minimum path share for all 10 Ages. On the low-combat quests alone it reaches
  the share up to about Age 8.
- Ages 9-10 lean on the End, where a few fights (dragon, End city) are hard to avoid. Make the
  dragon a server event with the whole group.
