# All the Mods 10 (and To the Sky): how progression is managed

Researched 2026-12-12 from real files.

**Sources**

| Short name | What | Version |
|---|---|---|
| `ATM10:` | https://github.com/AllTheMods/ATM-10 | commit `ede1173` (2026-12-11) |
| `zip:` | https://mediafilez.forgecdn.net/files/10130/60/All-the-Mods-10-8.7.zip | release 8.7, 498 mods, NeoForge 21.1.268 |
| `Sky:` | https://github.com/AllTheMods/All-the-mods-10-Sky | commit `2b7b674` (2026-12-03) |
| `Apoth src:` | https://github.com/Shadows-of-Fire/Apotheosis , Apothic-Enchanting, Apothic-Attributes, branch `1.21` | Apotheosis `version=8.9.0` |

The 8.7 release zip and the repo were diffed (ignoring line endings): configs match except `overlapless-common.toml`, and KubeJS scripts/data match. The repo is therefore a faithful view of what ships. The Sky release zip was not downloaded; Sky claims come from its repo only.

Counts below were made by parsing every `.snbt` quest file. "Default" comparisons use the `# Default:` comments inside the shipped config files; a key without such a comment could not be compared, and this is noted where it matters.

**Licence warning.** ATM scripts and quests are All Rights Reserved (`ATM10:config/ftbquests/quests/README.md`, plus a header in every script). On reuse the team answered: "We have no say over private work, but do not publish or make available anything public" (https://github.com/AllTheMods/ATM-10/issues/4517). Borrow patterns, do not copy files, especially if our repo is public.

---

## 0. Short answer

- ATM10 uses **no stages at all**. A search of `kubejs/`, `config/`, `defaultconfigs/` and the mod list for game stages, KubeJS player stages, recipe stages and similar found nothing (only an unrelated word match in `mahoutsukai-server.toml`). There are no stage mods in the mod list (`ATM10:config/crash_assistant/modlist.json`).
- The pack says so in its Welcome chapter: "In this modpack, quests are optional. Mods are not gated behind completing any quests!" (`ATM10:config/ftbquests/quests/lang/en_us/chapters/welcome.snbt`, quest `3708A478`).
- The endgame is gated by **recipe cost and breadth** (the ATM Star needs items from about 25 mods), by **mining tier**, and by **where an item can be found**.
- Sky uses the same approach with harder acquisition. Its main extra "gates" are a partly linear quest book and a list of removed items. It has no stages either.
- **ATM10 is a poor model for shared-age locking and a good model for quest-book layout.** The most reusable code pattern is its server "banlist" script (section 2.6). The most useful finding for us is in Apotheosis itself, not in ATM's config (section 4).

---

## 1. Structure

### 1.1 Chapters and counts (ATM10)

67 chapters, 4,892 quests, 11 groups (including ungrouped). 643 quests (13%) are flagged `optional`; 75 are invisible, most of them hidden copyright notices.

| Group | Chapters (quests, optional) |
|---|---|
| ungrouped | Welcome (6), Bounty Board (50), Building Tips (91), Tips and Tricks (26) |
| **Main Questline** | 1 The Beginning (36, 5 opt), 2 Allthemodium (54, 5), 3 The ATM Star (128, 9), 4 Creative (39, 1) |
| Tools and Gear | Apotheosis Gear (30), Artifacts (50), Basic Armor (128, **108 opt**), Basic Tools (77, **70 opt**), Mahou (36), Relics (26), Silent Gear (69, 27) |
| Storage | Basic Storage (90, 44), AE2 (74), Extended AE (56), Refined Storage (72) |
| Logistics | Basic Logistics (40), Integrated Dynamics (28), Modular Routers (55), Pylons (13) |
| Resources | Apothic Spawners (36), Food (35), HNN (50, 34), Mystical Agriculture (189), **Productive Bees (251)**, Productive Trees (167) |
| Tech | **Create (90)**, **Create Addons (51, 12)**, Draconic (140), IE (127, 33), IF (78, 24), Just Dire Things (154), Mekanism (90), Mek Reactors (94, 23), Oritech (57), XyCraft (27), PneumaticCraft (127), Railcraft (52) |
| Modern Industrialization | Steam (31), Electric (51), Digital (67), End Game (26) |
| Power | Basic (35), Extreme Reactors (33), Generators (47), Powah (109) |
| Magic | **Apothic Enchanting (59)**, **Ars Nouveau (130)**, EvilCraft (45), Forbidden (63), Iron's Spells (103), Nature's Aura (25), Neo Vitae (88, 46), Occultism (64), Theurgy (45) |
| Exploration | Aether (73), Bumblezone (114), Auroral (21), Cataclysm (110), Deeper and Darker (45), Eternal Starlight (193), Ice and Fire (87), Twilight (57), Undergarden (82) |

The main questline is only **257 quests, about 5%** of the book. The rest are mod guides, so in practice nearly everything is optional even though only 13% carries the flag.

### 1.2 Gating between chapters

Almost none. Cross-chapter dependencies exist only in:
- the four Modern Industrialization chapters (Steam -> Electric -> Digital -> End Game), and
- Apothic Enchanting (4 links to Apotheosis Gear).

Even main questline chapters 1 -> 2 -> 3 -> 4 have **no dependency links**. Chapter 2 just starts with a netherite ingot task and tells you that you should have finished vanilla first (`ATM10:.../chapters/allthemodium.snbt`, quest `4B2146`).

### 1.3 Global quest settings

`ATM10:config/ftbquests/quests/data.snbt`:

```
default_autoclaim_rewards: "disabled"
default_consume_items: false
default_reward_team: false
progression_mode: "flexible"
show_lock_icons: true
lock_message: ""
```

- `flexible` means a task completes even when earlier quests are not done; only reward claiming waits. 36 chapters also set it explicitly; 3 set `linear`.
- `default_reward_team: false` means each team member claims rewards separately. This caused a known balance problem (section 6.2).

### 1.4 Hiding and locking inside chapters

Occurrences of `true` across all chapters:

| Field | ATM10 | Sky |
|---|---|---|
| `hide_until_deps_visible` | 127 | 89 |
| `hide_until_deps_complete` | 53 | 16 |
| `hide_details_until_startable` | 9 | 7 |
| `hide_dependency_lines` | 446 | 364 |
| `hide_dependent_lines` | 384 | 223 |

Hiding is rare and mostly cosmetic. The line-hiding flags are used much more, to stop the chapter from turning into spaghetti.

Alternatives ("A or B") use `dependency_requirement`: 60 x `one_completed`, 6 x `one_started`, 2 x `all_started`.

---

## 2. Disabling and gating mechanisms

### 2.1 ATM Star (recipe breadth)

The final recipe is a machine recipe in a custom multiblock, `ATM10:kubejs/server_scripts/modpack/runic_multis/recipes/star_altar.js`:

```js
allthemods.recipes.modern_industrialization.star_altar(2048, 200)
  .itemIn('28x allthemodium:unobtainium_allthemodium_alloy_block')
  .itemIn('15x allthecompressed:nether_star_block_3x')
  ...
  .itemIn('allthetweaks:dragon_soul')
  .itemIn('allthetweaks:withers_compass')
  ...
  .itemOut('allthetweaks:atm_star')
```

Each named part (Dragon Soul, Wither's Compass, Philosopher's Fuel, Nexium Emitter, Oblivion Shard, Pulsating Black Hole, Improbable Probability Device, Dimensional Seed, Patrick Star, Creative Essence) is a normal shaped recipe that mixes about 9 items from different mods: `ATM10:kubejs/server_scripts/modpack/att_items.js`. Example: the Dragon Soul needs Apothic Enchanting, Occultism, Productive Trees, HNN, Allthemodium, Productive Bees, Cataclysm and Eternal Starlight items.

Two details worth noting:
- Parts accept **either/or** ingredients so one disliked mod is not mandatory: `Ingredient.of(['modern_industrialization:large_advanced_motor', 'create:mechanical_arm'])`. The quest book mirrors this with `one_completed`.
- If a mod is missing, the recipe substitutes a placeholder (`Platform.isLoaded("eternal_starlight") ? ... : 'ftbquests:missing_item[...]'`).

After the first star: creative items cost one star each (`ATM10:kubejs/server_scripts/modpack/atm_star_creative.js`), and stars can be automated through "Star Shards" from a special bee (chapter 4).

### 2.2 Allthemodium tiers (mining tier + location + template)

Documented to players in `ATM10:kubejs/client_scripts/tooltips.js` and the Allthemodium chapter:

| Tier | Needs to mine | Ore found in | Smithing template found in |
|---|---|---|---|
| Allthemodium | Netherite | Deep Dark (air-exposed), Mining Dimension | Suspicious clay, Ancient Cities |
| Vibranium | Allthemodium | Nether, The Other | Suspicious soul sand, Bastions |
| Unobtainium | Vibranium | End Highlands | Trial spawner, Dungeon library in The Other |

- Each gear tier is a smithing upgrade from the previous one (`ATM10:kubejs/server_scripts/mods/Allthemodium/Recipes.js`).
- Alloys need all tiers plus the heart of the Piglich boss and one route per magic/tech mod (Powah energizing, Ars enchanting apparatus): `ATM10:kubejs/server_scripts/modpack/atm_alloys.js`.
- Quarries mine allthemodium but void the drops (quest `18FAD5`). 
- The gate leaks: Mystical Agriculture pickaxes mine at netherite tier, so a player collected ATM ore without the netherite step. Closed as "just a different path of progression" (https://github.com/AllTheMods/ATM-10/issues/1416).

### 2.3 Dimensions

No dimension lock. Access is by item cost: the Teleport Pad costs 4 allthemodium nuggets and an ender pearl, and leads to the Mining Dimension (from the Overworld) or The Other (from the Nether) (quests `07FDA4`, `2C4299`, `0CC063`). Twilight Forest portal settings are stock, including `disablePortalCreation = false` (`ATM10:config/twilightforest-common.toml`).

The Mining Dimension is filled by script with modded ores (`ATM10:kubejs/server_scripts/modpack/miningDim.js`).

### 2.4 Recipe replacement as a late-game gate

| Item | Change | File under `ATM10:kubejs/server_scripts/` |
|---|---|---|
| Entangled block (remote inventory link) | removed, re-added with unobtainium, enderium block, Quantum Entangloporter | `mods/Entangled/Recipes.js` |
| Time in a Bottle | re-recipe'd with items from six mods, including a tier 4 productivity upgrade | `mods/Time In A Bottle/Recipes.js` |
| JDT ore x-ray upgrade | now needs unobtainium | `mods/JustDireThings/Recipes.js` |
| Productivity upgrade 4 (Productive Bees) | now needs unobtainium nuggets and hearts of the sea | `mods/Productive Bees/Recipes.js` |
| **Create Enchantment Industry infuser** | now needs an Apotheosis God-Fused Pearl, or a near-maximum (100 eterna) infusion as fallback | `mods/Create Enchantment Industry/recipes.js` |
| **Modular Bees** hive parts | allthemodium nuggets, vibranium, unobtainium | `mods/modularbees/recipes.js` |
| Mekasuit/Mekatool modules | all made more expensive | `mods/Mekanism/Rebalance/Units.js`, `Gear.js`, `Items.js` |

### 2.5 Config switches and data removal

- Ore scanner ability off: `orescanner = false` (`ATM10:config/justdirethings-server.toml`). The quest text is updated to say "DISABLED", which is a good habit.
- Biome modifiers are removed by generating `{"type": "neoforge:none"}` for a list of ids; only `create:neoforge/biome_modifier/zinc_ore` is on it (`Tweaks/disable_biome_modifier.js` + `_ids.json`).
- Loot tables and recipes are removed by generating a file with `"neoforge:conditions": [{"type":"neoforge:false"}]` (`Tweaks/disable_loot_table.js`). Used as log cleanup, not for balance.

### 2.6 The server banlist (closest thing to our "visible but blocked")

Files: `ATM10:kubejs/server_scripts/banlist_script.js`, `server_scripts/Tweaks/remove_recipes_from_banlist.js`, `client_scripts/server_sync_banlist.js`. Server owners fill a JSON file with `banned_items`, `banned_block_entities`, `banned_entities` and `remove_recipes_by`. The script then:

1. Cancels `ItemEvents.rightClicked` and `BlockEvents.rightClicked` for listed items, with a red status message.
2. Sends the list to each client at login with `player.sendData("banned_items", ...)`, and a client script cancels the click there too, so there is no ghost placement.
3. Cancels `EntityJoinLevelEvent` for banned entities.
4. Replaces banned block entities in loaded chunks with a sign that explains the removal.

This is static (read at startup), but the same shape with a list that depends on the current Age is almost exactly what we need. Gap: it covers right-click use only. It does not cover crafting, equipping, passive effects, deployers or other fake players.

---

## 3. Unlocking and advancing

- No unlock events exist, so there is no team or global state beyond FTB Quests' own team progress.
- Command rewards: 10 in total. Seven give Neo Vitae "anima" (`permission_level: 3`), three grant a Tombstone advancement (`/advancement grant @s only ...`, `permission_level: 2`) as a replacement for a disabled item (`neo_vitae.snbt`, `tips_and_tricks.snbt`). Those same three quests are the only ones that consume items.
- `ATM10:kubejs/server_scripts/announcements/announcements.js` is a useful pattern: announcements keyed by version, shown at login until the player clicks "dismiss" (state in `player.persistentData`). We could use it so that players who were offline when an Age opened see "Age 4 opened: ..." at their next login.

---

## 4. Apotheosis

**ATM10 ships exactly the same versions as us: Apotheosis 8.9.0 and Apothic Enchanting 1.6.4** (`ATM10:config/crash_assistant/modlist.json` against our `mods/apotheosis.pw.toml`, `mods/apothic-enchanting.pw.toml`). Everything here applies directly.

### 4.1 Every change ATM10 makes

| Area | Change | Path |
|---|---|---|
| World tiers | **none** | no `apotheosis.cfg` shipped |
| Gem and affix loot | **none** in weights or tables | - |
| Affix categories | Maps 7 modded tools to a category (for example `silentgear:mace` -> `apotheosis:melee_weapon`) so they can roll affixes | `ATM10:kubejs/data/apotheosis/data_maps/item/loot_category_overrides.json` |
| Elites | Script to disable all 4 elite types exists but is **commented out** | `ATM10:kubejs/server_scripts/mods/Apotheosis/adventure.js` |
| Invaders (bosses) | **none** | - |
| Enchanting limits | 117 enchantments listed; only Miner's Fervor differs from default (max level 5 -> 1) | `ATM10:config/apotheosis/enchantments.cfg` |
| Miner's Fervor | Disabled with a `neoforge:false` condition, and removed from `minecraft:non_treasure` | `ATM10:kubejs/data/apothic_enchanting/enchantment/miners_fervor.json`, `kubejs/server_scripts/Tweaks/tags.js` |
| Spawners | Blacklists bosses, Occultism, Productive Bees, Ice and Fire and others through a shared tag `#allthemods:jank_blacklist` -> `apothic_spawners:blacklisted_from_spawners` | `.../Tweaks/tags.js` |
| Infusion recipes | Extra automated routes (Infused Breath, tomes, shelves) in the late Runic Enchanter | `.../modpack/runic_multis/recipes/runic_enchanter.js` |
| As an ingredient source | Shelves and Infused Breath are required for ATM Star parts | `.../modpack/mini_portals.js`, `att_items.js` |

Create Enchantment Industry goes the other way and is **more** permissive: `blazeEnchanterMaxEnchantLevel` 30 -> 50, `blazeEnchanterMaxSuperEnchantLevel` 60 -> 100 (`ATM10:config/create_enchantment_industry-server.toml`).

### 4.2 Sky caps enchantments

`Sky:config/apotheosis/enchantments.cfg` changes 50 values. This is a ready reference for moderate caps:

| Enchantment | Default max | Sky |
|---|---|---|
| Efficiency | 9 | 5 |
| Fortune | 8 | 5 (plus `Forced Level Cap` 5) |
| Looting | 8 | 5 |
| Unbreaking | 8 | 5 |
| Sharpness | 9 | 7 |
| Feather Falling | 11 | 8 |
| Create Capacity | 6 | 3 |

Sky also disables Berserker's Fury (`Sky:kubejs/data/apothic_enchanting/enchantment/berserkers_fury.json`) and edits one existing Summit-tier wandering trade (`greatplate_of_eternity.json`).

### 4.3 World tiers: the part that matters for us

From `Apoth src:`:

- Tiers are Haven, Frontier, Ascent, Summit, Pinnacle. The tier is stored **per player** and each player chooses it; loot and mobs use the active or closest player's tier (`schema/tier/WorldTier.md`).
- A tier is unlocked when the player has its advancement (`tiers/WorldTier.java`, `isUnlocked`). Vanilla requirements (from the code and ATM's quest text): Haven: any affixed item. Frontier: full Common+ set. Ascent: invader kill plus Uncommon+ set. Summit: Wither plus Rare+ set. Pinnacle: Ender Dragon plus Epic+ set (`advancement/progression/*.json`).
- **Config `Enable Manual World Tier Changes`** in category `world_tiers` (`AdventureConfig.java` line 128). Its comment: "Disabling this does NOT automatically change world tiers when unlocked. You will need to set that up yourself." The file is `config/apotheosis/apotheosis.cfg`.
- **Command** `/apoth set_world_tier <player> <tier>`, permission level 2 (`commands/WorldTierCommand.java`). `WorldTier.setTier` does not check the unlock advancement.
- **Invaders do not spawn in Haven**: `spawn_chances` has `"haven": 0.0` in all listed vanilla dimensions, 0.018 to 0.035 in higher tiers (`data_maps/dimension_type/invader_spawn_rules.json`).
- **The tier also limits enchanting.** `tier_augments/<tier>/max_eterna.json` subtracts from a 100 maximum: Haven 30, Frontier 45, Ascent 60, Summit 75, Pinnacle 100.

So Apotheosis already has a five-step stage system that a server script can drive.

The quest book shows the tiers as a ladder of `advancement` tasks such as `apotheosis:progression/ascent` (`ATM10:.../chapters/apotheosis_gear.snbt`). Players found the system hard to discover: "bosses cant spawn above rare" (https://github.com/AllTheMods/ATM-10/issues/1979) was simply someone who did not know tiers existed.

---

## 5. Other mods we also have

### 5.1 Flight and teleport

**Ars Nouveau: no balance change.** I searched `kubejs/` and all configs for `ars_nouveau`, glide, flight, warp and related words.
- The only Ars recipe edit is a stonecutting convenience recipe (`ATM10:kubejs/server_scripts/mods/Ars Nouveau/recipes.js`).
- `ars_nouveau-common.toml` has no flight or warp entries and no value that differs from a stated default. No per-glyph config for core Ars is shipped.
- Glide, Blink, Leap, Launch, Ritual of Flight and Ritual of Warping are all ordinary quests (`ars_nouveau.snbt`, for example `4A41FCBF`, `7471CDF5`, `21EC1A57`).
- Sky changes one glyph, Wall, to cost dragon's breath and a diamond block (`Sky:kubejs/server_scripts/mods/ars_nouveau/recipes.js`).
- Usable hook for us: glyphs have a TOML with `enabled`, `glyph_tier`, `per_spell_limit` and `invalid_combos`. ATM ships two add-on examples, `config/ars_technica/glyph_obliterate.toml` and `config/ars_elemental/glyph_nullify_defense.toml`. I did not verify whether these reload without a restart.

**Everything else is generous or stock:**

| Source | ATM10 | Path |
|---|---|---|
| `/home`, `/spawn`, `/rtp` (FTB Essentials) | **On, and taught in the Welcome chapter**. No config shipped, so mod defaults apply | `welcome.snbt` quest `7658C1C6` |
| Waystones | XP cost **turned off**: `enableCosts = false` (mod default is `true`, per [WaystonesConfigData.java](https://github.com/TwelveIterationMods/Waystones/blob/1.21.1/common/src/main/java/net/blay09/mods/waystones/config/WaystonesConfigData.java)). Waystones are also a common quest reward | `config/waystones-common.toml`, `reward_tables/common.snbt` |
| Iron Jetpacks | Available from a wooden tier upward; no early gate. Only the creative jetpack needs an ATM Star | `tips_and_tricks.snbt` quest `32ECD93A`, `atm_star_creative.js` |
| Mekanism flight | The one real flight nerf: jetpack, elytra and gravity modules cost much more. The gravity module needs a nether star and an **unobtainium block** | `mods/Mekanism/Rebalance/Units.js` |
| Create Hypertubes | Only a replacement recipe for the tube scanner | `kubejs/data/create_hypertube/recipe/sequenced_assembly/` |
| Ender Storage | No changes found | - |

Sky: random teleport off (`Sky:defaultconfigs/ftbessentials-server.snbt`), teleport pad removed, and the Angel Ring reduced from six recipes to one with a nether star (`Sky:kubejs/server_scripts/mods/Excessive Utilities/angel_ring.js`).

Known trouble: players were stuck with permanent creative flight. The fix was `/attribute <player> neoforge:creative_flight base set 0.0` (https://github.com/AllTheMods/ATM-10/issues/240). Relevant if we script flight on or off with that attribute.

### 5.2 Other mods

- **Create:** almost untouched. Schematicannon recipe id removed, tracks excluded from FTB Ultimine (so it does not break crossing tracks), zinc ore modifier disabled, some crushing recipes for other mods. No Create server config is shipped. Files: `kubejs/server_scripts/mods/Create/recipes.js`, `tags.js`. Create is **optional** for the star.
- **Productive Bees:** honey bucket recipes removed (conflict cleanup), productivity tier 4 moved to unobtainium, extra bees and combs added. No config changes shipped.
- **Sophisticated Storage / Backpacks:** configs are shipped, and every value that has a `# Default:` comment is at that default (157 such comments in `config/sophisticatedstorage-server.toml`, 92 in `config/sophisticatedbackpacks-server.toml`). No recipe changes were found. Both are presented as plain optional quests (44 of 90 in Basic Storage).
- **MineColonies** (present, 1.1.1435 snapshot): **not a progression system in ATM10.** Changes are supply ship/camp recipes (a banner, iron bars and any chest boats) and 26 ingredient swaps to common crop tags, so other mods' crops work in colony food (`mods/Minecolonies/Recipes.js`, `tags.js`). It has no chapter: only a weapon quest in Basic Tools and a Supply Camp entry in Building Tips.
- **Dungeon loot:** Lootr is present. When Dungeons Arise gets altered structure weights and biome lists, adding The Other's biomes (`kubejs/data/dungeons_arise/`). No general loot nerf was found.
- **Mob caps:** InControl denies spawns of common mobs once 15 of that type exist (bats: 5) (`defaultconfigs/incontrol/spawn.json`). This is for performance.

---

## 6. Quest book craft

### 6.1 What ATM10 does well

**Layout**
- One root quest per chapter, visually dominant: shape `gear` or `hexagon`, size 2.0 to 3.0, normal quests size 1. Examples: Create (gear, 3.0), Ars (gear, 1.5), Chapter 1 (hexagon, 2.0).
- `autofocus_id` on 10 chapters opens the view on the start quest.
- Shape carries meaning. In Chapter 1 the size 2.0 gears are the boss goals (The End, Warden, Wither) and hexagons mark steps towards them. Sky formalises it with presets in `data.snbt`: `goal` = hexagon 2.0, `info` = gear 1.0, `normal` = square 1.0.
- Create's chapter carries 132 decorative images that build coloured panels and section headers. Some images are clickable links to other quests (`click: "#<quest id>"`).
- The Star chapter is hub and spoke: a "mod intro" quest (rsquare, 2.0) per mod, ingredient quests at 1.25, the named part as an octagon at 2.5, then the star.

**Text**
- 3,640 of 4,892 quests (74%) have a description. Median length is about 250 characters, 90th percentile about 600. 477 have an inline picture, for example the structure to look for.
- The usual pattern is what it is, then concrete steps, then a "Tip:" line. Item and mod names are coloured.
- The start text states the goal and the freedom: "free to explore ... However, there is an endgame goal: Making the ATM Star!" (quest `5CF320`).
- Texts sit in `lang/en_us/chapters/*.snbt`, separate from layout, using the FTB Quests Lang Splitter mod.

**Tasks**
- 5,461 item, 229 checkmark, 224 kill, 81 structure, 54 advancement, 54 biome, 29 dimension, 17 observation.
- 400 quests use an `ftbfiltersystem:smart_filter` item, for example `or(item(sophisticatedstorage:iron_chest)item(sophisticatedstorage:iron_barrel))`, so any equivalent item counts.

**Rewards**
- 3,026 item, 1,964 XP, 949 XP levels, 1,044 `random`, 261 `loot`, 95 `choice`, 10 command.
- 61 reward tables: a Common/Uncommon/Rare/Epic/Legendary ladder plus one small table per mod (for example "Productive Bees: Genes", used 140 times).
- Typical reward is 10 to 100 XP plus a little more of what you just made, or something needed for the next step.
- `exclude_from_claim_all` is set on 1,366 rewards.

### 6.2 What went badly

- **Rewards break the pacing on a small server.** Issue [#3293](https://github.com/AllTheMods/ATM-10/issues/3293), from a three-player server: "Progression is shared and duplicates can be op". They received dragon eggs, ender chests and ultimate cables long before they could earn them. Three players reaching the Mining Dimension could also craft ore sight charms at once and find all the allthemodium they wanted, which cancelled the careful ore scarcity. Another commenter disagreed: it is a kitchen-sink pack and people like the rewards. The files fit the complaint: `default_reward_team: false`, and the Rare table contains a dragon egg and a beacon (`reward_tables/rare.snbt`). **This is our exact scenario.**
- **Linear mode annoys people.** Sky shipped with `progression_mode: "linear"`. Issue [Sky #407](https://github.com/AllTheMods/All-the-mods-10-Sky/issues/407) asked for flexible: crafting something early did not count. 43 of 56 Sky chapters now override it to flexible.
- **Item matching bugs.** One comb completed many bee quests because component matching was missing ([#3210](https://github.com/AllTheMods/ATM-10/issues/3210)). Set `match_components` for items that differ only by data.
- **Stuck quests.** An early pickaxe quest would not complete for teams on a server, and the advice was to enable cheats ([#2052](https://github.com/AllTheMods/ATM-10/issues/2052)). Plan an admin way to force completion.
- **A cheap item in a compat mod skipped Apotheosis limits.** The Create infuser bypassed infusion requirements and the tier's eterna cap until its recipe was moved late ([#4255](https://github.com/AllTheMods/ATM-10/pull/4255)). **We have Create Enchantment Industry and the same Apotheosis version, so we have the same hole.**
- **Size.** Nearly 4,900 quests is a reference work, not a path. A new player needs the main line to be obvious.

---

## 7. All the Mods 10: To the Sky

- 56 chapters, 3,910 quests, 646 optional (17%). Groups: Skyblock Quests (main), The Basics, Technology, Modern Industrialization, Mod specific.
- Main line: 1 Starting Out (46), 2 The Cool Parts (73), 3 AllTheModium (46), 4 ATM Star (70), 5 Creative (14): **249 quests**.
- **No stages.** The real gate is that resources come from sieving (Ex Deorum).
- The brief's idea that it is "more strongly gated" is only partly right:
  - Book default is linear, though mostly overridden. 13 chapters stay linear, including main chapters 1, 3, 4 and 5.
  - Chapter 4 depends on quests in **18 other chapters** (Chapter 3 plus 17 mod chapters), so the star visibly pulls in the mod chapters. ATM10 uses standalone copies instead.
  - The star itself uses Extended Crafting's 9x9 table with "singularities" at 25,000 items each (`Sky:kubejs/data/extendedcrafting/recipe/atm_star.json`, quest `15CB91`).
  - About 35 item entries (some are patterns covering many items) are removed completely, including the teleport pad, chunk-loading anchors, ender quarries and early generators, plus many resource seeds (`Sky:kubejs/server_scripts/tweaks/removals.js`).
  - The first AllTheModium smithing template is crafted from a metal block instead of being found in a structure (quest `615CE4`).
- Nice extra: `emergency_items` gives 4 saplings every 60 seconds from the quest screen, with a quest that explains it.

---

## 8. Recommendations for Shared Ages

Ideas here are my own inference from the evidence above; none have been tested in our pack.

### Borrow

1. **Drive Apotheosis world tiers from the Age.** Set `Enable Manual World Tier Changes` to false in `config/apotheosis/apotheosis.cfg`. On Age-up and on login, run `/apoth set_world_tier <player> <tier>`. Result: one shared difficulty, no player rushes ahead, loot improves for everyone together.
   - Fits the owner's taste: staying in **Haven means no invaders at all**.
   - Trade-off: Haven caps enchanting at 30 eterna. Either raise tiers slowly, or keep a low tier and override `data/apotheosis/tier_augments/<tier>/max_eterna.json` and `data/apotheosis/data_maps/dimension_type/invader_spawn_rules.json` in our datapack.
2. **Age-aware version of the banlist pattern** (section 2.6): server cancel, client sync and a message such as "Unlocks in Age 4". Write our own code, and add crafting, equip and fake-player handling.
3. **Close the infuser hole:** gate `create_enchantment_industry:infuser` behind a late Age or a high infusion.
4. **Cap enchantments** with Sky-like values if enchanting becomes too strong. This is one config file.
5. **Quest layout rules:** one oversized gear or hexagon "Start here" per path, `autofocus_id` on it, fixed meaning per shape, colour consistent per item, text as goal -> steps -> tip, pictures for places.
6. **Smart filters** for "any of these" tasks, and `one_completed` for "this or that". Both suit our three paths.
7. **Multi-source donation items**, like the star parts: each Age item needs something from each path, with either/or options.
8. **Login announcement with dismiss** for players who missed an Age-up.
9. **MineColonies crop tags:** let other mods' crops satisfy colony recipes. A small change that helps the settlement path.
10. **Item location tooltips:** "Found in ..." and "Unlocks in Age ..." on the item itself.

### Avoid

1. **Per-player rewards on a shared quest.** Set `default_reward_team: true`, and never put tier-skipping items (dragon egg, beacon, waystones, high-tier cables) in random tables. Award Age Points once per team.
2. **Linear mode for path chapters.** Use flexible, and lock only the Age ladder itself.
3. **Free `/home`, `/rtp` and free waystones.** ATM10 allows them, and this would undercut Create trains and Aeronautics directly. We do not currently ship FTB Essentials or Waystones; keep it that way, or gate them late.
4. **Relying on recipe cost to slow players.** ATM10 accepts bypasses as "a different path of progression". Our design cannot, so Age locks need a real check, not just an expensive recipe.
5. **Book size.** ATM10's useful core is about 250 quests. That is a sensible ceiling for our whole book.

### Not answered here

- Whether glyph TOMLs and `apotheosis.cfg` reload live, and whether repeated `set_world_tier` calls have side effects. Test before relying on them.
- ATM10 Aeronautics is covered by another report.
