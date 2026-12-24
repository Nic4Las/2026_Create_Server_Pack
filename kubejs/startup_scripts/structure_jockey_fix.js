// Fix for a world generation deadlock that crashed the server repeatedly (Dec 2026).
//
// When a structure places a zombie-type mob (zombie, drowned, husk, ...), vanilla
// Zombie.finalizeSpawn may roll a baby chicken jockey and call startRiding. If the
// mob is already a passenger, startRiding first calls stopRiding -> dismountVehicle,
// which reads blocks from the real ServerLevel instead of the WorldGenRegion. That
// call runs on a worldgen worker thread and waits for the main thread, while the main
// thread waits for that same chunk: the watchdog kills the server after 60 s.
// The chunk never finishes, so it deadlocks again every time a player comes near.
//
// Giving structure spawns a "no baby, no jockey" group data skips that branch.
// Equipment, enchantments and the rest of finalizeSpawn still run as normal.

const $FinalizeSpawnEvent = Java.loadClass('net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent')
const $EventPriority = Java.loadClass('net.neoforged.bus.api.EventPriority')
const $MobSpawnType = Java.loadClass('net.minecraft.world.entity.MobSpawnType')
const $Zombie = Java.loadClass('net.minecraft.world.entity.monster.Zombie')
const $ZombieGroupData = Java.loadClass('net.minecraft.world.entity.monster.Zombie$ZombieGroupData')

NativeEvents.onEvent($EventPriority.LOWEST, $FinalizeSpawnEvent, event => {
  if (event.getSpawnType() != $MobSpawnType.STRUCTURE) return
  if (!(event.getEntity() instanceof $Zombie)) return
  event.setSpawnData(new $ZombieGroupData(false, false))
})
