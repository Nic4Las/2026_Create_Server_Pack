# Adventure pack on 1.21.1: Dungeon Heroes 2.7.5

Researched 2026-12-12 from the released pack files. Nothing was launched.

**In one line:** one FTB Quests chapter sends a party to 36 named dungeons/bosses. Each yields one
unique relic, three relics craft into an End eye, and 12 eyes open the End. No stage mod, no
KubeJS, no dimension locks.

## 0. Sources and path key

| Key | Real file |
|---|---|
| `DH/` | `overrides/` in [Dungeon Heroes-2.7.5.zip](https://mediafilez.forgecdn.net/files/9046/574/Dungeon%20Heroes-2.7.5.zip) |
| `DHQ/` | `DH/datapacks/DungeonHeroes_Quest.zip` → `data/` |
| `CH` | `DH/config/ftbquests/quests/chapters/getting_started.snbt` (titles: `../lang/en_us.snbt`) |
| `MMC5/` | `overrides/` in [Medieval MC NeoForge v18](https://cdn.modrinth.com/data/EdlfMbVD/versions/jzq4QdUg/Medieval%20MC%20%5BNEOFORGE%5D%20MMC5%20v18.mrpack) (Modrinth build, 2025-05; CurseForge may be newer) |
| `BMC5/` | `overrides/` in [Better MC BMC5 v54](https://mediafilez.forgecdn.net/files/9359/712/Better-MC-BMC5-v54.zip) |
| `OUR/` | Contents of our own jars, downloaded by the versions in `mods/*.pw.toml` |

Source code read: [Quest-Items](https://github.com/ZsoltMolnarrr/Quest-Items),
[DungeonDifficulty](https://github.com/ZsoltMolnarrr/DungeonDifficulty).

### Candidates and choice

Download counts are from the
[CurseForge listing, 1.21.1, Adventure and RPG](https://www.curseforge.com/minecraft/search?class=modpacks&version=1.21.1&gameVersionTypeId=6&sortBy=total+downloads&categories=adventure-and-rpg&pageSize=50)
and the project pages.

| Pack | Loader | Downloads | Verdict |
|---|---|---|---|
| **[Dungeon Heroes](https://www.curseforge.com/minecraft/modpacks/dungeon-heroes)** | **Fabric** | 2.0M | **Chosen.** 46 structure tasks and a strict dungeon order; WDA, Seven Seas, D&T and YUNG's are all used by quests |
| [Better MC BMC5](https://www.curseforge.com/minecraft/modpacks/better-mc-neoforge-bmc5) | NeoForge | 3.1M | Files read. Only 4 structure tasks; the quest book is a checklist. Used for comparison |
| Medieval MC MMC5 | NeoForge | 385K | Files read. 16 structure and 35 kill tasks, chapters not gated. Has Ars Nouveau and Apotheosis. Used for comparison |
| [Better Fantasy Overture](https://www.curseforge.com/minecraft/modpacks/better-fantasy-overture) | NeoForge | 219K | Story pack with Epic Fight content, so combat-heavy. Zip not obtained |
| [Mythcrafts](https://www.curseforge.com/minecraft/modpacks/mythcrafts) | NeoForge | 211K | Uses "Boundless: Quests", not FTB Quests; only a Modrinth dev build was checked |
| MineColonies: A Dimensional Adventure | NeoForge | 1.2M | Colony/tech mix, not dungeon-led. Zip not obtained |
| [Integrated MC](https://www.curseforge.com/minecraft/modpacks/integrated-minecraft), [MC Eternal 2](https://www.curseforge.com/minecraft/modpacks/mc-eternal-2) | Forge | 1.9M / 2.0M | 1.20.1, out of scope |
| [Wanderworks](https://www.curseforge.com/minecraft/modpacks/wanderworks) | NeoForge | 809 | Good theme, far too few downloads |

**The trade-off:** Dungeon Heroes is Fabric. It won because it is the only one of these with a real
dungeon progression. Nearly everything useful in it is datapack JSON, structure tags and FTB Quests
SNBT, which carry over. Its difficulty mod has a NeoForge 1.21.1 build; its quest-item mod has none
published (section 6).

**No overlap with** Apotheosis, IDAS, Incendium, Create, MineColonies or Ars Nouveau: none are in
Dungeon Heroes (`modlist.html`). MMC5 covers Apotheosis and Ars below. No pack read here quests IDAS
or Incendium structures.

## 1. Structure and pacing

One chapter, 201 quests, 15 of them marked optional (`CH`).

```
Welcome → choose 1 of 8 classes → gear → Pillager Outpost (loot map given) → glider → free compass
Stage 1  Desert(3) + Jungle(3) + Forest(3)             → 3 eyes → "Stage 1 Complete"  difficulty 1
Stage 2  Illagers(3) + Swamp(3) + Cold(3)              → 3 eyes → "Stage 2 Complete"  difficulty 2
Stage 3  Nether A(3) + Nether B(3), Ocean(3)           → 3 eyes → "Stage 3 Complete"  difficulty 3-4
Stage 4  Aether(3), Mine Cells+Warden(3), Elite(3)     → 3 eyes → Stronghold → End    difficulty 4-6
```

- **Each dungeon is two quests:** a `structure` task ("Find this structure!", with a screenshot),
  then an `item` task for its relic. Example: `nova_structures:lone_citadel` → `quest_items:frozen_grail`.
- **Three relics = one eye.** 12 eyes × 3 = 36 relics. Recipes: `DHQ/dungeon_heroes/recipe/*_eye.json`.
- **Wide inside a stage, narrow between stages.** All three branches open together, so a group can
  split up. The next stage needs all three eyes, through a checkmark quest that also pays out.
- **Biome first.** A branch opens with a `biome` task (`#c:is_desert`, `#c:is_swamp`,
  `#dungeon_heroes:creepy_forest`), then shows that biome's dungeons.
- **Optional dungeons are catch-up sources.** Kisegi Sanctuary and Infested Temple text: "if you are
  in need of more power, seek out this dungeon" (`CH` quests `3B1E803C0DE0D815`, `05EDF3599D5E4CBA`).
- **Hidden, not locked:** `hide_quest_until_deps_complete: true` on the chapter and
  `show_lock_icons: false` in `data.snbt`. This is the opposite of our "visible but blocked" rule.

**MMC5 and BMC5, for contrast:** one chapter per dimension, mostly open from the start, with
kill/structure checklists. MMC5's eye chapter has 21 quests, 17 with no dependency
(`MMC5/config/ftbquests/quests/chapters/9the_eyes.snbt`). Popular, but not a progression to copy.

## 2. Locking mechanisms

**The main lock is a crafting chain.** End Remastered disables the vanilla route
(`DH/config/EndRemastered-Fabric/endrem.json`):

```json
"USE_EYE_OF_ENDER": false, "THROW_EYE_OF_ENDER": false, "FRAME_HAS_RANDOM_EYE": true
```

Eyes come from relics (`DHQ/dungeon_heroes/recipe/cold_eye.json`):

```json
"ingredients": [{"item":"bosses_of_mass_destruction:ancient_anima"},
                {"item":"quest_items:frozen_grail"}, {"item":"quest_items:frozen_skull"}],
"result": {"id":"endrem:cold_eye"}
```

| What | How | File |
|---|---|---|
| Mine Cells dimensions | Doorway recipe removed, replaced by a portal frame (loot) + nether star | `DHQ/minecells/recipe/prison_doorway.json`, `DHQ/dungeon_heroes/recipe/prison_doorway.json` |
| Nether, Aether | **Not locked.** Only the quests wait. Outgoing players meet stronger mobs | `CH`; `DH/config/dungeon_difficulty/difficulty_v2.json` |
| Off-theme or overpowered items | `item_obliterator`, ids and regex (`"!aether:.*_gloves"`, `eternal_starlight:wand_of_teleportation`) | `DH/config/item_obliterator.json5` |
| Enchantments | Disable tag: 20 entries, including D&T and WDA ones | `DungeonHeroes_DisabledContent.zip` → `enchantmentdisabletag/tags/enchantment/disabled.json` |
| Enchantment count per item | Limit 3, +1 for rarer items | `DH/config/enchant_limiter.json` |
| Structures | 46 disabled with Structurify, plus overlap prevention | `DH/config/structurify.json` |
| Tunnelling into dungeons | A "no mining" effect inside 19 tagged structure entries | `DHQ/dungeon_difficulty/tags/worldgen/structure/no_mining.json` |

There are no stages and no team-based recipe locks. A player who ignores the book can still enter
the Nether on day one; difficulty and the lack of relic progress are the only brakes.

## 3. Detecting and rewarding dungeon progress

### Task types (all 24 quest files)

`item` 163, `structure` 46, `advancement` 38, `command` 38, `checkmark` 33, `choice` 28,
`dimension` 10, `biome` 6, `xp_levels` 5, `kill` 3, `loot` 1. The count mixes tasks and rewards.

**Only 3 kill tasks in the whole pack.** Bosses are proven by their drop ("Defeat the Wither!" is an
item task for `quest_items:wither_ribcage`). This avoids arguments over who landed the last hit.

### Relics are injected into existing loot tables

`DH/config/quest_items/loot.json` maps 34 loot tables to relics:

```json
"nova_structures:chests/lone_citadel/c_vault_boss": { "rolls": 1.0,
   "items": [{ "itemId": "quest_items:frozen_grail", "weight": 1 }] }
```

**All 19 of its D&T, WDA and Seven Seas table ids exist in our exact jar versions** (checked against
`OUR/`), so this map works for us:

| Difficulty | Structure | Loot table that holds the relic |
|---|---|---|
| 1 | `nova_structures:desert_ruins` | `nova_structures:chests/desert_ruins/desert_ruin_grave` |
| 1 | `nova_structures:jungle_ruins` | `nova_structures:chests/jungle_ruins/jungle_ruins_main_temple` |
| 1 | `nova_structures:creeping_crypt` | `nova_structures:chests/creeping_crypt/vault_creeping` |
| 1 | `nova_structures:undead_crypt` | `nova_structures:chests/undead_crypts_grave` (chance 0.2, many graves) |
| 1 | `dungeons_arise:jungle_tree_house` | `dungeons_arise:chests/jungle_tree_house/jungle_tree_house_treasure` |
| 1 | `dungeons_arise:abandoned_temple` | `dungeons_arise:chests/abandoned_temple/abandoned_temple_map` |
| 2 | `nova_structures:stray_fort` | `nova_structures:chests/stray_fort_archer` |
| 2 | `nova_structures:lone_citadel` | `nova_structures:chests/lone_citadel/c_vault_boss` |
| 2 | `nova_structures:toxic_lair` | `nova_structures:chests/toxic_lair/toxic_boss_vault` |
| 2 | `nova_structures:badlands_miner_outpost` | `nova_structures:chests/badland_miner_outpost` |
| 2 | `dungeons_arise:thornborn_towers` | `dungeons_arise:chests/thornborn_towers/thornborn_towers_top_treasure` |
| 3 | `nova_structures:trident_trial_monument` | `nova_structures:chests/trident_trial_monument/ttm_boss_vault_trident` |
| 3 | Seven Seas corvette / galleon / frigate | `dungeons_arise_seven_seas:chests/<ship>/<ship>_treasure` |
| 3 | `nova_structures:nether_port` | `nova_structures:chests/nether_port/nether_port_chest` |
| 4 | `nova_structures:piglin_donjon` | `nova_structures:chests/piglin_donjon/vault_piglin_donjon` |
| 5 | `dungeons_arise:keep_kayra` | `dungeons_arise:chests/keep_kayra/keep_kayra_garden_treasure` |
| 5 | `dungeons_arise:shiraz_palace` | `dungeons_arise:chests/shiraz_palace/shiraz_palace_elite` |

It also quests `nova_structures:illager_manor`, whose relic sits in
`minecraft:chests/illager_mansion/generic` at chance 0.5. Relics are always in the top, vault or boss
container, never in the entrance chest.

### Several players in one dungeon

- **Party, set up by the quest book.** A start quest runs (`CH` quest `3F141286F3E06802`):
  `/ftbteams party create Team` → `party settings ftbteams:free_to_join true` →
  `party invite @a[distance=..100]`. The project page tells players to use `/ftbteams` "for sharing
  quest objectives".
- **One relic is enough per party.** `default_consume_items: false`, so the relic is detected and
  still available for crafting.
- **Rewards are personal by default** (`default_reward_team: false`). Starter gear, maps and the
  teleport unlocks set `team_reward: true`, so one claim serves the party.
- **XP is shared** within 64 blocks, teammates only (`DH/config/sensible_survival.json`).
- **Death is softened:** revive by hand within 600 ticks (`DH/config/revive.json5`), graves with no
  item loss (`DH/config/yigd.json`).
- **Weak spot:** Lootr is not in the mod list, so normal chests are first come, first served. Two
  separate parties on one world would compete for a relic chest [inference]. D&T and WDA vault
  tables depend on vanilla trial vaults, which pay out once per player [unverified for each one].

**Impact for us:** we have Lootr. Each player can then draw their own relic from the same
Lootr-converted chest [inference]. That is good for donations (everyone can bring one), but a
"donate 5 relics" goal could be met by five people opening one chest. Count distinct dungeons, or
set amounts with that in mind.

### Rewards

28 choice rewards from 20 small tables (pick 1 of several rings, relics, potions or meals). Also
9 Totems of Undying, 10 levels at stages 1, 2 and the Nether milestone, and a Waystones warp scroll for
each of the 12 eyes. Rewards are sideways power or comfort, never the next gate item.

## 4. Order, scaling and mob difficulty

Mod: **Dungeon Difficulty**, [on Modrinth with a NeoForge 1.21.1 build](https://modrinth.com/mod/dungeon-difficulty/versions)
(3.9.2, 2026-10-09; about 798K downloads; Modrinth lists it as all rights reserved).
Config: `DH/config/dungeon_difficulty/difficulty_v2.json`.

| Place | Level |
|---|---|
| Plains, most of the Overworld | none |
| Snowy, desert, jungle biomes | adventure 1 |
| Overworld dungeons by tag `#dungeon_heroes:dungeon_level_1..5` | dungeon 1-5 |
| Nether / its dungeons | adventure 3 / dungeon 3-4 |
| Aether and its dungeons | 4 |
| End / End dungeons / Eternal Starlight | 5 / 5-6 / 6 |

- **Per level:** +20% damage, +40% health, +1 armor, +20% XP. The -0.2 offset cancels level 1's
  damage increase [inference from `value: 0.2, offset: -0.2`].
- **Loot scales with the place:** per level +10% weapon damage/power and +1 health per armor piece.
- **Tags order the dungeons**, so moving one dungeon to another tier is a one-line edit
  (`DHQ/dungeon_heroes/tags/worldgen/structure/dungeon_level_*.json`).
- **"Visual" tiers:** Keep Kayra shows level 5 and gives level 5 loot but has `entity_level: 0`.
  Same for the jungle tree house and Thornborn Towers. This is a clean way to have a *rewarding*
  dungeon without harder mobs.
- **On-screen announcement** of the zone name and level (checked every 5 seconds).

**Trap: multiplayer scaling counts the whole server.** `"counting": "EVERYWHERE", "cap": 10` adds per
extra player +25% health, +5% melee and +10% ranged damage. The
[source](https://github.com/ZsoltMolnarrr/DungeonDifficulty/blob/HEAD/common/src/main/java/net/dungeon_difficulty/logic/PerPlayerDifficulty.java)
uses `getPlayerManager().getPlayerList().size()`. On our server, someone building a colony at spawn
would make a lone explorer's fight harder. The only alternative in that code is `DIMENSION`; we should
set `"enabled": false`. The pack itself "significantly reduced" this boost in
[2.7.0](https://www.curseforge.com/minecraft/modpacks/dungeon-heroes/files/8703305).

### Custom loot for structure mods we also have

- **Added loot:** `DH/config/rpg_series/loot_equipment_v2.json` has 226 loot-table entries, grouped by
  gear tier: about tier 1 for desert/jungle D&T, tier 2 for Lone Citadel and Toxic Lair, tier 3 for
  Piglin Donjon, tier 4 for the End Castle. Same idea as our Ages, done per loot table.
- **Replaced loot:** the author-made `WhenDungeonsArise-LootTweaks-1.21.1-2.1.64.zip` overwrites WDA
  chests with plainer vanilla loot, so the tiers above decide power.
- **MMC5** merges loot instead: `mmc_loot_tweaks.zip` (41 files, Loot Integrations mod) assigns D&T
  tables to easy/medium/hard pools, e.g. `"loot_table": "lootintegrations:chests/hard"` for
  `nova_structures:chests/end_castle/greater_loot`.
- **BMC5** thins WDA out: major structures `spacing 150, separation 140`, minor `80/70`
  (`LessStructures-SpacingTweaks-1.20.1-2.1.56.zip`).
- **Both** move WDA's `heavenly_*` sky ships to End biomes only (`mmc_flying_structures.zip`,
  `WDA-NoFlyingStructures-*.zip`). Dungeon Heroes disables them.

## 5. Flight, teleport and what happens to our mods

| Topic | Dungeon Heroes | Others |
|---|---|---|
| Gliding | Early and encouraged: the `iron_glider` quest comes right after the first outpost. Stone and golden gliders removed | none |
| Elytra | Vanilla elytra not blacklisted; effectively End-gated. `betterend:elytra_crystalite` removed | none |
| Boss anti-flight | Dragon fight: `"antiflightAbility": true` (`DH/config/dragonfight.json`) | none |
| Waystones | Cost scales with distance (`scaled_add_xp_cost(distance, 0.01)`); cross-dimension 27, also the maximum; no inventory button; pets not transported (`DH/config/waystones-common.toml`) | MMC5 and BMC5 use the same cost rules |
| Teleport items | Wand of teleportation and charged ender pearl removed (`item_obliterator.json5`) | none |
| Dungeon travel | 27 "Teleport: X" quests, see below | none |
| Finding dungeons | Explorer's Compass given free early; 20000-block radius, no XP cost, player teleport off (`DH/config/explorerscompass.json`) | none |
| Ars Nouveau | not present | MMC5 leaves glide, blink and warp portals enabled (`MMC5/config/ars_nouveau/glyph_glide.toml`, `glyph_blink.toml`, `MMC5/config/ars_nouveau-server.toml`: `enableWarpPortals = true`) |
| Apotheosis | not present | MMC5 config shows ordinary affix and boss settings; we found no quest or stage gating beyond one `apotheosis:progression/frontier` advancement task |

**The teleport quests are the most interesting travel idea.** After reaching the biome, a hidden node
appears per dungeon. Its checkmark runs:

```
/quest_items locate_waystone nova_structures:lone_citadel minecraft:overworld 25000 800
```

The command finds the structure, then the nearest existing or future waystone within 800 blocks, and
unlocks it ([source](https://github.com/ZsoltMolnarrr/Quest-Items/blob/1.21.1/common/src/main/java/net/quest_items/locator/WaystoneSearch.java)).
So players land *near* the dungeon and still walk. The stage 4 elite dungeons (Keep Kayra, Shiraz,
Deer Cult, Ancient City) have no such node: late dungeons need a real journey.

### Flight and teleport leaks in our own dungeon loot

Checked in `OUR/`. These would bypass an Age lock that only removes recipes:

- **IDAS Archmage's Tower** can drop `ars_nouveau:ritual_flight`:
  `idas:chests/archmages_tower/archmages_tower_library` and `..._treasure`.
- **D&T End Castle** vaults can drop an elytra: `nova_structures:chests/end_castle/vault_brigattine`,
  `vault_galleon`, `vault_slope`. Harmless if the End is late.
- **Incendium** ships "infernal wings", an item based on `minecraft:elytra`
  (`incendium:artifact/tool/infernal_wings`), and a "scroll of returning" whose text says it transports
  to the Overworld (`artifact/patron/scroll_of_returning`, listed in `artifact/scroll_drop`). Which
  chests or mobs give them was not traced.

## 6. For players who dislike heavy combat

What the pack does:

- **24 of 36 relics come from a container, 12 from a boss** (our count). Reaching the top of the tree house
  is enough; nothing checks kills. Caveat: the container count includes boss and trial vaults, which
  still need a fight.
- **Healer role:** Priest is one of 8 classes, with its own starter chain.
- **Safety net:** totems, revive, graves, XP sharing, and a target dummy quest for practice.
- **"Visual" difficulty** dungeons (section 4).
- **Clear pictures and hints** ("From the top of the tree", "From the church spire").

What it does not do: no non-combat route exists. Every stage contains fights and the required bosses
cannot be skipped. For us this is the main thing to change, not copy.

## 7. Ideas for Shared Ages

1. **Relic donations.** One named relic per dungeon, injected with **LootJS** (we have it), items made
   with **KubeJS**. Use relics as the "adventure drop" in each Age's donation pool. Do not port the
   Quest Items mod: published builds are Fabric only. The repo has a `neoforge/` folder, but its entry
   class is still named `ExampleModNeoForge`.
2. **Use the table in section 3 as our Age ladder.** Tier 1 for early Ages, tier 2 middle, tier 3-5
   late. Ids are verified against our jars.
3. **Points at three depths per dungeon:** find it (`structure` task, few points, works for pacifists),
   bring the relic (most points), optional boss (bonus). Non-fighters then always contribute.
4. **Offer choices: "any 3 of 6 dungeons"**, not all. Dungeon Heroes needs all nine per stage, which
   would be a blocker for a casual group. Include peaceful IDAS places (`idas:wizard_tower`,
   `idas:collectors_museum`, `idas:bazaar`, `idas:tree_of_wisdom`); check in game that they are calm.
5. **Own structure tags per Age** (`shared_ages:tier_1` ...) used by quests and difficulty alike. Accept
   groups of similar structures by tag, as with `#dungeon_heroes:large_pirate_ship`.
6. **Open a nearby arrival point as a late-Age reward**, never the dungeon door, and charge for it.
   Mid Ages can hand out a vanilla exploration map instead; `DHQ/dungeon_heroes/loot_table/pillager_outpost_map.json`
   is a working example using only vanilla functions.
7. **Dungeon Difficulty, if at all, gently:** low per-level values, `per_player_difficulty` off, loot
   scaling off or small because Apotheosis already scales loot. Test with Apotheosis first.
8. **Strip locked travel items from loot** by Age with LootJS, starting with the leaks in section 5.
9. **Enforce dimension locks for real.** Dungeon Heroes relies on guidance; a server-wide Age needs a
   KubeJS check, since players here can simply walk into the Nether.
10. **Keep future rows visible.** Do not copy `hide_quest_until_deps_complete`.

## 8. What went badly

- **Long travel** was the pain that led to the teleport quests ("one-time waystone unlock", 2.7.0).
  They then needed dependency fixes in [2.7.1](https://www.curseforge.com/minecraft/modpacks/dungeon-heroes/files/8706637)
  and [2.7.2](https://www.curseforge.com/minecraft/modpacks/dungeon-heroes/files/8858267), and a waystone
  config repair in [2.7.3](https://www.curseforge.com/minecraft/modpacks/dungeon-heroes/files/8872983).
- **Sequence breaking:** Mine Cells portals were reachable early until frames shipped empty (2.7.0).
- **Player-count scaling** was too strong and cut (2.7.0).
- **Too generous chests** and overlapping structures were fixed in
  [2.7.4](https://www.curseforge.com/minecraft/modpacks/dungeon-heroes/files/9003896).
- **Dungeon variants can lack the quest room.** The Bastille quest warns: "some Bastilles have no
  Church". Pick a loot table that every variant generates, or accept several.
- **Worldgen lag from searching.** Comments in `WaystoneSearch.java` describe a chunk-unload burst "that
  used to freeze the server". Never run structure searches for many players at once; pre-generate.
- **FTB Quests detection bug, still open:** [FTB-Mods-Issues #1517](https://github.com/FTBTeam/FTB-Mods-Issues/issues/1517)
  reports kill tasks, and sometimes item/biome/structure tasks, failing, including on 1.21.1 NeoForge
  (2101.1.30). One reporter ties it to *flexible* progression mode. Use `progression_mode: "linear"`
  and prefer item proof over kill tasks.

## 9. Not verified

- No player comments or issue tracker could be read: the CurseForge page links only a Discord.
  Section 8 is from changelogs and source.
- Changelogs were read through a summarising fetcher, so short quotes are exact phrases it returned,
  not checked against the raw page.
- Loot table ids were checked in our jars; spawn frequency and relic drop behaviour with Lootr were not
  tested in game.
