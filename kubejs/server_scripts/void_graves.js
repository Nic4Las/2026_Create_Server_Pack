// A void death would leave the grave at the bottom of the world, out of reach. Move the body to
// the last solid ground the player stood on, so GraveStone puts the grave there.
// Airships do not count as ground: Sable keeps their blocks outside the normal world position.

const VOID_GROUND_KEY = 'last_ground'

PlayerEvents.tick(event => {
  let player = event.player
  if (player.level.isClientSide() || player.tickCount % 10 !== 0 || !player.onGround() || player.isSpectator()) return
  let below = player.blockPosition().below()
  if (!player.level.getBlockState(below).isCollisionShapeFullBlock(player.level, below)) return
  let d = player.persistentData
  d.putInt(VOID_GROUND_KEY + '_x', below.getX())
  d.putInt(VOID_GROUND_KEY + '_y', below.getY() + 1)
  d.putInt(VOID_GROUND_KEY + '_z', below.getZ())
  d.putString(VOID_GROUND_KEY + '_dim', String(player.level.dimension))
})

// Runs before GraveStone reads the position (it listens with the lowest priority).
EntityEvents.death('minecraft:player', event => {
  let player = event.entity
  if (player.getY() >= player.level.getMinBuildHeight()) return
  let d = player.persistentData
  if (String(d.getString(VOID_GROUND_KEY + '_dim')) !== String(player.level.dimension)) return
  player.stopRiding()
  player.setPos(d.getInt(VOID_GROUND_KEY + '_x') + 0.5, d.getInt(VOID_GROUND_KEY + '_y'), d.getInt(VOID_GROUND_KEY + '_z') + 0.5)
})
