// Caps the Eterna a player can use, by Age. The Raven enchanting table needs no shelves: the player just
// sets the values, and only this cap holds them back. Each cap is what the shelves of that Age reach
// (Blazing Hellshelf 65, sculkshelves 80, Brass Bookshelf 100), so shelves lose nothing.
// Apotheosis' own caps by world tier are off: kubejs/data/apotheosis/tier_augments.
// Shelf locks: config/historystages/global. Change the cap here when a stronger shelf moves to another Age.

const ETERNA_CAPS = [ // the first open stage counts
  { stage: 'age_8', cap: 100 },
  { stage: 'age_7', cap: 80 }
]
const ETERNA_START_CAP = 65
const ETERNA_CAP_ID = 'shared_ages:eterna_cap'

const eternaCap = () => {
  let open = ETERNA_CAPS.find((c) => HistoryStages.isUnlocked(c.stage))
  return open ? open.cap : ETERNA_START_CAP
}
const eternaApply = (player) => {
  let Attributes = Java.loadClass('dev.shadowsoffire.apothic_enchanting.Ench$Attributes')
  let ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
  let AttributeModifier = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier')
  let Operation = Java.loadClass('net.minecraft.world.entity.ai.attributes.AttributeModifier$Operation')
  let id = ResourceLocation.parse(ETERNA_CAP_ID)
  let attribute = player.getAttribute(Attributes.MAX_ETERNA)
  let change = eternaCap() - 100
  let current = attribute.getModifier(id)
  if (current && Number(current.amount()) === change) return
  // Transient: not saved with the player, so the cap is gone when this script is removed.
  attribute.addOrUpdateTransientModifier(new AttributeModifier(id, change, Operation.ADD_VALUE))
}
// Once a second. This covers login, respawn, a new Age, /reload and /ages reset.
PlayerEvents.tick((event) => {
  if (Number(event.player.tickCount) % 20 === 0) eternaApply(event.player)
})
