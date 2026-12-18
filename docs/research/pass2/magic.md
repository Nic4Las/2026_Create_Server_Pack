# Magic path, second pass: review and proposals

Scope: the 77 magic quests in `tools/quests/spec/quests/magic.json` and the magic donations in `spec/ages.json`.
Method: scripts over the jars in `build/test-server/mods`, the configs in `build/test-server/config`, mod source code of the same versions, and the real quest files of other packs.
**Nothing here was tested in a running game.** Points that need a test are marked `[in-game test]`. Inference is marked `[unverified]`.

## Sources

| Pack | Version | Files read | Where |
|---|---|---|---|
| All the Mods 10 | GitHub `main`, commit `11a4fa6` | `ars_nouveau` (130 quests), `apothic_enchanting` (59) | github.com/AllTheMods/ATM-10 |
| FTB Evolution | 1.50.0 | `ars_nouveau` (57, 17 of them optional) | FTB pack API, pack 125: `https://api.feed-the-beast.com/v1/modpacks/public/modpack/125/<version>` |
| Mastering Magic | 15.0.0 (1.20.1) | `ars_nouveau` (98), `apotheosis` (197) | https://modrinth.com/modpack/mastering-magic |
| FTB Skies 2 Aeronautics (extra) | 1.18.1 | `ars_nouveau` (63) | FTB pack API |
| Enigmatica 10 (extra) | commit `9c3497f` | `ars_nouveau` (29) | github.com/EnigmaticaModpacks |
| Enigmatica 9 (extra) | commit `b633d20` | `ars_nouveau` (65), expert chapter (64, counted only) | github.com/EnigmaticaModpacks |

Mod source read: Ars Nouveau 5.14.0 (`main`), Apothic Enchanting 1.6.4, Apotheosis 8.9.0, Starbunclemania, Ars Controle. The Ars Additions and Ars Elemental sources are slightly newer than our jars, so code findings from them carry that small risk.

Jar names below: `Apotheosis` = `Apotheosis-1.21.1-8.9.0.jar`, `ApothEnch` = `ApothicEnchanting-1.21.1-1.6.4`, `ArsAdd` = Ars Additions 21.3.0, `ArsN` = Ars Nouveau 5.14.0.

## Must fix

| # | Quest key | Problem | Evidence | Exact fix |
|---|---|---|---|---|
| 1 | `infused_hellshelf`, `seashelves`, `sixty`, `library` (through `sixty`), `deepshelf`, `eighty`, `endshelf`, `hundred`, `ender_library` | **The Apotheosis world tier caps the player's Eterna.** Haven 30, Frontier 45, Ascent 60, Summit 75, Pinnacle 100. Frontier needs a full set of affix gear. Ascent needs an Apothic invader kill, Summit the Wither, Pinnacle the Ender Dragon. Players must also switch tier by hand. So `sixty` (Age 4, required) needs a boss. `eighty` (Age 7, required) needs the dragon, but the End opens in Age 8: a hard deadlock. | Apotheosis `data/apotheosis/tier_augments/{haven,frontier,ascent,summit}/max_eterna.json` (-70, -55, -40, -25 on base 100). `EnchantmentTableStats.eterna(Player)` takes the smaller of table and attribute. `ApothEnchantmentMenu` uses it for levels and infusions. | Override the four files, see [Datapack change A](#a-remove-the-eterna-cap). Our shelf locks then do the gating. `[in-game test]` |
| 2 | `eighty` | The how-to is impossible. Deepshelves stop at 70 Eterna, Echoing and Soul-Touched Deepshelves at 75. Only Sculkshelves reach 80, and they need a Warden Tendril. Endshelves need Infused Breath, which itself needs 80. | ApothEnch `data/apothic_enchanting/enchanting_stats/*.json`, recipes `echoing_sculkshelf`, `soul_touched_sculkshelf`, `infusion/infused_breath` | Replace it in Age 7 with `magic.two_dials` (JSON below). Move `eighty` to `age: 8`, `optional: true`, `points: 20`, remove `size`. New how-to: "Deepshelves stop at 75 Eterna. Add Echoing or Soul-Touched Sculkshelves, which need a Warden Tendril, until the table offers level 80." |
| 3 | `permanence` | The tablet cannot be crafted. Its recipe is switched off by config. | ArsAdd recipe `ars_additions:ritual/ritual_chunk_loading`, condition `ars_additions:config` `ritual_enabled`; `config/ars_additions-common.toml` `[chunkloading] ritual_enabled = false` | Delete the quest and its line in the Age 7 text of `ages.json` (less server load). Or ship the config with `true`. |
| 4 | `wilden_tribute` | The how-to leaves out the key step. The plain tablet only summons random Wilden. | ArsN `RitualWildenSummoning` guide text | Add: "Throw a Wilden Horn, a Wilden Spike and a Wilden Wing into the brazier before you start it. Without them only normal Wilden come." |
| 5 | `amethyst_golem` | The ritual does not give a charm. It uses up the Budding Amethyst and spawns a golem. | ArsN `RitualAwakening`, `AmethystGolem.onDispel` | How-to: "The ritual turns the Budding Amethyst into a golem. Cast Dispel on the golem: it drops its charm." Add dep `magic.wixie` (it teaches Dispel). |
| 6 | `red_reading_room` | 4 Hellshelves are one too few for the next infusion (45 Eterna, 30 Quanta). 15 bookshelves give 30 and each Hellshelf 3, so the table needs 5, plus 1 to infuse. | ApothEnch shelf stats and `infusion/infused_hellshelf` | `count` 4 to 6; goal "collect 6 Hellshelves ...". Two ghast tears brew enough potions. |
| 7 | `hellshelf`, `red_reading_room` | Ghast tears have no easy route without combat. Only ghasts, some Nether and End chests, and Productive Bees that need a tear first. | Loot scan of all jars | Add ghast tears to piglin bartering, see [LootJS change C](#c-loot). |
| 8 | Flight leak, no quest | Chestplates can roll elytra flight or creative flight long before Age 9. `shared_ages.js` strips effects, not attributes. | Apotheosis `data/apotheosis/affixes/armor/attribute/winged.json` (epic and mythic, weight 25) and `unbound.json` (mythic, Pinnacle) | [Datapack change B](#b-remove-the-flight-affixes) |
| 9 | Teleport leak, no quest | Every ruined warp portal chest holds an Explorer's Warp Scroll. Thrown into a ruined portal frame it opens a portal. The scroll finds its target by itself in the inventory, so no locked "use" is needed, and History Stages has no handler for thrown items. | ArsAdd `loot_table/chests/ruined_portal.json`; `ExplorationWarpScroll.onEntityItemUpdate` and `inventoryTick` | [LootJS change C](#c-loot). `[in-game test]` |

## Should fix

| Quest key | Problem | Change |
|---|---|---|
| `dual_focus` | "this takes two Wilden Tributes" is wrong. One Tribute gives **5** Marks of Mastery. | "Both major foci need a Mark of Mastery. One Wilden Tribute makes 5 Marks." |
| `hundred` | Endshelves and Pearl Endshelves stop at 90. | "Endshelves stop at 90 Eterna. Add Draconic Endshelves or Brass Bookshelves for the last step." |
| `mastery` | The Focus of Fire upgrade also costs 5000 source. | Say "and 5000 source (half a Source Jar)". |
| `apparatus` | The recipe needs a diamond. | Name the diamond. |
| `familiar` | The tablet's ingredients are missing. | Add: "Tablet of Binding: purple Archwood log, Blank Parchment, ender pearl and 3 Source Gems. The creature must be within 5 blocks of the brazier, you within 8." |
| `hellshelf` | Only the plain Potion of Regeneration fits, not the long or strong one. | Add: "the normal one, not extended or strengthened". One tear brews 3. |
| `seashelves` | Pufferfish can be hard to find. | Add: "any fish and 4 bamboo also make a pufferfish". The lapis hint is right (`create:haunting/lapis_recycling`, 75%). |
| `sixty` | The enchanting player needs 60 levels. Players do not know how many shelves. | Add: "15 bookshelves, 5 Hellshelves or Seashelves and 3 infused ones are enough. The player needs 60 levels." |
| `firenando` | In the game it is called Flarecannon, not Firenando. | Use "Flarecannon Charm" and "Flarecannon familiar". Mention the old name once. |
| `portal` | Source cost and distance are missing. | Add: "needs 9000 source in jars within 10 blocks. Stand within 4 blocks." |
| `planarium` | Players may get stuck. | Add: "To leave, break a wall of the jar from inside." |
| `drygmy` | Any Wilden drop works (tag `ars_nouveau:wilden_drop`). | Say "any Wilden drop". |
| `starbuncle` | Not limited to forests. | "They live almost everywhere in the Overworld." |
| `ritual_circle` | No deps, so it can appear before the brazier quest. | Add dep `magic.familiar`. |

**Checked and fine:** recipes of all other quest items match the how-to texts. No task item is locked later than its quest. All nine magic donations can be made in the Age before. Chorus items in Age 8 need only the outer End. `30ench` works in Haven. `wixie_cook` fires on a furnace or a Cooking Pot. The advancement `ars_nouveau:runic_spanner` points to an item we do not have: never use it.

**Note on the new checker:** `tools/quests/deadlock.py` (work in progress by someone else) calls `source_works` a hard deadlock because of wheat. That is a false alarm: wheat grows from grass seeds.

## Flight and teleport leaks

| Item | Leak before Age 9? | Change |
|---|---|---|
| Affixes `winged`, `unbound` | Yes | Must fix 8 |
| Explorer's Warp Scroll, thrown | Yes, by source code | Must fix 9 |
| Explorer's Warp Scroll with Blink | Possible from Age 6: `EffectBlinkMixin` reads it from the off hand | Solved by the same loot change |
| Normal Warp Scroll | No. It must be recorded with a locked use first. Ars Zero lich and necromancer drop it. | None |
| Warp Nexus already standing in Nexus Towers | Possible. It generates often, see below. | `[in-game test]`; if it works, lock the block `ars_additions:warp_nexus` until Age 10 |
| `ars_nouveau:glyph_exchange` | Small: swaps caster and target | Lock to Age 6 with Blink, or accept |
| `ars_elemancy:vapor_focus` | No, its essence is locked to Age 6 | Lock to 6 for consistency |
| `ars_additions:void_protection_charm` | No, it needs a Stable Warp Scroll | Lock to 9 for consistency |
| Flying and gliding potions | No, effects are stripped | None |

## Comparison tables

Counts are quests with at least one matching task, counted by script. One quest can count in several rows. Tasks behind item filters are missed, so treat other packs' numbers as a minimum. MM = Mastering Magic, Evo = FTB Evolution.

| Sub-topic | ATM10 | Evo | MM | Ours | What they teach, in order | Verdict |
|---|---|---|---|---|---|---|
| First book and spells | 5 | 4 | 6 | 4 | Evo: book, first spell, archwood, Scribe's Table, sourceberries | Enough; sourceberries missing |
| Sourcelinks | 5 | 5 | 5 | 3 | All five, one quest each | **Thin**: Vitalic and Mycelial missing |
| Source storage and relays | 1 | 6 | 6 | 6 | Evo: jar, then every relay type | **Thin**: our 6 are mostly jars; only the Warp Relay is taught |
| Imbuement, Apparatus, essences | 3 | 3 | 10 | 4 | Chamber, Apparatus, essences | Enough |
| Glyph tiers and books | 69 | 3 | 79 | 9 | ATM10: one hub per tier, one quest per glyph. Evo: a few useful glyphs per tier | **Thin**: Harvest, Item Pickup, Grow missing. One quest per glyph is too many for us |
| Familiars | 1 | 0 | 1 | 2 | Binding ritual | Enough |
| Rituals | 14 | 3 | 23 | 4 | One quest per tablet | **Thin**: Containment and farm rituals missing |
| Creatures and charms | 5 | 7 | 6 | 11 | Starbuncle, Drygmy, Wixie, Whirlisprig | Enough, but **Whirlisprig is missing** |
| Turrets, prisms, wand, scrolls | 1 | 3 | 13 | 6 | Turrets, wand | Enough; prism use is thin |
| Armor, threads | 0 | 4 | 4 | 1 | Evo: armor sets, Alteration Table, threads | **Missing**: threads and Alteration Table |
| Curios and gear | 10 | 7 | 14 | 8 | Rings, belts, amulets, bow, sword, shield | Thin: Enchanter's gear missing |
| Potions | 1 | 1 | 2 | 1 | Flask, melder, jar | Enough; flask and diffuser missing |
| Elemental add-on (foci, sirens, Flarecannon) | 0 | 1 | 0 | 5 | Barely taught. Enigmatica 9 has 7 | Enough; sirens missing, left out on purpose as a small side topic |
| Technica, Creo, Additions, Controle, Zero, Elemancy, Starbunclemania, Not Enough Glyphs | 0 | 0 | 0 | 24 | Not taught | Better than all three |
| Apothic shelves | 25 | 0 | 24 | 10 | ATM10: explains the three stats, then every shelf upgrade, gated by world tier | **Thin**: upgrades and stat teaching missing |
| Tomes and infusion extras | 9 | 0 | 14 | 0 | Trident, budding amethyst, echo shards, scrap tomes | **Missing** |
| Warp and flight | 5 | 4 | 9 | 12 | Warp scroll, portal | Enough |

**Patterns they use that we do not:**
- A hub quest per glyph tier with small side quests around it (ATM10, MM). We copy only the idea of useful sets.
- Explainer quests for Eterna, Quanta and Arcana (ATM10). `two_dials` does this with a task that tests it.
- "Choose one of these" through item filters. We lack the filter mod. Advancements such as `upgrade_hellshelf` give the same effect.
- Observation of a converted Wixie block (Enigmatica 10). `enchanting_wixie` uses it.

## Structure, spawn and loot findings

**What generates.** Besides reading the worldgen files, I counted chunks that mention each thing in saved test worlds (24 biggest region files at most per world).

| Thing | Ids | Found in saved worlds? | Rule |
|---|---|---|---|
| Wilden dens | `ars_nouveau:guardian_`, `hunter_`, `stalker_wilden_den`, tag `#ars_nouveau:wilden_den` | Guardian den only, in the Sky Archipelago world | Guardian in taiga, hunter and stalker in forests; weights 25, 1, 1; spacing 36 |
| Nexus Tower | `ars_additions:nexus_tower` | Yes, in all three worlds | Spacing 80 |
| Ruined warp portal | `ars_additions:ruined_portal`, `_large`, tag `#ars_additions:ruined_portals` | Yes, in all three | Spacing 40 |
| Arcane Library | `ars_additions:arcane_library` | Not in the sample | Archwood biomes only, spacing 50 |
| Starbuncle Shrine | `ars_elemental:starbuncle_shrine` | Yes, 1 | Plains and forests |
| Necropolis | `ars_zero:necropolis`, `ars_zero:entrance` | Biome yes, structure not in the sample | Blight Forest, spacing 36 |
| Archwood trees, sourceberries | all five colours, `ars_nouveau:sourceberry_bush` | Yes | Overworld; berries in taiga and archwood biomes |

The hunter and stalker dens have 1/25 of the guardian's weight, so horns and wings are rarer than spikes. Wings are needed for Air Essence.
Non-combat source of all three Wilden drops: chests of `idas:ars_nouveau/archmages_tower`, which IDAS tags as `rare`. One source is thin. Change C adds a second one.
Necropolis chests can hold Wither Skeleton Skulls. That allows an early Wither. I suggest leaving it, as the fight stays optional.

### A. Remove the Eterna cap

New files `kubejs/data/apotheosis/tier_augments/<tier>/max_eterna.json` for `haven`, `frontier`, `ascent` and `summit`. Content for `haven`; change `modifier_id` and `tier` in the others:

```json
{
  "neoforge:conditions": [{ "type": "neoforge:mod_loaded", "modid": "apothic_enchanting" }],
  "type": "apotheosis:attribute",
  "modifier": { "attribute": "apothic_enchanting:max_eterna", "operation": "add_value", "value": 0.0 },
  "modifier_id": "apotheosis:haven/max_eterna",
  "sort_index": 90, "target": "players", "tier": "haven"
}
```

### B. Remove the flight affixes

New files `kubejs/data/apotheosis/affixes/armor/attribute/winged.json` and `unbound.json`, both with:

```json
{ "neoforge:conditions": [{ "type": "neoforge:false" }] }
```

This removes both for the whole game. Check the log for a warning about the `exclusive_set` link from `unbound` to `winged`. `[in-game test]`

### C. Loot

LootJS 3.7.0 is installed. Draft for a server script, syntax `[unverified]`:

```js
LootJS.modifiers((event) => {
  // No early warp portals
  event.addTableModifier('ars_additions:chests/ruined_portal').removeLoot('ars_additions:exploration_warp_scroll')
  // Regeneration potions without fighting ghasts
  event.addTableModifier('minecraft:gameplay/piglin_bartering').randomChance(0.05).addLoot('minecraft:ghast_tear')
  // Second non-combat source of Wilden drops
  event.addTableModifier('ars_additions:chests/arcane_library')
    .addLoot('ars_nouveau:wilden_wing', 'ars_nouveau:wilden_horn', 'ars_nouveau:wilden_spike')
})
ServerEvents.recipes((event) => {
  // Gives the Explorer's Warp Scroll back in Age 9 (the item is locked until then)
  event.shapeless('ars_additions:exploration_warp_scroll', ['ars_nouveau:warp_scroll', 'minecraft:map'])
})
```

The new recipe is needed only for the quest `old_gate`. Chests that were opened before the change keep their scrolls.

## New quest proposals

24 quests: 14 core, 10 optional side quests.

**Checked by script:** every task item, icon, advancement and observed block exists in `docs/registry/`. Every dep exists in the same or an earlier Age. No item, and no ingredient in its recipe tree, is locked later than the quest's Age. I also put all proposals, the moved `eighty` and the deleted `permanence` into a copy of the spec outside the repo. `build.py --check` on that copy says "The spec is valid". How-to facts come from recipes, guide texts and source code, not from play.

**Limits of the check:** it covers locks, not how hard a material is to find.

| Age | Now | Core added | Optional added | Change to old quests | New total |
|---|---|---|---|---|---|
| 1 | 8 | 2 | 1 |  | 11 |
| 2 | 8 | 2 | 1 |  | 11 |
| 3 | 8 | 2 | 1 |  | 11 |
| 4 | 8 | 1 | 2 |  | 11 |
| 5 | 7 | 3 | 0 |  | 10 |
| 6 | 7 | 1 | 3 |  | 11 |
| 7 | 9 | 2 | 0 | -`eighty`, -`permanence` | 9 |
| 8 | 8 | 1 | 0 | +`eighty` | 10 |
| 9 | 7 | 0 | 1 |  | 8 |
| 10 | 7 | 0 | 1 |  | 8 |

Dependencies on other fixes: `trident`, `geode_shelf`, `two_dials` and `max_stats` need change A. `old_gate` needs the recipe in change C. `stoneworks`, `prismatic`, `strider` and similar advancement tasks were read from source code and need one test each.

If you want fewer quests, take these first: `other_sourcelinks`, `threads`, `first_harvest`, `whirlisprig`, `shelf_upgrades`, `two_dials`, `enchanting_wixie`.

### Core

```json
[
  {"key": "magic.sourceberries", "age": 1, "title": "Purple breakfast", "goal": "pick 8 Sourceberries and bake 4 Source Berry Rolls.", "howto": "Sourceberry Bushes grow in Taiga and Archwood Forest biomes. A roll is 3 wheat and 1 Sourceberry. Eating Sourceberry food refills your mana faster. Plant a few bushes at home: Starbuncles pick them by themselves.", "points": 10, "icon": "ars_nouveau:sourceberry_bush", "deps": [], "tasks": [{"type": "item", "item": "ars_nouveau:sourceberry_bush", "count": 8}, {"type": "item", "item": "ars_nouveau:source_berry_roll", "count": 4}]},
  {"key": "magic.first_harvest", "age": 1, "title": "Farming by hand wave", "goal": "scribe the Glyph of Harvest and the Glyph of Item Pickup.", "howto": "Harvest: an Earth Essence and an iron hoe on the Scribe's Table. Item Pickup: 2 hoppers. Both cost some XP. Build the spell Touch + Harvest + Item Pickup and use it on a ripe field: the crops are replanted and go into your bag.", "points": 20, "icon": "ars_nouveau:glyph_harvest", "deps": ["magic.scribe", "magic.essences"], "tasks": [{"type": "item", "item": "ars_nouveau:glyph_harvest"}, {"type": "item", "item": "ars_nouveau:glyph_pickup"}]},
  {"key": "magic.other_sourcelinks", "age": 2, "title": "Soup and baby cows", "goal": "build a Vitalic and a Mycelial Sourcelink.", "howto": "both are 4 gold ingots and 2 Source Gems around one item: a glistering melon slice for Vitalic, a mushroom stew for Mycelial. Vitalic makes source from breeding and baby animals. Mycelial makes source from food lying next to it; Sourceberry food gives the most. Put a Source Jar within 5 blocks.", "points": 20, "icon": "ars_nouveau:vitalic_sourcelink", "deps": ["magic.source_works"], "tasks": [{"type": "item", "item": "ars_nouveau:vitalic_sourcelink"}, {"type": "item", "item": "ars_nouveau:mycelial_sourcelink"}]},
  {"key": "magic.threads", "age": 2, "title": "Pockets for magic", "goal": "build an Alteration Table and make a Thread of Feather.", "howto": "the table is a Scribe's Table with 4 Magebloom Fiber. Blank Thread: 6 Magebloom Fiber and 3 gold nuggets. On the Apparatus, 4 feathers and 2 Abjuration Essences turn it into a Thread of Feather. Put mage armor on the table, then use the thread on its tablet: you take less fall damage.", "points": 20, "icon": "ars_nouveau:alteration_table", "deps": ["magic.magebloom"], "tasks": [{"type": "item", "item": "ars_nouveau:alteration_table"}, {"type": "item", "item": "ars_nouveau:thread_feather"}]},
  {"key": "magic.whirlisprig", "age": 3, "title": "Gardener with wings", "goal": "make a Whirlisprig Charm.", "howto": "find a Whirlisprig in a forest and grow a sapling next to it with bone meal: it leaves a token. Put the token on the Apparatus with a Source Gem, a diamond, a Magebloom, a Magebloom Seed, wheat seeds and one oak, spruce and birch sapling. Use the charm on a flower with a chest next to it and plant many different plants around it.", "points": 20, "icon": "ars_nouveau:whirlisprig_charm", "deps": ["magic.magebloom"], "tasks": [{"type": "item", "item": "ars_nouveau:whirlisprig_charm"}]},
  {"key": "magic.ruined_gate", "age": 3, "title": "A gate nobody closed", "goal": "find a ruined warp portal.", "howto": "ruined warp portals stand in the Overworld. Bring a Tablet of Locate Structure or just explore. Stand inside the ruins for a second. Leave the gate alone for now: warp magic opens in Age 9.", "points": 10, "icon": "ars_nouveau:gilded_sourcestone_large_bricks", "deps": ["magic.finding_rituals"], "tasks": [{"type": "advancement", "advancement": "ars_additions:find_ruined_portal", "title": "Stand inside a ruined warp portal", "icon": "minecraft:map"}]},
  {"key": "magic.shelf_upgrades", "age": 4, "title": "Better shelves, louder table", "goal": "upgrade an infused Hellshelf and an infused Seashelf.", "howto": "Blazing Hellshelf: an Infused Hellshelf, 3 fire charges and 3 blaze powder; it gives double Eterna and Quanta. Glowing Hellshelf: 4 glowstone instead. Crystalline Seashelf: an Infused Seashelf and 4 prismarine crystals, which also come from blowing lapis through soul fire. One upgrade of each kind is enough.", "points": 20, "icon": "apothic_enchanting:blazing_hellshelf", "deps": ["magic.infused_hellshelf", "magic.seashelves"], "tasks": [{"type": "advancement", "advancement": "apothic_enchanting:upgrade_hellshelf", "title": "Blazing or Glowing Hellshelf", "icon": "apothic_enchanting:blazing_hellshelf"}, {"type": "advancement", "advancement": "apothic_enchanting:upgrade_seashelf", "title": "Crystalline or Heart-Forged Seashelf", "icon": "apothic_enchanting:crystal_seashelf"}]},
  {"key": "magic.enchanting_wixie", "age": 5, "title": "The Apparatus runs itself", "goal": "hand an Enchanting Apparatus over to a Wixie.", "howto": "sneak and use a Wixie Charm on an Enchanting Apparatus. Click it with the item it should make and put a Source Jar and a chest with the ingredients next to it. It now makes Apparatus recipes by itself: good for Dominion Wands, relays and threads.", "points": 20, "icon": "ars_nouveau:enchanting_apparatus", "deps": ["magic.wixie_kitchen"], "tasks": [{"type": "observation", "observe": "block", "target": "ars_additions:enchanting_wixie_cauldron", "ticks": 20, "title": "Look at a Wixie's Enchanting Apparatus", "icon": "ars_nouveau:wixie_charm"}]},
  {"key": "magic.farm_rituals", "age": 5, "title": "Harvest festival", "goal": "craft a Tablet of Harvest and a Tablet of Fertility.", "howto": "Harvest: a green Archwood log, an Earth Essence and an iron hoe; it picks ripe crops around the brazier. Fertility: a green Archwood log, 3 wheat, a golden apple and 2 blaze powder; it breeds the animals near it. Start them at a Ritual Brazier next to the team farm.", "points": 20, "icon": "ars_nouveau:ritual_harvest", "deps": ["magic.familiar"], "tasks": [{"type": "item", "item": "ars_nouveau:ritual_harvest"}, {"type": "item", "item": "ars_nouveau:ritual_fertility"}]},
  {"key": "magic.spell_gear", "age": 5, "title": "Spells in your weapons", "goal": "make an Enchanter's Bow and an Enchanter's Shield.", "howto": "Bow: a bow on the Apparatus with a Source Gem Block, a gold block and a Manipulation Essence. Shield: a shield with 2 Source Gem Blocks and 2 gold blocks. Put the bow on the Scribe's Table to give it a spell: light arrows that place a Light are useful in caves.", "points": 20, "icon": "ars_nouveau:spell_bow", "deps": ["magic.essences"], "tasks": [{"type": "item", "item": "ars_nouveau:spell_bow"}, {"type": "item", "item": "ars_nouveau:enchanters_shield"}]},
  {"key": "magic.geode_shelf", "age": 6, "title": "A shelf that stays calm", "goal": "grow Budding Amethyst at the table and build a Geode-Encased Bookshelf of Stability.", "howto": "infuse an amethyst block at 60 Eterna, 30 to 50 Quanta and at least 50 Arcana: 10 Infused Seashelves and 3 Infused Hellshelves do it. Then craft it with 7 calcite and a bookshelf. Budding Amethyst also grows shards forever if you place it instead.", "points": 20, "icon": "apothic_enchanting:geode_shelf", "deps": ["magic.sixty"], "tasks": [{"type": "item", "item": "apothic_enchanting:geode_shelf"}]},
  {"key": "magic.two_dials", "age": 7, "title": "Turn both dials up", "goal": "enchant at 50 Quanta and at 50 Arcana.", "howto": "Eterna sets the level, Quanta makes the result swing, Arcana brings rarer enchantments. 7 Deepshelves and 3 Infused Seashelves give 50 of both, so one enchantment can count for both goals. Everyone brings shelves; one player enchants.", "points": 40, "icon": "apothic_enchanting:deepshelf", "deps": ["magic.deepshelf"], "tasks": [{"type": "advancement", "advancement": "apothic_enchanting:quanta50", "title": "Enchant at 50 Quanta", "icon": "minecraft:experience_bottle"}, {"type": "advancement", "advancement": "apothic_enchanting:arcana50", "title": "Enchant at 50 Arcana", "icon": "minecraft:experience_bottle"}], "size": "big"},
  {"key": "magic.flasks", "age": 7, "title": "Potions for everyone", "goal": "make a Potion Flask and a Potion Diffuser.", "howto": "Flask: a glass bottle on the Apparatus with 2 Abjuration Essences, a Source Gem Block and a gold block. It holds many sips of one potion. Diffuser: a campfire with 3 gold ingots and 3 Archwood planks. Link a Potion Jar to it with the Dominion Wand: everyone near it gets the effect.", "points": 20, "icon": "ars_nouveau:potion_flask", "deps": ["magic.potion_lab"], "tasks": [{"type": "item", "item": "ars_nouveau:potion_flask"}, {"type": "item", "item": "ars_nouveau:potion_diffuser"}]},
  {"key": "magic.treasure_shelf", "age": 8, "title": "A shelf for rare finds", "goal": "build a Deepshelf of Arcane Treasures.", "howto": "put an emerald block in the middle, a diamond on the left and right, a Deepshelf above and below, and 4 gold blocks in the corners. Beside the shared table it lets treasure enchantments such as Mending appear.", "points": 20, "icon": "apothic_enchanting:treasure_shelf", "deps": ["magic.deepshelf"], "tasks": [{"type": "item", "item": "apothic_enchanting:treasure_shelf"}]}
]
```

### Optional side quest

```json
[
  {"key": "magic.first_relay", "age": 1, "title": "Source by line of sight", "goal": "move source through the air with 2 Source Relays and a Dominion Wand.", "howto": "Relay: a Source Gem Block with 6 gold ingots. Dominion Wand: a stick on the Apparatus with 2 Source Gems and a gold ingot. Click the full Source Jar with the wand, then the relay. Click the relay, then the empty jar. One relay reaches 30 blocks.", "points": 20, "icon": "ars_nouveau:relay", "deps": ["magic.source_jar", "magic.apparatus"], "tasks": [{"type": "item", "item": "ars_nouveau:relay", "count": 2}, {"type": "item", "item": "ars_nouveau:dominion_wand"}], "optional": true},
  {"key": "magic.strider", "age": 2, "title": "Taxi for lava", "goal": "summon a Strider with a spell.", "howto": "scribe the Glyph of Summon Steed with 4 leather. Wear the Lesser Focus of Fire and cast Touch + Summon Steed on the ground: a saddled Strider appears instead of a horse. It vanishes after a few minutes, so get off the lava in time.", "points": 10, "icon": "ars_nouveau:glyph_summon_steed", "deps": ["magic.fire_focus", "magic.scribe"], "tasks": [{"type": "advancement", "advancement": "ars_nouveau:summon_strider", "title": "Summon a Strider", "icon": "ars_nouveau:glyph_summon_steed"}], "optional": true},
  {"key": "magic.containment", "age": 3, "title": "Starbuncle to go", "goal": "put a live Starbuncle into a Containment Jar.", "howto": "Containment Jar: glass and Archwood slabs. Tablet of Containment: a purple Archwood log, a Manipulation Essence and 3 glass bottles. Start the ritual at a Ritual Brazier with a full Source Jar near it. The empty jar and the Starbuncle must be within 3 blocks of the brazier.", "points": 20, "icon": "ars_nouveau:mob_jar", "deps": ["magic.familiar", "magic.starbuncle"], "tasks": [{"type": "item", "item": "ars_nouveau:ritual_containment"}, {"type": "advancement", "advancement": "ars_nouveau:shrunk_starbuncle", "title": "Put a Starbuncle into a jar", "icon": "ars_nouveau:mob_jar"}], "optional": true},
  {"key": "magic.stoneworks", "age": 4, "title": "Wixie with a saw", "goal": "let a Wixie run a stonecutter.", "howto": "place a stonecutter next to a chest and a Source Jar, then use a Wixie Charm on it. Click the block with the stone shape you want: the Wixie cuts it from the chest without any shafts.", "points": 10, "icon": "minecraft:stonecutter", "deps": ["magic.wixie_kitchen"], "tasks": [{"type": "advancement", "advancement": "ars_nouveau:wixie_stoneworks", "title": "Use a Wixie Charm on a stonecutter", "icon": "minecraft:stonecutter"}], "optional": true},
  {"key": "magic.trident", "age": 4, "title": "A trident from the table", "goal": "infuse an Inert Trident.", "howto": "Inert Trident: 3 nautilus shells, a Heart of the Sea from buried treasure and an iron ingot. The shared table needs 40 Eterna, 20 Quanta and 35 Arcana: 7 Infused Seashelves and 1 Infused Hellshelf give exactly that.", "points": 20, "icon": "minecraft:trident", "deps": ["magic.sixty"], "tasks": [{"type": "item", "item": "minecraft:trident"}], "optional": true},
  {"key": "magic.prismatic", "age": 6, "title": "Thinking around corners", "goal": "send one spell through 3 Spell Prisms.", "howto": "the same spell shot must hit 3 prisms in a row. Load a turret with a Projectile spell and turn each prism to the next one. Stand within 10 blocks of the last prism.", "points": 20, "icon": "ars_nouveau:spell_prism", "deps": ["magic.mirror", "magic.spell_turret"], "tasks": [{"type": "item", "item": "ars_nouveau:spell_prism", "count": 3}, {"type": "advancement", "advancement": "ars_nouveau:prismatic", "title": "Redirect one spell 3 times", "icon": "ars_nouveau:spell_prism"}], "optional": true},
  {"key": "magic.scrying", "age": 6, "title": "Eyes in the factory", "goal": "make a Scryer's Oculus and a Scry Crystal.", "howto": "Oculus: an Eye of Ender on the Apparatus with an observer, a spyglass, a Source Gem Block and a diamond. Crystal: an Eye of Ender and a Source Gem. Put the crystal in a loaded part of the factory, write it on a Scryer's Scroll and lay the scroll on a pedestal next to the Oculus.", "points": 10, "icon": "ars_nouveau:scryers_oculus", "deps": ["magic.apparatus"], "tasks": [{"type": "item", "item": "ars_nouveau:scryers_oculus"}, {"type": "item", "item": "ars_nouveau:scryers_crystal"}], "optional": true},
  {"key": "magic.transmutation", "age": 6, "title": "Twice the output", "goal": "make a Focus of Transmutation.", "howto": "put a Manipulation Essence on the Apparatus with a brass ingot, a rabbit's foot, an emerald and a Calibrated Precision Mechanism. Wear it: Crush and Whirl give twice the chance for extra items, and Press and Polish work twice as fast.", "points": 20, "icon": "ars_technica:transmutation_focus", "deps": ["magic.calibrated", "magic.ore_spells"], "tasks": [{"type": "item", "item": "ars_technica:transmutation_focus"}], "optional": true},
  {"key": "magic.old_gate", "age": 9, "title": "It still works", "goal": "open a ruined warp portal again.", "howto": "craft an Explorer's Warp Scroll from a Warp Scroll and a map. Use it once and wait until it has found a place. Then throw it into the frame of a ruined warp portal and stay within 10 blocks.", "points": 20, "icon": "ars_nouveau:gilded_sourcestone_large_bricks", "deps": ["magic.ruined_gate", "magic.portal"], "tasks": [{"type": "advancement", "advancement": "ars_additions:create_ruined_portal", "title": "Open a ruined warp portal", "icon": "minecraft:map"}], "optional": true},
  {"key": "magic.max_stats", "age": 10, "title": "Everything at one hundred", "goal": "enchant an item at 100 Eterna, 100 Quanta and 100 Arcana.", "howto": "6 Soul-Touched Deepshelves, 7 Echoing Deepshelves and 2 Draconic Endshelves reach all three. Echoing Deepshelves need echo shards from ancient cities: the table doubles them at 70 Eterna, 50 Quanta and 50 Arcana.", "points": 20, "icon": "apothic_enchanting:echoing_deepshelf", "deps": ["magic.hundred", "magic.draconic"], "tasks": [{"type": "advancement", "advancement": "apothic_enchanting:max_stats", "title": "Enchant at 100 / 100 / 100", "icon": "minecraft:experience_bottle"}], "optional": true}
]
```

## Open questions for the owner

1. **Eterna cap:** remove it (my recommendation), or keep world tiers as a real gate? Keeping it makes `sixty` and everything after it depend on bosses, against the pack rule.
2. **Permanence:** delete the quest, or allow chunk loading by ritual on the server?
3. **Flight affixes:** remove them for good, or bring them back in Age 9? A return needs a script, because affix files do not know our Ages.
4. **Quest count:** with all proposals Ages 1 to 8 go above the 6 to 8 rule. Is that fine where the extra quests are optional?
5. **Points:** the new quests raise the available points, so the Age goals become easier by share. Should the goals in `ages.json` go up?
6. **Glyph of Exchange:** lock it to Age 6, or accept it as a building tool?
