// Loot changes for the Shared Ages quest book. Reasons: docs/research/pass2/*.md

LootJS.modifiers(event => {
  // Explorer's Warp Scrolls open a portal when thrown: a teleport long before Age 9.
  // From Age 9 the scroll has a recipe (kubejs/data/shared_ages/recipe/exploration_warp_scroll.json).
  event.addTableModifier('ars_additions:chests/ruined_portal')
    .removeLoot('ars_additions:exploration_warp_scroll')

  // Ghast tears without fighting ghasts (Hellshelves need regeneration potions).
  event.addTableModifier('minecraft:gameplay/piglin_bartering')
    .randomChance(0.05)
    .addLoot('minecraft:ghast_tear')

  // A second calm source of the three Wilden drops.
  event.addTableModifier('ars_additions:chests/arcane_library')
    .addLoot('ars_nouveau:wilden_wing', 'ars_nouveau:wilden_horn', 'ars_nouveau:wilden_spike')

  // The sea disc of adventure.deep_music was 1.5% per chest.
  let seaChests = ['minecraft:chests/shipwreck_treasure', 'minecraft:chests/underwater_ruin_big', 'minecraft:chests/buried_treasure']
  seaChests.forEach(table => {
    event.addTableModifier(table)
      .randomChance(0.10)
      .addLoot('create_high_seas:music_disc_hidden_between_fluent_waters')
  })
})
