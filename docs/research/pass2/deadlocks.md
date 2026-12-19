# Deadlock check of the quest path

Tool: `tools/quests/deadlock.py`. Run it after every `build.py`.

## Result

| Plan | Quests | Hard deadlocks | Unknown | Exit code |
|---|---|---|---|---|
| Committed plan (git HEAD, without the new `kubejs/data/apotheosis` files) | 354 | **2** | 0 | 1 |
| Working plan of 2026-12-18, 22:57 | 476 | **0** | 0 | 0 |

Both deadlocks are already fixed in the working plan. The other agent changed the spec while this check ran. Run the tool once more on the final plan.

All donations can be made in the Age before the one they open, in both plans.

## Real deadlocks (committed plan)

### 1. `magic.eighty` (Age 7, required)

| | |
|---|---|
| Task | advancement `apothic_enchanting:80ench` (an enchanting table with 80 Eterna) |
| Chain | Eterna is capped at 75 until the Pinnacle world tier → Pinnacle needs the Ender Dragon → the End opens in Age 8 |
| Evidence | Apotheosis jar, `data/apotheosis/tier_augments/{haven,frontier,ascent,summit}/max_eterna.json`: -70, -55, -40, -25 on a base of 100 |
| Second problem | 80 Eterna also needs Sculkshelves, and those need `apothic_enchanting:warden_tendril` from a Warden. The old how-to named shelves that stop below 80. |
| Smallest fix | move the quest to Age 8 |
| State | fixed: the quest is in Age 8 and optional, and four files in `kubejs/data/apotheosis/tier_augments` remove the cap |

### 2. `magic.permanence` (Age 7, optional)

| | |
|---|---|
| Task | item `ars_additions:ritual_chunk_loading` |
| Chain | its only recipe is switched off in every Age |
| Evidence | Ars Additions jar, recipe `ars_additions:ritual/ritual_chunk_loading` has the condition `ritual_enabled`; `config/ars_additions-common.toml` sets `[chunkloading] ritual_enabled = false`; the recipe advancement is missing in the dump of the running game |
| Smallest fix | delete the quest, or set the option to `true` |
| State | fixed: the quest is deleted |

## Unlocked before it can be made (not a deadlock)

No quest or donation needs these items too early. The Age only promises something that the player cannot make yet.

| Opens in | Item | Possible from | Missing part | Smallest fix |
|---|---|---|---|---|
| Age 2 | `sophisticatedstorage:iron_shulker_box` | Age 8 | `minecraft:shulker_shell` (the End) | move the lock to Age 8, or leave it |
| Age 3 | `sophisticatedstorage:gold_shulker_box` | Age 8 | same | same |
| Age 5 | `sophisticatedstorage:diamond_shulker_box` | Age 8 | same | same |
| Age 6 | `sophisticatedstorage:netherite_shulker_box` | Age 8 | same | same |
| Age 7 | `modularbees:dragon_breath_bucket`, `modularbees:ender_treat`, `modularbees:soul_treat` | Age 8 | `minecraft:dragon_breath` | none needed (whole-mod lock) |
| Age 7 | `modularbees:modular_centrifuge_core` | Age 8 | `productivebees:inactive_dragon_egg` (Draconic Bee) | none needed; its quest `settlement.great_centrifuge` is in Age 9 |
| Age 7 | `modularbees:modular_dragon_hive` | Age 8 | `minecraft:dragon_egg` | none needed |
| Age 7 | `modularbees:modular_beehive_stacker` | Age 9 | `productivelib:upgrade_productivity_2`, locked until Age 9 | none needed |

The committed plan also had `create_enchantment_industry:blaze_composer` in Age 6. It needs `create_enchantment_industry:affix_augmentor`, locked until Age 10. The working spec moved it to Age 10.

## Soft warnings worth a look

| Quest | Why | Suggestion |
|---|---|---|
| `magic.warp_nexus` (Age 10, required) | `ars_additions:warp_nexus` has no recipe. Each Nexus Tower holds one. On a full server every team needs its own tower. | make it optional, or use a visit to the structure as the task |
| `adventure.pinnacle_gate` (Age 10, optional) | the gate pearl needs `apotheosis:sigil_of_malice`, which only bosses drop. The how-to only says "craft". | add one sentence to the how-to: "Sigils of Malice drop from Apotheosis bosses." |
| `tech.lava_suit` and `tech.netherite_drill` (Age 6, required) | they need `minecraft:netherite_upgrade_smithing_template`. The first one comes only from loot; after that it can be copied. Accepted in the allow-list. | say in the how-to that bastions hold the first one |

The other accepted cases are in `tools/quests/deadlock_allow.json`, each with a reason. They are quests whose goal is the loot itself, or bees that can be attracted or converted without luck.

## Nether and End materials before their dimension

These are ways around a lock, not deadlocks. Decide if they matter.

| Material | From | How |
|---|---|---|
| `minecraft:soul_sand` | Age 1 | recipe `ars_nouveau:conjuration_essence_to_soul_sand` |
| `minecraft:quartz` | Age 1 | `create:splashing/soul_sand` |
| `minecraft:blackstone`, `minecraft:crimson_fungus`, `minecraft:warped_fungus` | Age 1 | `create:haunting/blackstone`, `create:haunting/crimson_fungus`, `create:haunting/warped_fungus`, with soul sand |
| `minecraft:netherrack` | Age 1 | `create_mechanical_extruder:extruding/netherack` |
| `minecraft:glowstone_dust` | Age 1 | witches drop it |
| `minecraft:end_stone` | Age 1 | recipe `ars_nouveau:conjuration_essence_to_end_stone` |
| `minecraft:chorus_fruit` | Age 1 | `create_ultimate_factory:haunting_apple` |

Smallest fix if they matter: remove `ars_nouveau:conjuration_essence_to_soul_sand` and `ars_nouveau:conjuration_essence_to_end_stone`. Brass is safe: `create:blaze_burner` needs a blaze, so it needs the Nether (Age 2).

## How the tool works

1. It reads recipes, tags, loot tables, world generation and advancements from the mod jars, the Minecraft jar, the data packs and `kubejs/data`. It found about 23,400 recipes. The result is cached in the temp folder.
2. For each Age it starts with the open dimensions and adds everything that can be mined, killed, grown or made, until nothing new appears. Locked items and locked mods never count. A recipe also needs its machine (`deadlock_stations.json`).
3. It checks item, advancement, dimension, structure, biome and look-at tasks, item rewards, links to quests in later Ages, and donations one Age earlier.
4. It prefers safe sources. If only chest loot, trades, bees or luck give an item, it prints a soft warning.

| Command | Use |
|---|---|
| `python -I tools/quests/deadlock.py` | check `out/plan.json` |
| `--explain create:brass_ingot --age 1` | show the chain for one item |
| `--json FILE` | write the findings as JSON |
| `--types` | list recipe types |
| `--fresh` | read all jars again |

Exit code 1 means at least one hard deadlock.

| Hand-written file | Content |
|---|---|
| `deadlock_stations.json` | machines for each recipe type, heat, known config conditions |
| `deadlock_sources.json` | sources that no data file describes, bosses, shelves, dimension materials |
| `deadlock_advancements.json` | what the advancements in quests need |
| `deadlock_allow.json` | accepted soft warnings with reasons |

## Tests

| Test | Expected | Result |
|---|---|---|
| Plan copy with `create:andesite_alloy` locked until Age 5 | many hard deadlocks, exit code 1 | 167 hard deadlocks, first `tech.andesite_alloy`, exit code 1 |
| `--explain create:brass_ingot --age 1` | not possible before the Nether | correct chain: brass → blaze burner → blaze → Nether, Age 2 |
| Committed plan | the two known deadlocks | both found, exit code 1 |

## Limits

- It does not count amounts or time. It says "possible", not "quick".
- It does not check building levels, MineColonies research, enchantments or Silk Touch.
- It does not check that a structure or biome is near, or how often a mob or boss appears.
- Sources in `deadlock_sources.json` and `deadlock_advancements.json` are written by hand. A mistake there gives a wrong result. No test ran in the game.
- 21 recipe conditions could not be confirmed and count as true. A finding that rests on one gets a warning; none does now.
- 15 recipes are left out because the dump of the running game shows that they are off.
- KubeJS scripts are not executed. No current script changes recipes. `shared_ages_loot.js` adds loot and removes `ars_additions:exploration_warp_scroll` from ruined portal chests. The tool does not see either change.
- 7 broken JSON files inside mod jars are skipped.
- It reads `out/plan.json`, not the spec. Run `build.py` first. The tool warns if the spec is newer.

Every Minecraft id and quest key in this report, and every id in the data files, was checked by script against `docs/registry`, the recipes and the two plans.

## Recipe types read generically

For these types the tool only collects the item names in the JSON. Most are special crafting types that change an existing item (number of recipes in brackets if more than one).

`amendments:dye_bottle`, `apotheosis:potion_charm_infusion`, `apotheosis:socketing`, `apotheosis:supremacy`, `apotheosis:unnaming`, `apotheosis:withdrawal`, `ars_additions:bulk_scribing`, `ars_additions:imbue_scroll`, `ars_additions:source_spawner`, `computercraft:clear_colour`, `computercraft:colour`, `computercraft:disk`, `computercraft:pocket_computer_upgrade`, `computercraft:turtle_upgrade`, `constructionwand:wand_upgrade`, `create:item_copying`, `create:toolbox_dyeing`, `createthrusters:ion_thruster`, `createthrusters:player_mannequin`, `createthrusters:thruster_dye`, `enderitemod:crafting_special_enderiteelytra`, `enderitemod:crafting_special_enderiteshielddecoration`, `enderitemod:crafting_special_enderiteshulkerbox`, `farmersdelight:dough`, `farmersdelight:food_serving`, `framedblocks:apply_camo`, `historystages:reseal_scroll`, `minecraft:crafting_decorated_pot`, `minecraft:crafting_special_armordye`, `minecraft:crafting_special_bannerduplicate`, `minecraft:crafting_special_bookcloning`, `minecraft:crafting_special_bundlecoloring`, `minecraft:crafting_special_firework_rocket`, `minecraft:crafting_special_firework_star`, `minecraft:crafting_special_firework_star_fade`, `minecraft:crafting_special_mapcloning`, `minecraft:crafting_special_mapextending`, `minecraft:crafting_special_repairitem`, `minecraft:crafting_special_shielddecoration`, `minecraft:crafting_special_shulkerboxcoloring`, `minecraft:crafting_special_suspiciousstew`, `minecraft:crafting_special_tippedarrow`, `powergrid:crafting_special_string_light_cord`, `productivebees:configurable_comb_block`, `productivebees:configurable_honeycomb`, `productivebees:gene_gene`, `productivebees:gene_treat`, `quark:dye_item`, `quark:elytra_duplication`, `quark:slab_to_block`, `simulated:portable_engine_dyeing`, `sophisticatedbackpacks:sleeping_upgrade_dye`, `sophisticatedcore:ender_linker_clear`, `sophisticatedcore:ender_linker_endpoint`, `sophisticatedcore:upgrade_clear`, `sophisticatedstorage:barrel_material`, `sophisticatedstorage:flat_top_barrel_toggle`, `sophisticatedstorage:storage_dye`, `storagedrawers:add_detached_upgrade`, `storagedrawers:add_upgrade`, `storagedrawers:keyring`, `storagedrawers:personal_key_cycle`, `storagedrawers:remote_group_upgrade`, `supplementaries:add_charges` (3), `supplementaries:antique_book` (2), `supplementaries:bamboo_spikes_tipped`, `supplementaries:blackboard_duplicate`, `supplementaries:confetti_dye`, `supplementaries:flag_from_banner`, `supplementaries:item_lore` (2), `supplementaries:present_dye`, `supplementaries:soap_clearing`, `supplementaries:trapped_present`, `supplementaries:weathered_map` (2)

These types are skipped because they make no new item:

`apotheosis:add_sockets` (1), `apotheosis:malice` (1), `apotheosis:potion_charm_crafting` (1), `apotheosis:purity_upgrade` (5), `apotheosis:reforging` (5), `apothic_spawners:spawner_modifier` (26), `ars_additions:charm_charging` (12), `ars_additions:locate_structure` (15), `ars_elemental:netherite_upgrade` (1), `ars_elemental:set_horn` (1), `ars_nouveau:alakarkinos_conversion` (6), `ars_nouveau:armor_upgrade` (2), `ars_nouveau:caster_tome` (62), `ars_nouveau:dispel_entity` (2), `ars_nouveau:dye` (38), `ars_nouveau:enchantment` (103), `ars_nouveau:potion_flask` (3), `ars_nouveau:prestidigitation` (1), `ars_nouveau:reactive_enchantment` (1), `ars_nouveau:scry_ritual` (10), `ars_nouveau:spell_write` (1), `ars_nouveau:summon_ritual` (1), `ars_zero:dye` (4), `ars_zero:protection_upgrade` (1), `ars_zero:staff_filial` (8), `createaddition:liquid_burning` (9), `createoreexcavation:vein` (15), `enderstorage:recolour_recipe` (3), `minecolonies:composting` (3), `minecraft:smithing_trim` (20), `modularbees:overclocker_electrode` (4), `modularbees:treater_food` (8), `powergrid:boost_recipe` (4), `productivebees:bee_cage_bomb` (2), `productivebees:bee_nbt_changer` (4), `productivebees:block_conversion` (18), `quark:smithing_rune` (18), `sophisticatedbackpacks:backpack_dye` (1), `starbunclemania:fluid_sourcelink` (5)
