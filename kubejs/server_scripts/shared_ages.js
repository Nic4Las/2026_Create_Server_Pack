// Shared Ages - PROTOTYPE. One ledger for the whole server; every team's quest book reads from it.
// Design: docs/shared-ages.md. Locks: config/historystages/global/<stage>.json
// Quest tags used: "ages_points" on point quests (plus "path=<path>" and "points=<n>"),
// "ages_task" on ledger tasks (plus "age=<n>" and "kind=<points|paths|contributors|donate:<item key>>").

let AGES_PATHS = ['tech', 'settlement', 'adventure']
const AGES = {
  2: {
    stage: 'age_2',
    name: 'Age 2',
    quest: '06E0000000000002',
    points: 100,
    paths: 2,
    minPathPoints: 20, // 20% of the required points
    contributors: 1,
    donations: {
      alloy: { item: 'create:andesite_alloy', goal: 32 },
      bread: { item: 'minecraft:bread', goal: 16 },
      bone: { item: 'minecraft:bone', goal: 16 }
    }
  }
}
// Personal flight stays closed until this stage opens, whatever the source of the effect is.
const AGES_FLIGHT_STAGE = 'age_end'
const AGES_FLIGHT_EFFECTS = ['ars_nouveau:flight', 'ars_nouveau:glide', 'apothic_attributes:flying']

// Note: KubeJS's engine does not scope `const` per block, so use `let` inside functions.

// ---------- ledger ----------
const agesLoad = (server) => {
  let raw = String(server.persistentData.getString('shared_ages') || '')
  let l = raw ? JSON.parse(raw) : {}
  if (!l.age) l.age = 1
  if (!l.points) l.points = {}
  AGES_PATHS.forEach((p) => { if (!l.points[p]) l.points[p] = 0 })
  if (!l.donated) l.donated = {}
  if (!l.contributors) l.contributors = []
  if (!l.paid) l.paid = {} // quest id -> player uuids it already paid for
  if (!l.seen) l.seen = {} // player uuid -> last Age announced to them
  return l
}
const agesSave = (server, l) => server.persistentData.putString('shared_ages', JSON.stringify(l))
const agesTotal = (l) => AGES_PATHS.reduce((sum, p) => sum + l.points[p], 0)
const agesCountedPaths = (l, def) => AGES_PATHS.filter((p) => l.points[p] >= def.minPathPoints).length

let agesGoal = (age, kind) => kind.startsWith('donate:') ? AGES[age].donations[kind.substring(7)].goal : AGES[age][kind]
// Current value and goal of one requirement. Ages already reached always read as full.
const agesValue = (l, age, kind) => {
  let def = AGES[age]
  let goal = agesGoal(age, kind)
  let value = 0
  if (kind === 'points') value = agesTotal(l)
  else if (kind === 'paths') value = agesCountedPaths(l, def)
  else if (kind === 'contributors') value = l.contributors.length
  else value = l.donated[kind.substring(7)] || 0
  if (l.age >= age) value = goal
  return { value: Math.min(value, goal), goal: goal }
}
const agesKinds = (def) => ['points', 'paths', 'contributors'].concat(Object.keys(def.donations).map((k) => 'donate:' + k))

// ---------- quest book ----------
const agesFile = () => Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile').INSTANCE
const agesTag = (object, prefix) => {
  let found = null
  object.getTags().forEach((t) => {
    let text = String(t)
    if (text.startsWith(prefix)) found = text.substring(prefix.length)
  })
  return found
}
const agesLedgerTasks = () => {
  let out = []
  let file = agesFile()
  if (!file) return out
  file.getAllObjects().forEach((o) => {
    if (typeof o.setCheck === 'function' && o.getTags().contains('ages_task')) out.push(o)
  })
  return out
}
// Write the ledger into every team's book, offline teams included.
const agesPush = (server) => {
  let l = agesLoad(server)
  let file = agesFile()
  if (!file) return
  agesLedgerTasks().forEach((task) => {
    let v = agesValue(l, parseInt(agesTag(task, 'age=')), agesTag(task, 'kind=')).value
    file.getAllTeamData().forEach((data) => data.setProgress(task, v))
  })
}
const agesPin = (player, age) => {
  let def = AGES[age]
  let file = agesFile()
  if (!def || !file) return
  try {
    let id = file.getID(def.quest)
    file.getOrCreateTeamData(player).setQuestPinned(player, id, true)
    let Net = Java.loadClass('dev.ftb.mods.ftbquests.net.TogglePinnedResponseMessage')
    Java.loadClass('dev.architectury.networking.NetworkManager')['sendToPlayer(net.minecraft.server.level.ServerPlayer,net.minecraft.network.protocol.common.custom.CustomPacketPayload)'](player, new Net(id, true))
  } catch (e) {
    console.warn('[shared_ages] could not pin the next Age: ' + e)
  }
}

// ---------- opening an Age ----------
const agesAnnounce = (player, name) => {
  player.tell(Text.gold('The server has reached ' + name + '! ').append(Text.yellow('New content is unlocked for everyone. See the Ages chapter in the quest book.')))
}
const agesOpen = (server, age) => {
  let def = AGES[age]
  let l = agesLoad(server)
  if (!def || l.age >= age) return false
  l.age = age
  l.donated = {}
  l.contributors = []
  server.players.forEach((p) => { l.seen[String(p.uuid)] = age })
  agesSave(server, l)
  HistoryStages.unlock(def.stage)
  agesPush(server)
  server.players.forEach((p) => {
    agesAnnounce(p, def.name)
    agesPin(p, age + 1)
  })
  server.runCommandSilent('title @a subtitle {"text":"New content is unlocked for everyone","color":"yellow"}')
  server.runCommandSilent('title @a title {"text":"' + def.name + '","color":"gold"}')
  server.runCommandSilent('execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s')
  console.info('[shared_ages] opened ' + def.name)
  return true
}
const agesCheckNext = (server) => {
  let l = agesLoad(server)
  let next = l.age + 1
  let def = AGES[next]
  if (!def) return
  let done = agesKinds(def).every((k) => {
    let v = agesValue(l, next, k)
    return v.value >= v.goal
  })
  if (done) agesOpen(server, next)
  else agesPush(server)
}
const agesAddPoints = (server, path, amount) => {
  let l = agesLoad(server)
  l.points[path] += amount
  agesSave(server, l)
  agesCheckNext(server)
}
const agesDonate = (server, age, key, amount, uuid) => {
  let l = agesLoad(server)
  l.donated[key] = (l.donated[key] || 0) + amount
  if (l.contributors.indexOf(uuid) < 0) l.contributors.push(uuid)
  agesSave(server, l)
  agesCheckNext(server)
}

// ---------- ledger tasks in the book ----------
const agesHandIn = (player, age, key) => {
  let server = player.server
  let l = agesLoad(server)
  if (l.age + 1 !== age) return
  let def = AGES[age].donations[key]
  let missing = def.goal - (l.donated[key] || 0)
  let taken = 0
  let inv = player.getInventory()
  for (let i = 0; i < inv.getContainerSize() && missing > 0; i++) {
    let stack = inv.getItem(i)
    if (stack.isEmpty() || String(stack.id) !== def.item) continue
    let n = Math.min(missing, stack.getCount())
    stack.shrink(n)
    missing -= n
    taken += n
  }
  if (taken === 0) {
    player.tell(Text.red(missing > 0 ? 'You have none of this item in your inventory.' : 'This donation is already complete.'))
    return
  }
  player.tell(Text.green('Handed in ' + taken + '. Thank you!'))
  agesDonate(server, age, key, taken, String(player.uuid))
}
const agesAttach = (task) => {
  if (!task.getTags().contains('ages_task')) return false
  let age = parseInt(agesTag(task, 'age='))
  let kind = agesTag(task, 'kind=')
  if (!kind) return false
  if (kind === 'start') { // Age 1 is open from the start
    task.setMaxProgress(1)
    task.setCheckTimer(20)
    task.setCheck((data, player) => data.setProgress(1))
    return true
  }
  // The maximum does not sync to connected clients when it changes, so it is fixed per Age.
  task.setMaxProgress(agesGoal(age, kind))
  if (kind.startsWith('donate:')) {
    task.setEnableButton(true)
    task.setCheckTimer(0) // 0 = only runs on click, never takes items by itself
    task.setCheck((data, player) => agesHandIn(player, age, kind.substring(7)))
  } else {
    task.setCheckTimer(20)
    task.setCheck((data, player) => {
      let v = agesValue(agesLoad(player.server), age, kind).value
      if (v !== data.getProgress()) data.setProgress(v)
    })
  }
  return true
}
FTBQuestsEvents.customTask((event) => { agesAttach(event.getTask()) })
// The event above only fires when the book loads, so attach again after /reload.
const agesReattach = () => {
  let n = 0
  agesLedgerTasks().forEach((t) => { if (agesAttach(t)) n++ })
  if (n > 0) console.info('[shared_ages] attached ' + n + ' ledger tasks')
  return n
}
agesReattach()
ServerEvents.loaded((event) => {
  agesReattach()
  // The ledger is the truth: repair the locks if they ever drift apart.
  let l = agesLoad(event.server)
  Object.keys(AGES).forEach((a) => {
    if (l.age >= parseInt(a) && !HistoryStages.isUnlocked(AGES[a].stage)) HistoryStages.unlock(AGES[a].stage)
  })
})

// ---------- points ----------
FTBQuestsEvents.completed('#ages_points', (event) => {
  let quest = event.getObject()
  let path = agesTag(quest, 'path=')
  let points = parseInt(agesTag(quest, 'points='))
  if (AGES_PATHS.indexOf(path) < 0 || !points) {
    console.warn('[shared_ages] quest ' + quest + ' has a wrong path= or points= tag')
    return
  }
  let server = event.server
  let teamData = event.getData().getData()
  let Teams = Java.loadClass('dev.ftb.mods.ftbteams.api.FTBTeamsAPI')
  let team = Teams.api().getManager().getTeamByID(teamData.getTeamId()).orElse(null)
  let members = []
  if (team) team.getMembers().forEach((u) => { members.push(String(u)) })
  let l = agesLoad(server)
  let id = String(quest)
  let paid = l.paid[id] || []
  // Switching parties must not pay the same player's work twice.
  let alreadyPaid = members.some((u) => paid.indexOf(u) >= 0)
  l.paid[id] = paid.concat(members.filter((u) => paid.indexOf(u) < 0))
  agesSave(server, l)
  if (alreadyPaid) return
  agesAddPoints(server, path, points)
  event.getOnlineMembers().forEach((p) => p.tell(Text.aqua('+' + points + ' Age Points (' + path + ') for the whole server')))
})

// ---------- players ----------
PlayerEvents.loggedIn((event) => {
  let server = event.server
  let player = event.player
  let uuid = String(player.uuid)
  let l = agesLoad(server)
  if (l.age > 1 && (l.seen[uuid] || 1) < l.age) agesAnnounce(player, AGES[l.age].name)
  let first = l.seen[uuid] === undefined
  l.seen[uuid] = l.age
  agesSave(server, l)
  server.scheduleInTicks(40, () => {
    agesPush(server)
    if (first) agesPin(player, l.age + 1)
  })
})
PlayerEvents.tick((event) => {
  let player = event.player
  if (player.age % 20 !== 0 || player.isCreative() || player.isSpectator()) return
  if (HistoryStages.isUnlocked(AGES_FLIGHT_STAGE)) return
  AGES_FLIGHT_EFFECTS.forEach((id) => {
    if (player.potionEffects.isActive(id)) {
      player.removeEffect(id)
      player.setStatusMessage(Text.red('Personal flight is locked until a later Age'))
    }
  })
})

// ---------- admin commands, for testing only ----------
ServerEvents.commandRegistry((event) => {
  let { commands: Commands, arguments: Arguments } = event
  let say = (ctx, text) => { ctx.source.sendSystemMessage(Text.of(text)); return 1 }
  event.register(Commands.literal('ages').requires((s) => s.hasPermission(2))
    .then(Commands.literal('status').executes((ctx) => {
      let l = agesLoad(ctx.source.server)
      let next = l.age + 1
      let text = 'Age ' + l.age + ' | points ' + JSON.stringify(l.points)
      if (AGES[next]) {
        text += ' | next: ' + agesKinds(AGES[next]).map((k) => {
          let v = agesValue(l, next, k)
          return k + ' ' + v.value + '/' + v.goal
        }).join(', ')
      }
      return say(ctx, text)
    }))
    .then(Commands.literal('points')
      .then(Commands.argument('path', Arguments.WORD.create(event))
        .then(Commands.argument('amount', Arguments.INTEGER.create(event)).executes((ctx) => {
          let path = String(Arguments.WORD.getResult(ctx, 'path'))
          if (AGES_PATHS.indexOf(path) < 0) return say(ctx, 'Unknown path, use: ' + AGES_PATHS.join(', '))
          agesAddPoints(ctx.source.server, path, Number(Arguments.INTEGER.getResult(ctx, 'amount')))
          return say(ctx, 'Points added')
        }))))
    .then(Commands.literal('donate')
      .then(Commands.argument('key', Arguments.WORD.create(event))
        .then(Commands.argument('amount', Arguments.INTEGER.create(event)).executes((ctx) => {
          let server = ctx.source.server
          let age = agesLoad(server).age + 1
          let key = String(Arguments.WORD.getResult(ctx, 'key'))
          if (!AGES[age] || !AGES[age].donations[key]) return say(ctx, 'Unknown donation')
          agesDonate(server, age, key, Number(Arguments.INTEGER.getResult(ctx, 'amount')), 'admin')
          return say(ctx, 'Donation added')
        }))))
    .then(Commands.literal('reset').executes((ctx) => {
      let server = ctx.source.server
      server.persistentData.remove('shared_ages')
      Object.keys(AGES).forEach((a) => HistoryStages.lock(AGES[a].stage))
      return say(ctx, 'Ledger and locks reset. Quest progress is kept: use /ftbquests change_progress for that.')
    })))
})
