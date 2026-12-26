// Recipes of other mods that do not fit this pack.

ServerEvents.recipes((event) => {
  // 9 coal blocks and lava gave a diamond (30%). Diamonds stay something you mine.
  event.remove({ id: 'create_ultimate_factory:compacting_coalblock' })
})
