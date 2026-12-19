# Magic in Shared Ages: fourth path or not?

Research for the full Age ladder. Question from the owner: should magic (Ars Nouveau and add-ons, Apothic
Enchanting, Apotheosis gems and reforging, Create Enchantment Industry) become a fourth path next to tech,
settlement and adventure?

Sources:

- `JAR:` the mod jars in `build/test-server/mods` (read as zip files): recipes, lang, advancements, loot tables.
- `CFG:` configs the test server generated with mod defaults in `build/test-server/config` (our repo ships none
  for these mods).
- `REG:` the registry dump in `docs/registry/` (items, effects, entities, dimensions, structures, advancements).
- Reports in `docs/research/`, cited as `atm10.md §4.3` and so on.

Versions: Ars Nouveau 5.14.0, Ars Additions 21.3.0, Ars Controle 1.6.16, Ars Creo 5.4.0, Ars Elemancy 1.18.3,
Ars Elemental 0.7.12.1, Ars Technica 2.7.6, Ars Zero 2.1.0, Not Enough Glyphs 4.6.4, Starbunclemania 1.5.9,
Apotheosis 8.9.0, Apothic Attributes 2.11.0, Apothic Enchanting 1.6.4, Create Enchantment Industry 2.5.4b,
Productive Bees 13.14.0.

Every id in this file was checked against `REG:` (items, effects, entities, structures, advancements, item
tags) with a script. Ids that are not registry entries were checked in `JAR:`/`CFG:`: the affixes
`apotheosis:armor/attribute/winged` and `unbound`, the attributes `apothic_attributes:elytra_flight` and
`neoforge:creative_flight` (named in those affix files), the potions `apothic_attributes:*flying`, the loot table
`apotheosis:chests/chest_valuable`, the potion tag `apotheosis:potion_charm_blacklist` and the recipe
`ars_elemental:flight_alt`. Anything not checked is marked **[unverified]**. Anima essence is registered as
`sauce:anima_essence`, not under `ars_elemental`.

---

## 0. Short answer

- **Do not add a fourth Age-points path.** Add a **Magic chapter** (its own "Start here", its own rows per Age)
  whose quests pay into the **existing three paths**: source automation and Create-magic machines pay `tech`,
  familiars, farming rituals, enchanting libraries and decoration pay `settlement`, Wilden, Lich and combat
  glyphs pay `adventure`. `AGES_PATHS` and the "2 of 3" rule stay as they are.
- There is enough magic content for **8 natural tiers** and about 80 quests without padding. But tiers 5 to 8 are
  gated by the same milestones the adventure path already uses (Wilden Chimera, Wither, Ancient City, End).
  A separate path would pay twice for one fight.
- Magic overlaps every path as a **tool set**: mining and building spells against Create, Starbuncles and Storage
  Lecterns against Create logistics, Drygmy jars against mob farming, summons against combat. A separate path
  would let a magic-only player push Ages while ignoring the pack's Create identity.
- **The flight and teleport locks have gaps.** Main missing ones: Ring of Jumping, Thread of Gliding,
  Leap/Launch/Blink, the air foci (they make Launch apply Levitation), Ars Zero's Remove Gravity and Staff of
  Aetherwalk, the Warp Scroll Holder, the Warping Spell Prism, the Planarium, caster tomes from dungeon loot, and
  two Apotheosis affixes that grant elytra or creative flight through an **attribute**. The script's
  effect-stripping does not catch an attribute. See section 5.

---

## 1. Inventory

### 1.1 Size (counted from `CFG:` glyph TOMLs, `JAR:` recipes and `REG:`)

| Part | Count | Notes |
|---|---|---|
| Glyphs total | **212** | Tier 1: 91, tier 2: 75, tier 3: 46 (`glyph_tier` in each `config/<mod>/glyph_*.toml`) |
| - Ars Nouveau | 85 | T1 41, T2 28, T3 16. Starter glyphs: `projectile`, `touch`, `self`, `break`, `harm` |
| - Ars Elemental | 40 | T1 14, T2 15, T3 11 (incl. 15 filter glyphs) |
| - Ars Zero | 22 | T1 5, T2 5, T3 12. 4 augments (`augment_amplify_two/three`, `augment_aoe_two/three`) are `enabled = false` by default |
| - Not Enough Glyphs | 44 recipes | Registers glyphs under 7 namespaces: `not_enough_glyphs` (15), `toomanyglyphs` (14), `arsomega` (8), `ars_elemental` (4, ported), `ars_trinkets` (2), `ars_scalaes` (1), `ars_controle` (1). `not_enough_glyphs:glyph_momentum` has a model but no recipe and no description |
| - Ars Technica | 11 | Create-style processing glyphs (press, polish, fuse, whirl, superheat ...) |
| - Ars Controle | 9 | Logic filters, precise delay |
| - Ars Additions | 3 | `glyph_mark`, `glyph_recall`, `glyph_retaliate`, all T3 |
| - Starbunclemania | 2 | Fluid pickup and place |
| Rituals | **34** | Ars Nouveau 24, Ars Elemental 8, Ars Additions 2 (`REG:` items `*:ritual_*`, minus the brazier) |
| Familiars | **10** | Ars Nouveau 6 (`familiar_amethyst_golem`, `_bookwyrm`, `_drygmy`, `_starbuncle`, `_whirlisprig`, `_wixie`), Ars Elemental 4 (`firenando_familiar`, `flashjack_familiar`, `siren_familiar`, `wraith_familiar`). All need the Ritual of Binding near the creature |
| Automation creatures | 7 | Starbuncle (item transport), Wixie (crafting, potions), Whirlisprig (plant drops), Drygmy (mob drops without killing), Amethyst Golem, Bookwyrm (storage lectern), Alakarkinos (sherds from sand) |
| Spell books | 3 + staves + circlet | `novice_spell_book` -> `apprentice_spell_book` (shown as "Mage's Spell Book") -> `archmage_spell_book`; Ars Zero `novice/mage/archmage_spell_staff`; `ars_zero:spellcasting_circlet` |
| Armor | 3 Ars sets x 2 upgrade tiers; Ars Elemental 4 elements x 3 styles; Ars Elemancy 7 schools x 3 styles; Ars Technica 2 sets | Ars armor upgrade 1 = 2 blaze rods + 2500 source, upgrade 2 = 2 ender pearls + chorus fruit + 5000 source (`JAR: recipe/first_armor_upgrade.json`, `second_armor_upgrade.json`) |
| Threads (armor perks) | 20 Ars Nouveau + 3 Elemental + 1 Additions + 13 NEG | Includes `thread_gliding` (flight), `thread_undying`, `thread_spellpower` |
| Caster tomes | 62 recipes (50 Ars Nouveau + 12 Elemental) | One item id `ars_nouveau:caster_tome` with data. Dropped in dungeon loot when `spawnTomes = true` (default) |
| Items in `REG:` | ~1170 | ars_nouveau 426, ars_elemental 174, ars_zero 129, ars_elemancy 105, ars_additions 67, apothic_enchanting 52, apotheosis 49, ars_technica 34, create_enchantment_industry 34, starbunclemania 31, not_enough_glyphs 29, ars_controle 15, toomanyglyphs 14, arsomega 8, others 4. Many are decor blocks |
| Bosses / elite mobs | Wilden Chimera (`ars_nouveau:wilden_boss`), Lich and Necromancer (`ars_zero:lich`, `ars_zero:necromancer`), rogue mages (`ars_elemental:fire_mage` and 3 others) | |
| Structures | `ars_nouveau:hunter_wilden_den`, `stalker_wilden_den`, `guardian_wilden_den`; `ars_additions:nexus_tower`, `arcane_library`, `ruined_portal`, `ruined_portal_large`; `ars_elemental:starbuncle_shrine`; `ars_zero:necropolis`, `ars_zero:entrance` | All in `REG: structures.tsv` |
| Apothic Enchanting | 31 shelf/table blocks, 24 enchantments, 18 infusion recipes | Ladder: basic -> hell/sea -> infused -> deep/sculk -> end -> ender library |
| Apotheosis (non-boss part) | 128 affix files, 29 gem files, sigils, reforging/salvaging/augmenting/gem cutting tables, 5 world tiers | |
| Create Enchantment Industry | 34 items | Blaze Enchanter/Forger, Printer, Mechanical Grindstone, Infuser, **Brass Bookshelf**, and with Apotheosis: Gem Cutter, Affix Augmentor, Blaze Composer, affix templates |
| Productive Bees | 5 magic bees | `arcane` (source gems) and 4 essence bees (air/earth/fire/water), defined in `JAR: data/productivebees/productivebees/ars_nouveau/*.json`. They use the generic configurable bee and comb items, so a quest task needs the data component [unverified how FTB Quests matches it] |

### 1.2 What each add-on adds

| Mod | Adds | Matters for us |
|---|---|---|
| **Ars Nouveau** | Spells from glyphs, source economy, rituals, familiars, automation creatures, Storage Lectern + Repository (wireless storage), warp scrolls and portals, Planarium pocket dimensions | The core. All flight and teleport roots are here |
| **Ars Additions** | 12 protection charms, Warp Index (remote Storage Lectern), Warp Nexus (9-destination cross-dimension teleporter, found in Nexus Towers), Explorer's Warp Scroll (ruined portal chests), Mark/Recall glyphs, Arcane Permanence (chunk loading, nether star), Locate Structure ritual, Jar of Miner's Wisdom, Source Spawner | Teleport items; already partly locked |
| **Ars Controle** | Logic filter glyphs, Remote, Scryer's Linkage, Portable Brazier Relay, **Warp Scroll Holder** (opens/closes warp portals), **Warping Spell Prism** (sends a spell anywhere, cross-dimension) | Two unlisted teleport paths |
| **Ars Creo** | Starbuncle Wheel (a Starbuncle makes rotation), Create contraptions that carry source jars, turrets, rituals and warp portals (`JAR: ars_creo/contraption/PortalBehavior.class`), display sources | The bridge to Create; free SU |
| **Ars Elemental** | 4 elemental schools with foci (lesser and major), bangles, 12 armor pieces per element, elemental turrets and relays, upstream elevators, 4 familiars, 8 rituals, rogue mage mobs, Siren shrine, soulbound and spell reflection enchants, a second Ritual of Flight recipe (`ars_elemental:flight_alt`) | Air foci turn Launch into Levitation |
| **Ars Elemancy** | 6 dual-school foci and the Focus of Elemancy, bangles and 3 armor styles per school | Pure late-game power; each focus needs 2 major foci, so 2 Marks of Mastery, so 2 Wilden Tributes |
| **Ars Technica** | Glyphs that do Create processing (press, polish, fuse, whirl, apply, pack, superheat), Source Motor (source -> SU), Calibrated Precision Mechanism, Arcane Wrench, Transmutation focus/turret, two armor sets | Tight Create tie-in; also a way around Create machines |
| **Ars Zero** | Multiphase spells (Begin/Tick/End), voxels, geometry constructs, Remove Gravity, Anchor, Lich and Necromancer in the Necropolis, 7 named staves dropped by the Lich (tag `ars_zero:lich_staves`) incl. **Staff of Aetherwalk** ("walk on air") | A real dungeon + boss; one flight item |
| **Not Enough Glyphs** | 44 extra glyphs (filters, propagators, contingencies, Feed, Plow, Ride, Echoing Trail), Spell Binder and 13 threads | Spell depth, little progression weight |
| **Starbunclemania** | Fluid jars and fluid Starbuncles, Fluid Sourcelink (lava, milk, Create chocolate/honey -> source), Source Condenser, 6 Wixie workstation cauldrons (furnace, stonecutter, mixer, cooking pot ...), Starbuncle saddle (rideable), cosmetics | Logistics that compete with Create |
| **Apothic Enchanting** | Eterna/Quanta/Arcana shelves, tomes, infusion, ender leads, library | Natural 5-step ladder by dimension |
| **Apotheosis** (gear part) | Affix loot, gems, sigils, reforging, salvaging, augmenting, potion charms, world tiers | Two flight affixes; world tier caps eterna |
| **Create Enchantment Industry** | Liquid XP, Blaze Enchanter/Forger, Printer, Mechanical Grindstone, Infuser, Brass Bookshelf, Apotheosis gem/affix machines | Brass Bookshelf skips the shelf ladder (section 7) |

### 1.3 How Ars progresses natively

**Books and glyph tiers.** The book tier decides which glyph tier you can scribe:

| Step | Recipe (`JAR:`) | Real gate |
|---|---|---|
| Novice Spell Book (tier 1) | book + iron shovel, pickaxe, axe, sword (or Tattered Tome = lapis + book) | Iron |
| Mage's Spell Book `ars_nouveau:apprentice_spell_book` (tier 2) | novice book + obsidian + 3 diamonds + 2 quartz blocks + 2 blaze rods | **Nether** (blaze rods, quartz) |
| Archmage Spell Book (tier 3) | mage book + 3 ender pearls + 2 emeralds + totem of undying + **nether star** + **Wilden Tribute** | **Wither** + **Wilden Chimera** + Evoker (totem; the Ritual of Challenge can start a raid) |

Glyphs cost XP levels by tier: 27 (T1), 55 (T2), 160 (T3) (`exp` field of every `ars_nouveau:glyph` recipe).
Mana: base 100, +15 per known glyph, +50 per armor tier (`CFG: ars_nouveau-server.toml`).

**Source.** Amethyst shard or lapis -> Source Gem in the Imbuement Chamber (500 source). Source comes from
Sourcelinks: Volcanic (burning fuel), Agronomic (crop growth), Mycelial (food), Vitalic (animal/mob events),
Alchemical (potions); from Sourceberries; from Starbunclemania's Fluid Sourcelink (lava, milk, Create chocolate
and honey); and from Productive Bees' arcane bee. It moves through Source Relays (splitter, collector, depositor,
warper) and on Create contraptions via Ars Creo. Ars Technica's Source Motor turns source into SU.

**Essences.** Source gem + 3 items in the Imbuement Chamber (2000 source): earth (iron, seeds, dirt), fire
(flint and steel, torch, gunpowder), water (water bucket, snow block, kelp), manipulation (button, redstone,
clock), abjuration (fermented spider eye, sugar, milk), **air (feather, Wilden Wing, arrows)**, **conjuration
(Wilden Horn, Starbuncle Token, book)**. So air and conjuration need Wilden drops: light combat at night near a
Wilden Den. Ars Elemental's anima essence needs a wither skeleton skull (Nether fortress).

**Wilden.** Hunter (horn), Stalker (wing), Defender (spike, cold biomes) drop from their dens
(`JAR: loot_table/entities/wilden_*.json`). The **Wilden Chimera** is summoned with the Ritual of Summon Wilden
augmented with a spike, a horn and a wing; it destroys blocks around the brazier and drops the Wilden Tribute.
**Progression needs the Chimera**: the Tribute is in the Archmage book, the Mark of Mastery (all major Elemental
foci, so all of Elemancy), the Focus of Summoning and Spellweave III.

**Other required drops.** Nether: blaze rods, quartz, wither skeleton skulls (anima essence, Wither). End: chorus
fruit (armor upgrade 2, Warp relay, Ender Source Jar), dragon's breath (Linger, Wall, infused breath). Deep Dark:
echo shards (Echoing Trail, sculkshelves).

---

## 2. Natural tier ladder

Eight tiers follow from the recipes. The "Age" column assumes a 10-Age ladder with the Nether in Age 2
(as `config/historystages/global/age_2.json` does today) and the End around Age 8 to 9.

| Tier | Name | Gate (what really blocks it) | Unlocks | Suggested Age |
|---|---|---|---|---|
| M1 | **Spark** | Iron, amethyst or lapis | Novice book, Imbuement Chamber, Source Jar, Scribe's Table, T1 glyphs, Sourceberries, first sourcelinks | 1 |
| M2 | **Source** | Gold, diamond; Wilden drops for air/conjuration essence | Arcane Core, Pedestals, Enchanting Apparatus, all base essences, relays, magebloom and Arcanist/Sorcerer armor, Starbuncle/Wixie/Whirlisprig/Drygmy charms, rituals of the farm, Apothic basic shelves (30 eterna) | 1-2 |
| M3 | **Nether Mage** | Nether: blaze rods, quartz, wither skulls | Mage's Spell Book (T2 glyphs), armor upgrade 1, hellshelf, potion flask/melder, lesser Elemental foci, enchanted turret, anima essence | 2-3 |
| M4 | **Technomancy** | Create brass (precision mechanism) | Ars Technica glyphs and Source Motor, Ars Creo Starbuncle Wheel, Starbunclemania fluid logistics and Wixie cauldrons, Storage Lectern network, CEI Blaze Enchanter, infused hell/sea shelves (45 eterna) | 3-4 |
| M5 | **Wilden Hunt** | Boss: Wilden Chimera; Deep Dark for deepshelf | Wilden Tribute, Mark of Mastery and major foci, Focus of Summoning, Spellweave I-II, Ars Additions charms, deepshelf (60-80 eterna), Necropolis exploration | 5 |
| M6 | **Archmage** | Boss: Wither (nether star), totem | Archmage book (T3 glyphs: Burst, Linger, Wall, Fangs, Summon Vex/Undead, Lightning, Hex, Wither, **Blink**), Ars Elemancy dual foci, Lich staves, Psion's Circlet, Multiphase turret, Ring of Jumping, air foci | 6-7 |
| M7 | **Ender** | Dimension: the End | Armor upgrade 2 (chorus), endshelf and infused breath, Ender Source Jar, all warp items and portals, Planarium, glide/flight | 8 (`age_end`) |
| M8 | **Mastery** | Dragon (dragon head), every school | Focus of Elemancy and Elemancer armor, Ender Library (100 eterna), Spellweave III, Warp Nexus, Stabilized Warp Index (netherite + nether star), Homing glyph (nether star), Nullify Defense | 9-10 |

Tiers M1 to M4 are rich and need no combat. M5 to M8 sit on milestones the adventure path already uses.

---

## 3. The decision

### 3.1 What the other packs did

- **ATM10: a Magic chapter group, not a progression branch.** Ars Nouveau (130 quests) and Apothic Enchanting
  (59) are chapters among eight other magic mods; gating between chapters is only a few links
  (`atm10.md §1.1`, `§1.2`). No Ars balance change at all; glide, blink, leap, launch, flight and warping are
  ordinary quests (`atm10.md §5.1`).
- **ATM10 Aeronautics:** Ars flight ritual and glide glyph are "not restricted", plain item quests, and are
  listed as competitors to airships (`atm10-aeronautics.md §4`). Their advice for us: lock Ars glide, flight and
  warp by Age and list every flight **effect**, not only items (`atm10-aeronautics.md §8` items 3-4).
- **FTB:** StoneBlock 4 moved the warp scroll recipe into a late machine; glide, blink and launch were left open
  (`ftb.md §A5`).
- **Create packs:** no pack gates Ars flight, glide or warp (`create-pack.md §5`). Endventure removed most
  Apothic Enchanting shelves and tomes and the potion charm, as a fit for players who dislike heavy combat
  (`create-pack.md §5`).
- **Adventure pack (MMC5 comparison):** leaves glide, blink and warp portals enabled
  (`adventure-1211.md §5`). Our own IDAS Archmage's Tower loot can drop `ars_nouveau:ritual_flight`
  (`adventure-1211.md §5`, "Flight and teleport leaks").
- **Gated packs:** list the Ars lock targets and note that no stage tool can lock a spell once the glyph is
  known; the safety net is a KubeJS cancel on `SpellCastEvent` or `EffectResolveEvent$Pre`
  (`gated-adventure-and-stages.md`, "How each tool would lock our targets: Ars Nouveau").

No reviewed pack treats magic as a separate progression axis. They make it a chapter and, at most, gate its
travel items.

### 3.2 The options

| | A: 4th path `magic` | B: fold into adventure | C: spread across the 3 paths (own chapter) |
|---|---|---|---|
| Home for magic players | Yes, own bar | Partial; enchanting and automation feel wrong there | Yes, own chapter and "Start here" |
| Diversity rule | Diluted (see 3.3) | Unchanged | Unchanged |
| Double pay for one milestone | Yes: Chimera, Wither, End pay magic and adventure | No | No, each quest pays one path |
| Code change | `AGES_PATHS`, ledger, `kind=paths` texts, every Age's `paths` and `minPathPoints` | None | None, only tags |
| Push towards Create | Weaker | Same | Same; tech quests can require Create parts |
| Clarity in the book | Clear | Clear | Needs a path tag line in every quest text |

### 3.3 What a 4th path does to "at least 2 of 3"

- With 4 paths, "2 of 4" lets a pair such as **tech + magic** open Ages with no settlement or adventure at all.
  Magic tiers 5-8 are the adventure milestones, so magic is the easiest second path for a tech player.
- If the owner still wants 4 paths, a rule that keeps the intent: **Ages 2-4: 2 of 4 paths at 20% share;
  Age 5 onward: 3 of 4 paths at 15% share; and from Age 5, at least 2 of the counted paths must be tech,
  settlement or adventure.** The last clause needs a small change in `agesCountedPaths`. Add `'magic'` to
  `AGES_PATHS` and tag quests `path=magic`.

### 3.4 Will magic trivialise the other paths?

Yes, in specific places, whatever the path decision. Gate them by Age, not by path.

| Risk | Ids | Effect on other paths |
|---|---|---|
| Mass mining and terrain | `ars_nouveau:glyph_break` + `glyph_aoe` + `glyph_pierce` + `glyph_fortune`; `ars_zero:augment_cube`, `augment_sphere`, `augment_hollow`, `effect_geometrize`; `ars_nouveau:ritual_burrowing` (4 holes to bedrock) | Replaces drills and Create mining contraptions |
| Ore finding | `ars_nouveau:ritual_scrying`, `glyph_sense_magic`, `ars_additions:ritual_locate_structure`, `ars_additions:wayfinder` | Removes exploration effort |
| Create processing without machines | `ars_technica:glyph_press`, `glyph_polish`, `glyph_fuse`, `glyph_whirl`, `glyph_superheat`; `ars_nouveau:glyph_crush`, `glyph_smelt` | Each Technica glyph needs the Create machine in its recipe, so low risk; `glyph_crush` and `glyph_smelt` do not |
| Logistics | Starbuncles (`ars_nouveau:starbuncle_charm`), `starbunclemania:fluid_jar`, `ars_nouveau:storage_lectern` + `repository`, `ars_additions:warp_index`, `ars_nouveau:glyph_ender_inventory` | Competes with belts, funnels and Create storage; the Warp Index is remote storage access, not personal teleport |
| Free rotation | `ars_creo:starbuncle_wheel`, `ars_technica:source_motor` | Source -> SU skips steam engines |
| Mob drops without killing | `ars_nouveau:drygmy_charm` + `mob_jar`; `ars_additions:source_spawner`; `ars_nouveau:ritual_disintegration` | Blaze rods, ender pearls, wither skulls without the adventure trip once one mob is jarred |
| Farming | `ars_nouveau:ritual_harvest`, `ritual_fertility`, `ritual_overgrowth`, `whirlisprig_charm`, `ars_elemental:ritual_pollination` | Competes with MineColonies farmers and Create harvesters |
| Land and weather | `ars_nouveau:ritual_conjure_island_plains`, `ritual_conjure_island_desert`, `ritual_cloudshaping`, `ritual_sunrise`, `ritual_moonfall` | Cosmetic mostly |
| Combat | `ars_nouveau:glyph_summon_vex`, `glyph_summon_undead`, `glyph_summon_wolves`, turrets, `ars_elemental:necrotic_focus`, Ars Zero staves, `ars_elemental:glyph_nullify_defense` | Bosses become easy; owner dislikes hard combat, so this may be welcome |
| Enchanting | `create_enchantment_industry:brass_bookshelf` (`multipleBrassBookshelfMaxEterna = 100`), `create_enchantment_industry:infuser`, `blaze_enchanter` | Skips the dimension-gated shelf ladder (same hole as `atm10.md §6.2`) |

### 3.5 Recommendation

**Option C.** One Magic chapter with 8 rows (M1-M8), each quest tagged with the path it serves:

- `path=tech`: source generation and transport, Ars Technica, Ars Creo, Starbunclemania logistics, turrets,
  CEI machines.
- `path=settlement`: familiars and creatures with homes, farm rituals, Storage Lectern, Apothic shelves and the
  library, magebloom, decorative blocks, potions.
- `path=adventure`: Wilden, Chimera, Lich and Necropolis, combat glyphs, foci, armor upgrades, books.

Lock the travel and skip items by Age (section 5), not by path.

**Strongest counter-argument:** magic is the second-largest content block in the pack (about 1170 items, 212
glyphs) and some players want to "be the mage". Under option C their points are split across three bars and
they never own a bar, so magic feels like a side hobby. If the playtest shows that, switch to option A with the
rule in 3.3. The quest tags are the only thing to change (`path=magic`), so C does not block A later.

---

## 4. Quest candidates per tier

Task syntax as in `docs/building-ages.md`. "item" = have or craft the item. Glyph items are
`<mod>:glyph_<name>` except `ars_nouveau:reset`, `ars_nouveau:rewind`, `ars_nouveau:wololo` and the Ars Zero glyphs
(`ars_zero:push_effect` and similar). Points: 10 small, 20 normal, 40 big group goal. The last column is the path
under option C.

### M1 Spark (Age 1)

| Title idea | Task | Pts | How to | Path |
|---|---|---|---|---|
| Start here: a book of spells | item `ars_nouveau:novice_spell_book` | 20 | Book + iron shovel, pickaxe, axe, sword | adventure |
| Worn pages | item `ars_nouveau:worn_notebook` | 10 | Lapis + book; it is the in-game guide | settlement |
| Imbued | advancement `ars_nouveau:imbuement_chamber` | 20 | Archwood planks + gold ingots; put an amethyst shard in it | tech |
| First gems | item `ars_nouveau:source_gem` x16 | 20 | Imbue amethyst shards or lapis | tech |
| Not a fluid | item `ars_nouveau:source_jar` | 10 | Archwood slabs + glass | tech |
| Burning for source | item `ars_nouveau:volcanic_sourcelink` | 20 | Gold + source gems + lava bucket; feed it logs or coal | tech |
| Scribe | item `ars_nouveau:scribes_table` | 10 | Archwood slabs, gold nuggets, archwood logs | settlement |
| A real spell | item `ars_nouveau:glyph_pickup` | 10 | Two hoppers at the Scribe's Table; most other T1 glyphs need an M2 essence | settlement |
| Light the way | item `ars_nouveau:glyph_light` | 10 | Lantern + torch | settlement |
| Sourceberries | item `ars_nouveau:sourceberry_bush` x8 | 10 | Taiga or archwood forest | settlement |

### M2 Source (Age 1-2)

| Title idea | Task | Pts | How to | Path |
|---|---|---|---|---|
| Magic mod mechanic | advancement `ars_nouveau:enchanting_apparatus` | 20 | Sourcestone, gold, diamond; Arcane Core below, pedestals around | tech |
| Five essences | item `ars_nouveau:earth_essence`, `fire_essence`, `water_essence`, `manipulation_essence`, `abjuration_essence` | 20 | Source gem + 3 items in the Imbuement Chamber | tech |
| Night hunt | kill `ars_nouveau:wilden_stalker` x3 | 20 | Stalker dens in forests, at night | adventure |
| Wings and horns | item `ars_nouveau:air_essence` + `ars_nouveau:conjuration_essence` | 20 | Wilden wing, horn needed | adventure |
| The cutest hopper | advancement `ars_nouveau:starby_charm` | 20 | Hold a gold nugget near a wild Starbuncle, then apparatus with 4 gold | tech |
| Free the inner child | advancement `ars_nouveau:wixie_charm` | 20 | Cast Dispel on a witch at half health | settlement |
| Garden sprite | item `ars_nouveau:whirlisprig_charm` | 20 | Befriend a Whirlisprig in a forest | settlement |
| Magebloom farm | item `ars_nouveau:magebloom_fiber` x32 | 20 | Seeds + 4 source gems at the apparatus, plant, harvest | settlement |
| Dressed for magic | item `ars_nouveau:arcanist_robes` | 10 | Iron chestplate + 4 magebloom fiber at the apparatus | adventure |
| A librarian's shelves | advancement `apothic_enchanting:30ench` | 20 | Apothic bookshelves around the table, 30 eterna | settlement |
| Brazen | advancement `ars_nouveau:ritual_brazier` | 20 | Arcane pedestal + source block + gold | settlement |
| This seems familiar | advancement `ars_nouveau:familiar` | 20 | Ritual of Binding near a Starbuncle, Wixie or Whirlisprig | settlement |

### M3 Nether Mage (Age 2-3)

| Title idea | Task | Pts | How to | Path |
|---|---|---|---|---|
| Mage's spell book | item `ars_nouveau:apprentice_spell_book` | 40 | Novice book + obsidian + 3 diamonds + 2 quartz blocks + 2 blaze rods | adventure |
| Armor, upgraded | item `ars_nouveau:battlemage_robes` | 20 | Diamond chestplate + 4 magebloom fiber; then upgrade 1 (2 blaze rods, 2500 source) at the Alteration Table [upgrade check unverified as a task] | adventure |
| The chaos of hell | advancement `apothic_enchanting:hellshelf` | 20 | Nether bricks, blaze rod, bookshelf, potion | settlement |
| Stackable potions | advancement `ars_nouveau:potion_flask` | 10 | Glass bottle + abjuration essence + source and gold blocks | settlement |
| Potion source | item `ars_nouveau:alchemical_sourcelink` | 20 | Brewing stand in the middle; feed it potions | tech |
| It's a magic mod, I swear | advancement `ars_nouveau:basic_spell_turret` | 20 | Basic turret; then `ars_nouveau:spell_turret` with blaze rods | tech |
| The way of fire | advancement `ars_nouveau:lesser_fire_focus` | 20 | Amethyst shard + fire essences + gold in the Imbuement Chamber | adventure |
| Anima | item `sauce:anima_essence` | 20 | Source gem + wither skeleton skull + bone meal + golden apple | adventure |
| Smelt on the go | item `ars_nouveau:glyph_smelt` | 10 | Fire essence + 4 blast furnaces + blaze rod | tech |
| Grow | item `ars_nouveau:glyph_grow` | 10 | Earth essence + bone blocks + seeds | settlement |

### M4 Technomancy (Age 3-4)

| Title idea | Task | Pts | How to | Path |
|---|---|---|---|---|
| Beyond atomic clocks | advancement `ars_nouveau:calibrated_precision_mechanism` | 20 | Precision mechanism + amethyst at the apparatus | tech |
| Turning the spell | advancement `ars_nouveau:source_motor` | 40 | Source Motor: feed source, get rotation | tech |
| Starbuncle wheel | item `ars_creo:starbuncle_wheel` | 20 | Starbuncle charm + water wheel | tech |
| Magic press | item `ars_technica:glyph_press` | 20 | Manipulation essence + mechanical press | tech |
| A source sprinkler | advancement `ars_nouveau:fluid_sourcelink` | 20 | Turn lava, milk or Create chocolate into source | tech |
| Fluid transport | advancement `ars_nouveau:star_bucket` | 10 | Fluid jar + 4 gold nuggets; give it to a Starbuncle | tech |
| Wixie mixie | advancement `ars_nouveau:wixie_mixer` | 20 | A Wixie cauldron that mixes | settlement |
| Storage lectern | item `ars_nouveau:storage_lectern` | 20 | Lectern + 4 chests at the apparatus; Bookwyrms link it | settlement |
| Blaze enchanting | item `create_enchantment_industry:blaze_enchanter` | 20 | Smithing upgrade of a blaze burner | tech |
| Mastering the inferno | advancement `apothic_enchanting:upgrade_hellshelf` | 20 | Infuse a hellshelf at 45 eterna | settlement |
| Sleeping in the cold below | advancement `apothic_enchanting:upgrade_seashelf` | 20 | Infuse a seashelf | settlement |

### M5 Wilden Hunt (Age 5)

| Title idea | Task | Pts | How to | Path |
|---|---|---|---|---|
| Den raid | structure `#ars_nouveau:wilden_den` | 10 | Forest or cold biome | adventure |
| Three trophies | item `ars_nouveau:wilden_spike` + `wilden_horn` + `wilden_wing` | 20 | Defender (cold), Hunter, Stalker | adventure |
| Summon the Chimera | kill `ars_nouveau:wilden_boss` | 40 | Ritual of Summon Wilden augmented with spike, horn and wing; it breaks blocks around the brazier | adventure |
| Tribute | advancement `ars_nouveau:wilden_tribute` | 20 | Chimera drop | adventure |
| Elemental maestro | advancement `ars_nouveau:mark_of_mastery` | 20 | Tribute + 4 element essences in the Imbuement Chamber | adventure |
| Major focus | advancement `ars_nouveau:air_focus` (or earth/fire/water) | 20 | Lesser focus + Mark of Mastery at the apparatus | adventure |
| Summoning focus | advancement `ars_nouveau:summon_focus` | 20 | Wilden parts + tribute + source block | adventure |
| Delving into darkness | advancement `apothic_enchanting:deepshelf` | 20 | Dormant deepshelf infused at 60 eterna (Ancient City deepslate) | settlement |
| Protective charms | item `ars_additions:fire_resistance_charm` | 10 | Glass bottle + magma cream, lava, flint and steel | settlement |
| Necropolis | structure `ars_zero:necropolis` | 20 | Ars Zero dungeon in the Blight Forest [biome placement unverified] | adventure |

### M6 Archmage (Age 6-7)

| Title idea | Task | Pts | How to | Path |
|---|---|---|---|---|
| Archmage | advancement `ars_nouveau:archmage_spell_book` | 40 | Mage book + nether star + Wilden Tribute + totem + pearls + emeralds | adventure |
| Lich slayer | kill `ars_zero:lich` | 40 | Bottom of the Necropolis | adventure |
| A staff of your own | item tag `#ars_zero:lich_staves` [tag task unverified in FTB Quests; else item `ars_zero:staff_lakes`] | 20 | Lich drop | adventure |
| Wall of force | item `ars_nouveau:glyph_wall` | 20 | Manipulation essence + dragon's breath + diamond block + blaze rods (needs End; or move to M7) | adventure |
| Summon vex | item `ars_nouveau:glyph_summon_vex` | 20 | Conjuration essence + totem | adventure |
| Dual school | item `ars_elemancy:lava_focus` (or any dual focus) | 20 | Fire focus + earth focus + lava essence | adventure |
| Psion's circlet | item `ars_zero:spellcasting_circlet` | 20 | Dull circlet book-upgrade | adventure |
| Multiphase turret | item `ars_zero:multiphase_spell_turret` | 20 | Basic turret + phased orb | tech |
| Arcane permanence | item `ars_additions:ritual_chunk_loading` | 20 | Blue archwood log + nether star + source gem + earth essence | tech |
| Spellweave | item `ars_nouveau:blank_thread` then Spellweave via the apparatus | 10 | Spellweave I-II costs 10000-20000 source | settlement |
| Enchantments from the depths | advancement `apothic_enchanting:80ench` | 20 | 80 eterna | settlement |

### M7 Ender (Age 8, together with `age_end`)

| Title idea | Task | Pts | How to | Path |
|---|---|---|---|---|
| Upgrade 2 | item `minecraft:chorus_fruit` x16 [armor upgrade cannot be checked by id; use a hand-in] | 20 | Armor upgrade 2: 2 pearls + chorus fruit + 5000 source | adventure |
| Dragon-slaying enchanter | advancement `apothic_enchanting:endshelf` | 20 | End stone bricks, infused breath, pearl | settlement |
| Warped | advancement `ars_nouveau:warp_scroll` | 10 | Lapis + parchment + source gems | adventure |
| Thinking with portals | advancement `ars_nouveau:create_portal` | 40 | Sourcestone frame + full source jar + thrown warp scroll | tech |
| Ender source jar | item `ars_additions:ender_source_jar` | 20 | Source jar + 4 pearls + 4 popped chorus | tech |
| Gliding | item `ars_nouveau:glyph_glide` | 20 | Air essence + elytra + 3 diamonds | adventure |
| Ritual of flight | item `ars_nouveau:ritual_flight` | 20 | Purple archwood log + 3 wilden wings + 2 diamonds + pearl | adventure |
| Planarium | item `ars_nouveau:planarium` | 20 | Mob jar + stabilized warp scroll + conjuration essence + diamond | settlement |
| Ancient gateway | advancement `ars_additions:create_ruined_portal` | 20 | Throw an Explorer's Warp Scroll into a ruined warp portal | adventure |

### M8 Mastery (Age 9-10)

| Title idea | Task | Pts | How to | Path |
|---|---|---|---|---|
| Focus of Elemancy | item `ars_elemancy:elemancer_focus` | 40 | Two dual foci + elemancer shard | adventure |
| Draconic enchanting | advancement `apothic_enchanting:100ench` | 40 | 100 eterna | settlement |
| The final bookshelf | advancement `apothic_enchanting:upgrade_endshelf` | 20 | Draconic or pearl endshelf | settlement |
| Ender library | item `apothic_enchanting:ender_library` | 20 | Infuse a library at 100 eterna | settlement |
| Warp Nexus | item `ars_additions:warp_nexus` | 20 | Found in Nexus Towers (`ars_additions:nexus_tower`); no recipe | adventure |
| Stabilized warp index | item `ars_additions:stabilized_warp_index` | 20 | Warp index + netherite + nether star + ender chest | tech |
| Homing | item `ars_elemental:glyph_homing_projectile` | 10 | Nether star + manipulation essence + dowsing rod + ender eye | adventure |
| Pinnacle | advancement `apotheosis:progression/pinnacle` | 40 | Ender Dragon + Epic set; only if world tiers are Age-driven (`atm10.md §4.3`) | adventure |
| Elemancer armor | item `ars_elemancy:elemancer_robes` | 20 | Elemancer shard upgrades | adventure |

About 80 quests in total. Rows M1-M4 are about half and need no boss.

---

## 5. Lock candidates

### 5.1 Already in `age_end.json`

`ars_nouveau:ritual_flight`, `glyph_glide`, `belt_of_levitation`, `ritual_warping`, `warp_scroll`,
`stable_warp_scroll`; `ars_additions:glyph_recall`, `nexus_warp_scroll`, `exploration_warp_scroll`,
`warp_index`, `stabilized_warp_index`, `warp_nexus`. Note: the two Warp Indexes give remote **storage**
access, not personal teleport. Keep them late, but they belong with logistics, not flight.

### 5.2 Missing: flight, glide, levitation

| Id | What it does | Suggested Age |
|---|---|---|
| `ars_nouveau:jump_ring` | Ring of Jumping: unlimited air jumps for 30 mana each (`CFG: jumpRingCost = 30`) = climbing flight | End (`age_end`) |
| `ars_nouveau:thread_gliding` | Armor thread with elytra gliding (`gated-adventure-and-stages.md` lists it) | End |
| `ars_zero:staff_aetherwalk` | "Walk on air: conjures phantom blocks underfoot" (Lich drop) | End |
| `ars_zero:zero_gravity_effect` | Glyph "Remove Gravity" on self + Leap = floating | End, or Archmage |
| `ars_elemental:lesser_air_focus`, `ars_elemental:air_focus`, `not_enough_glyphs:thread_air_focus` | With an air focus, Launch + Extend Time applies **Levitation** (`JAR: ars_elemental lang ars_elemental.page2.air_focus`) | Archmage (M6) |
| `ars_elemancy:cinder_focus`, `silt_focus`, `tempest_focus`, `elemancer_focus` | Built from the air focus; same Launch behaviour [unverified]. `ars_elemancy:vapor_focus` has the same help text but no air in its recipe [unverified] | M6-M8 |
| `ars_nouveau:glyph_leap` | Launch in look direction; spammable | Mid (Age 4) |
| `ars_nouveau:glyph_launch` | Straight up; "scaling mountains" | Mid (Age 4) |
| `ars_nouveau:glyph_slowfall` | Slow fall; with Leap = gliding | Mid (Age 4) |
| `ars_nouveau:caster_tome` | Dungeon-loot tomes include "Takeoff!" (Launch + Glide), "Warp Impact" and "Rift's Blink Strike" (Blink), "Vault" (Launch) | Lock until Archmage, or set `spawnTomes = false` in `ars_nouveau-common.toml` |
| `starbunclemania:star_saddle` | Rideable Starbuncle (ground mount, "WIP") | Optional, Age 3 |
| `ars_elemental:air_upstream` | Elevator that gives Levitation inside its column | Leave open: local, needs source |
| Apotheosis affix `apotheosis:armor/attribute/winged` | Chestplate affix, attribute `apothic_attributes:elytra_flight` = elytra flight without elytra (Epic/Mythic) | End. Effect-stripping does not catch it |
| Apotheosis affix `apotheosis:armor/attribute/unbound` | Chestplate affix, attribute `neoforge:creative_flight` (Mythic, Pinnacle tier) | End |
| Potions `apothic_attributes:flying`, `long_flying`, `extra_long_flying` (`JAR: brewing_mixes`) | Brewed from levitation + popped chorus (End), but also in `apotheosis:chests/chest_valuable` and the treasure goblin loot | Covered by stripping `apothic_attributes:flying` |
| `apotheosis:potion_charm` | Permanent potion; `apotheosis:potion_charm_blacklist` is **empty** | Add the flying potions to that potion tag (ATM10A did, `atm10-aeronautics.md §4`) |
| `create_enchantment_industry:brass_affix_template`, `crystal_affix_template`, `apotheotic_affix_template`, `affix_augmentor`, `blaze_composer` | Can move affixes between items, incl. the two flight affixes [unverified for these two] | Age 6+ |

### 5.3 Missing: teleport and warp

| Id | What it does | Suggested Age |
|---|---|---|
| `ars_nouveau:glyph_blink` | Teleport; base 8 blocks, +3 per Amplify (`CFG: glyph_blink.toml`); with a warp scroll in offhand warps entities | Archmage (it is T3 anyway, but loot and tomes can give it) |
| `ars_controle:scroll_holder` | Warp Scroll Holder opens and closes warp portals | End |
| `ars_controle:warping_spell_prism` | Sends any spell to a bound location, cross-dimension; with Blink it can move the caster [unverified] | End |
| `ars_nouveau:planarium` | Enter a personal pocket dimension (dimension type `ars_nouveau:jar`; levels are created per Planarium, so none in `REG: dimensions.txt`) | End |
| `ars_additions:glyph_mark` | Partner of Recall (already locked) | End |
| `ars_additions:unstable_reliquary` | Stores the Mark/Recall target | End |
| `ars_zero:staff_switcheroo` | "Conjure a voxel and move it to where you want to be" [behaviour unverified] | End |
| `ars_nouveau:enchanters_mirror` | Not a teleport (spell on self); no lock | - |
| `ars_nouveau:relay_warp`, `ars_elemental:air_relay` | Move **source**, not players; recipe needs popped chorus anyway | No lock |
| `not_enough_glyphs:glyph_contingency_blink` | Only triggers after a teleport | No lock |
| `ars_creo` contraption portals | Warp portals can travel on Create contraptions (`JAR: PortalBehavior.class`) [unverified] | Covered if scrolls are locked |

Config fact: `enableWarpPortals = true` (`CFG: ars_nouveau-server.toml`). A portal needs a warp scroll **thrown**
into a sourcestone frame. History Stages blocks "use"; a thrown item may not count as use. **Test this** with a
looted scroll; if it fails, set `enableWarpPortals = false` until the End Age, or remove scrolls from loot with
LootJS (`adventure-1211.md §7` item 8). Warp scrolls also drop from the Lich (`JAR: ars_zero loot_table/entities/lich.json`).

### 5.4 Missing: other skips

| Id | Why | Suggested Age |
|---|---|---|
| `create_enchantment_industry:brass_bookshelf` | `multipleBrassBookshelfMaxEterna = 100` (`CFG:`): Create shelves reach 100 eterna and skip the Nether/Deep Dark/End shelf ladder | Age 6+, or lower that value to 45 |
| `create_enchantment_industry:infuser` | Same hole as ATM10 (`atm10.md §6.2`, `§8` item 3) | Age 6+ |
| `ars_nouveau:drygmy_charm`, `ars_nouveau:mob_jar` | Mob drops without killing; jarred blazes or endermen | Age 3-4 (after the player has reached the mob) |
| `ars_additions:source_spawner` | Mob spawner from source | Age 6+ |
| `ars_nouveau:ritual_scrying`, `ars_additions:ritual_locate_structure` | Ore and structure finding | Age 3+ |
| `ars_nouveau:ritual_burrowing` | Shafts to bedrock | Age 3+ |
| `ars_nouveau:glyph_ender_inventory` | Ender chest from anywhere | Age 4+ |
| `ars_technica:source_motor`, `ars_creo:starbuncle_wheel` | SU from source or a Starbuncle | Age 3-4, after steam engines |

### 5.5 Effects to strip until `age_end`

Current list: `ars_nouveau:flight`, `ars_nouveau:glide`, `apothic_attributes:flying` (all in `REG: effects.txt`).

- **Add** `ars_zero:zero_gravity` (Remove Gravity on a player). It has combat use on mobs, so strip only from
  players, which the script already does.
- **Do not add** `minecraft:levitation`: shulkers and the Slipstream elevator use it. Lock the air foci instead
  (5.2).
- **Attributes, not effects:** `apothic_attributes:elytra_flight` and `neoforge:creative_flight` from the two
  affixes. Either override both affix files in our datapack with zero weight until the End, or extend the
  once-a-second check: if the stage is closed and the player is fall-flying without an elytra, stop it. Note the
  ATM10 bug where players kept creative flight (`atm10.md §5.1`, fix
  `/attribute <player> neoforge:creative_flight base set 0.0`).
- Out of scope but seen in `REG:`: `enderscape:low_gravity`.

### 5.6 Safety net

A known glyph cannot be locked by History Stages. Use the KubeJS cancel on
`com.hollingsworth.arsnouveau.api.event.SpellCastEvent` for spells containing locked glyphs
(`gated-adventure-and-stages.md`, Ars Nouveau). Each glyph TOML also has `enabled`, `glyph_tier` and
`invalid_combos`, good for permanent changes only (`atm10.md §5.1`).

---

## 6. Donation candidates (about 6 active players)

| Tier | Item | Amount |
|---|---|---|
| M1 | `ars_nouveau:source_gem` | 32 |
| M1 | `ars_nouveau:sourceberry_bush` (Sourceberries) | 32 |
| M2 | `ars_nouveau:magebloom_fiber` | 32 |
| M2 | `ars_nouveau:earth_essence` | 8 |
| M3 | `ars_nouveau:source_gem_block` | 16 |
| M3 | `ars_nouveau:fire_essence` | 12 |
| M4 | `ars_technica:calibrated_precision_mechanism` | 8 |
| M4 | `ars_nouveau:manipulation_essence` | 16 |
| M5 | `ars_nouveau:wilden_horn` / `wilden_spike` / `wilden_wing` | 12 each |
| M5 | `ars_nouveau:wilden_tribute` | 2 |
| M6 | `sauce:anima_essence` | 16 |
| M6 | `ars_elemental:mark_of_mastery` | 2 |
| M7 | `apothic_enchanting:infused_breath` | 16 |
| M7 | `ars_nouveau:air_essence` | 24 |
| M8 | `ars_elemancy:elemancer_essence` (Elemancer Shard) | 8 |
| M8 | `ars_nouveau:source_gem_block` | 64 |

Mix them with one tech and one settlement item per Age, as the design asks.

---

## 7. Risks and open questions

1. **Thrown warp scrolls** may bypass the "use" lock (5.3). Test before trusting the lock.
2. **Flight by attribute** (Apotheosis `winged`, `unbound`) is not caught by effect-stripping (5.5).
3. **Caster tomes** in dungeon loot carry Blink and Glide without the glyph; History Stages cannot tell tomes
   apart (one item id). Decide: lock `ars_nouveau:caster_tome` until M6, or `spawnTomes = false`.
4. **Glyphs from loot:** the Necropolis chests contain `ars_nouveau:glyph_launch` and `glyph_gravity`
   (`JAR: ars_zero loot_table/chests/necropolis_large.json`); Ars Nouveau also injects loot into vanilla
   dungeon and temple chests (`JAR: loot_modifiers/dungeon_loot.json`). An item lock with `pickup`/`loot` keeps
   them, so they cannot be learned until the Age.
5. **IDAS Archmage's Tower** can drop `ars_nouveau:ritual_flight` (`adventure-1211.md §5`); the item lock
   covers it.
6. **Combat gate for Archmage:** needs Chimera and Wither. The owner dislikes heavy combat; keep M6+ optional
   for points, never a hard requirement of a non-adventure Age.
7. **Apotheosis world tier caps eterna** (Haven 30, Frontier 45, Ascent 60, Summit 75, Pinnacle 100,
   `atm10.md §4.3`). If world tiers are driven by Age, the enchanting quests per tier must match those caps.
   `Enable Manual World Tier Changes = true` today (`CFG: apotheosis/apotheosis.cfg`).
8. **Wilden Chimera breaks blocks** (`destructiveDiveBomb = true`). Players will summon it near bases. Consider
   setting it to false, or say so in the quest.
9. **Drygmy jars** can farm blaze rods or pearls once one mob is caught: decide whether that is a skip.
10. **Not checked in game:** whether History Stages locks apply to glyph items in the Scribe's Table, to
    Wixie and Starbuncle crafting, and to deployers using locked items (`docs/building-ages.md` lists the last
    as untested).
11. Whether glyph TOML and `apotheosis.cfg` changes reload without a restart (`atm10.md §8`, "Not answered").
12. Productive Bees magic combs use data components; check how FTB Quests matches them before using them in tasks.
